import threading
import time
import copy

from core.functions.logging.logger import log_info, log_error


class AgentRegistry:
    """
    Stage-14: Agent Registry (Distributed Intelligence Core)
    """

    def __init__(self):
        self._agents = {}
        self._lock = threading.Lock()

    # -----------------------------
    # REGISTER
    # -----------------------------

    def register(self, agent_id, metadata=None):
        try:
            if not agent_id:
                return False

            with self._lock:
                existing = self._agents.get(agent_id)

                merged_metadata = {}

                if isinstance(existing, dict):
                    if isinstance(existing.get("metadata"), dict):
                        merged_metadata.update(existing["metadata"])

                # ✅ FIX: safer metadata merge
                if isinstance(metadata, dict):
                    for k, v in metadata.items():
                        if isinstance(k, str):
                            merged_metadata[k] = v

                existing_status = "active"

                if isinstance(existing, dict):
                    prev_status = existing.get("status")
                    if isinstance(prev_status, str):
                        existing_status = prev_status

                self._agents[agent_id] = {
                    "id": agent_id,
                    "metadata": merged_metadata,
                    "last_seen": time.time(),
                    "status": existing_status
                }

            log_info(f"[REGISTRY] Registered → {agent_id}")
            return True

        except Exception as e:
            log_error(f"[REGISTRY] Register failed → {e}")
            return False

    # -----------------------------
    # UPDATE HEARTBEAT
    # -----------------------------

    def heartbeat(self, agent_id):
        try:
            with self._lock:
                if agent_id in self._agents:
                    self._agents[agent_id]["last_seen"] = time.time()
                    self._agents[agent_id]["status"] = "active"
                else:
                    # ✅ FIX: visibility for missing agent
                    log_error(f"[REGISTRY] Heartbeat for unknown agent → {agent_id}")

        except Exception as e:
            log_error(f"[REGISTRY] Heartbeat failed → {e}")

    # -----------------------------
    # GET AGENTS
    # -----------------------------

    def get_all(self):
        try:
            with self._lock:
                # ✅ FIX: deep copy to prevent mutation leaks
                return [copy.deepcopy(agent) for agent in self._agents.values()]
        except Exception:
            return []

    def get_active(self, timeout=300):
        try:
            now = time.time()

            with self._lock:
                # ✅ FIX: deep copy to prevent mutation leaks
                return [
                    copy.deepcopy(agent)
                    for agent in self._agents.values()
                    if now - agent.get("last_seen", 0) <= timeout
                ]

        except Exception as e:
            log_error(f"[REGISTRY] Active fetch failed → {e}")
            return []

    # -----------------------------
    # DEREGISTER
    # -----------------------------

    def deregister(self, agent_id):
        try:
            removed = False

            with self._lock:
                if agent_id in self._agents:
                    self._agents.pop(agent_id)
                    removed = True

            if removed:
                log_info(f"[REGISTRY] Removed → {agent_id}")
            else:
                log_error(f"[REGISTRY] Deregister failed (not found) → {agent_id}")

            return removed

        except Exception as e:
            log_error(f"[REGISTRY] Deregister failed → {e}")
            return False

    # -----------------------------
    # CLEANUP
    # -----------------------------

    def cleanup(self, timeout=600):
        try:
            now = time.time()
            removed = []

            with self._lock:
                # ✅ FIX: safer iteration (no mutation during loop)
                to_remove = [
                    agent_id for agent_id, agent in self._agents.items()
                    if now - agent.get("last_seen", 0) > timeout
                ]

                for agent_id in to_remove:
                    removed.append(agent_id)
                    self._agents.pop(agent_id)

            if removed:
                log_info(f"[REGISTRY] Cleaned {len(removed)} agents")

            return removed

        except Exception as e:
            log_error(f"[REGISTRY] Cleanup failed → {e}")
            return []

    # -----------------------------
    # METADATA ACCESS
    # -----------------------------

    def update_metadata(self, agent_id, metadata):
        try:
            if not isinstance(metadata, dict):
                return False

            updated = False

            with self._lock:
                if agent_id in self._agents:

                    if not isinstance(self._agents[agent_id].get("metadata"), dict):
                        self._agents[agent_id]["metadata"] = {}

                    self._agents[agent_id]["metadata"].update(metadata)
                    updated = True

            if not updated:
                log_error(f"[REGISTRY] Metadata update failed (not found) → {agent_id}")

            return updated

        except Exception as e:
            log_error(f"[REGISTRY] Metadata update failed → {e}")
            return False

    def get_metadata(self, agent_id):
        try:
            with self._lock:
                if agent_id in self._agents:
                    metadata = self._agents[agent_id].get("metadata", {})
                    # ✅ FIX: deep copy to prevent external mutation
                    return copy.deepcopy(metadata) if isinstance(metadata, dict) else {}
            return {}
        except Exception:
            return {}