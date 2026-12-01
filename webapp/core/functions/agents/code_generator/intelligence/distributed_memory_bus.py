import threading
import time

from core.functions.logging.logger import log_info, log_error

try:
    from .agent_registry import AgentRegistry
except Exception:
    AgentRegistry = None


class DistributedMemoryBus:

    def __init__(self):
        try:
            self.registry = AgentRegistry() if AgentRegistry else None
        except Exception:
            self.registry = None

        if self.registry is None:
            log_error("[BUS] AgentRegistry unavailable → running without registry")

        # agent_id -> list of callbacks
        self._subscribers = {}

        self._lock = threading.Lock()
        self._executor = threading.Semaphore(50)

    # -----------------------------
    # SUBSCRIBE
    # -----------------------------

    def subscribe(self, agent_id, callback):
        try:
            if not agent_id or not callable(callback):
                return False

            with self._lock:
                self._subscribers.setdefault(agent_id, [])

                if self.registry and callable(getattr(self.registry, "register", None)):
                    try:
                        agents = self.registry.get_all()
                        ids = [a.get("id") for a in agents if isinstance(a, dict)]
                        if agent_id not in ids:
                            self.registry.register(agent_id)
                    except Exception:
                        self.registry.register(agent_id)

                if callback not in self._subscribers[agent_id]:
                    self._subscribers[agent_id].append(callback)

            log_info(f"[BUS] Subscribed → {agent_id}")
            return True

        except Exception as e:
            log_error(f"[BUS] Subscribe failed → {e}")
            return False

    # -----------------------------
    # UNSUBSCRIBE
    # -----------------------------

    def unsubscribe(self, agent_id):
        try:
            removed = False

            with self._lock:
                if agent_id in self._subscribers:
                    self._subscribers.pop(agent_id)
                    removed = True

                if self.registry and callable(getattr(self.registry, "deregister", None)):
                    self.registry.deregister(agent_id)

            if removed:
                log_info(f"[BUS] Unsubscribed → {agent_id}")
            else:
                log_error(f"[BUS] Unsubscribe failed (not found) → {agent_id}")

            return removed

        except Exception as e:
            log_error(f"[BUS] Unsubscribe failed → {e}")
            return False

    # -----------------------------
    # CALLBACK EXECUTION
    # -----------------------------

    def _run_cb_safe(self, cb, event):
        try:
            cb(event)
        except Exception as e:
            log_error(f"[BUS] Callback execution failed → {e}")
        finally:
            try:
                self._executor.release()
            except Exception:
                pass

    # -----------------------------
    # PUBLISH EVENT
    # -----------------------------

    def publish(self, event_type, data, source_agent=None):
        try:
            if not event_type:
                return False

            event = {
                "type": event_type,
                "data": data,
                "source": source_agent,
                "timestamp": self._now()
            }

            dispatched = 0
            total_targets = 0

            with self._lock:
                subscribers_copy = {
                    agent_id: list(callbacks) if isinstance(callbacks, list) else []
                    for agent_id, callbacks in self._subscribers.items()
                }

            if not subscribers_copy:
                log_info(f"[BUS] No subscribers for event '{event_type}'")

            for agent_id, callbacks in subscribers_copy.items():
                if not callbacks or agent_id == source_agent:
                    continue

                for cb in callbacks:
                    if not callable(cb):
                        continue

                    total_targets += 1

                    if self._executor.acquire(blocking=False):
                        try:
                            t = threading.Thread(
                                target=self._run_cb_safe,
                                args=(cb, event),
                                daemon=True
                            )
                            t.start()
                            dispatched += 1
                        except Exception as e:
                            self._executor.release()
                            log_error(f"[BUS] Thread start failed → {e}")
                    else:
                        log_error(
                            f"[BUS] Callback dropped → agent={agent_id}, event={event_type}"
                        )

                        # ❌ DO NOT use executor-based path (it releases semaphore)
                        try:
                            def safe_cb():
                                try:
                                    cb(event)
                                except Exception as e:
                                    log_error(f"[BUS] Fallback execution failed → {e}")

                            threading.Thread(target=safe_cb, daemon=True).start()
                            dispatched += 1
                        except Exception as e:
                            log_error(f"[BUS] Fallback execution failed → {e}")

            if dispatched:
                log_info(
                    f"[BUS] Event '{event_type}' → {dispatched}/{total_targets} executed"
                )

            return True

        except Exception as e:
            log_error(f"[BUS] Publish failed → {e}")
            return False

    # -----------------------------
    # HELPERS
    # -----------------------------

    def broadcast_learning(self, learning, source_agent=None):
        return self.publish("learning_update", learning, source_agent)

    def broadcast_pattern(self, pattern, source_agent=None):
        return self.publish("pattern_update", pattern, source_agent)

    def broadcast_mistake(self, mistake, source_agent=None):
        return self.publish("mistake_alert", mistake, source_agent)

    def broadcast_feature(self, feature, source_agent=None):
        return self.publish("feature_discovery", feature, source_agent)

    # -----------------------------
    # UTIL
    # -----------------------------

    def _now(self):
        try:
            return time.time()
        except Exception:
            return 0