import threading
from core.functions.logging.logger import log_info, log_error

try:
    from .agent_registry import AgentRegistry
except Exception:
    AgentRegistry = None

try:
    from .global_learning_registry import GlobalLearningRegistry
except Exception:
    GlobalLearningRegistry = None


class KnowledgeSyncEngine:
    """
    Stage-14: Knowledge Sync Engine

    PURPOSE:
    - Synchronize learning across agents
    - Share patterns + mistakes globally
    - Prevent repeated failures across projects

    DESIGN:
    - Non-blocking
    - Safe (no overwrite conflicts)
    - Incremental sync
    """

    def __init__(self):
        try:
            self.registry = AgentRegistry() if AgentRegistry else None
        except Exception:
            self.registry = None

        try:
            self.global_registry = GlobalLearningRegistry() if GlobalLearningRegistry else None
        except Exception:
            self.global_registry = None

        # track sync timestamps per agent
        self._sync_state = {}
        self._lock = threading.Lock()
    # -----------------------------
    # MAIN SYNC
    # -----------------------------

    def sync(self, agent_id):
        """
        Sync learning for a specific agent
        """
        try:
            if not agent_id or not self.registry or not self.global_registry:
                return False

            agents = self.registry.get_active()
            agents = agents if isinstance(agents, list) else []

            if not agents:
                return False

            updates = 0
            
            learnings_global = self._fetch_learnings_since(0)
            for agent in agents:
                if not isinstance(agent, dict):
                    continue
                other_id = agent.get("id")

                if other_id == agent_id:
                    continue

                # fetch last sync timestamp
                with self._lock:
                    last_sync = self._sync_state.get((agent_id, other_id), 0)

                # fetch global learnings (filtered)
                learnings = [
                    item for item in learnings_global
                    if isinstance(item, dict)
                    and isinstance(item.get("timestamp", 0), (int, float))
                    and item.get("timestamp", 0) > last_sync
                ]

                if not learnings:
                    continue

                # ✅ compute latest BEFORE truncation
                timestamps = []
                for item in learnings:
                    if isinstance(item, dict):
                        ts = item.get("timestamp")
                        if isinstance(ts, (int, float)):
                            timestamps.append(ts)

                latest_ts = max(timestamps) if timestamps else last_sync

                # limit processing only (not timestamp tracking)
                process_batch = learnings[:100]

                for item in process_batch:
                    self._apply_learning(agent_id, item)
                    updates += 1

                with self._lock:
                    self._sync_state[(agent_id, other_id)] = latest_ts

            if updates:
                log_info(f"[SYNC] {agent_id} received {updates} updates")

            return True

        except Exception as e:
            log_error(f"[SYNC] Sync failed → {e}")
            return False

    # -----------------------------
    # FETCH LEARNING
    # -----------------------------

    def _fetch_learnings_since(self, timestamp):
        try:
            if not self.global_registry:
                return []

            data = self.global_registry.fetch(limit=1000)

            if not isinstance(data, list):
                return []

            # ✅ filter by timestamp
            filtered = [
                item for item in data
                if isinstance(item, dict)
                and isinstance(item.get("timestamp", 0), (int, float))
                and item.get("timestamp", 0) > timestamp
            ]

            return filtered

        except Exception as e:
            log_error(f"[SYNC] Fetch failed → {e}")
            return []

    # -----------------------------
    # APPLY LEARNING
    # -----------------------------

    def _apply_learning(self, agent_id, item):
        try:
            if not isinstance(item, dict):
                return False

            content = str(item.get("content") or "").strip()
            if not content:
                return False

            try:
                if self.global_registry and callable(getattr(self.global_registry, "store", None)):
                    self.global_registry.store(item)
            except Exception as e:
                log_error(f"[SYNC] Store failed → {e}")

            log_info(f"[SYNC] Applied → {agent_id} | {content[:50]}")
            return True

        except Exception as e:
            log_error(f"[SYNC] Apply failed → {e}")
            return False

    # -----------------------------
    # UTIL
    # -----------------------------

    def _current_time(self):
        try:
            import time
            return time.time()
        except Exception:
            return 0
        