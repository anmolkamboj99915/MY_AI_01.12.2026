import threading
import uuid


class RollbackGraph:
    """
    Branching rollback system (non-linear).
    """

    MAX_NODES = 200

    def __init__(self):
        self._lock = threading.Lock()
        self._nodes = {}
        self._children = {}
        self._root = None

    def create_root(self, code):
        try:
            node_id = self._new_id()

            with self._lock:
                self._nodes[node_id] = {
                    "code": self._safe(code),
                    "parent": None
                }
                self._children[node_id] = []
                self._root = node_id

            return node_id
        except Exception:
            return None

    def add_node(self, parent_id, code):
        if parent_id not in self._nodes:
            return None

        try:
            node_id = self._new_id()

            with self._lock:
                self._nodes[node_id] = {
                    "code": self._safe(code),
                    "parent": parent_id
                }

                if parent_id not in self._children:
                    self._children[parent_id] = []

                self._children[parent_id].append(node_id)
                self._children[node_id] = []

                self._trim()  # 🔒 safe now (no nested lock)

            return node_id

        except Exception:
            return None

    def get_code(self, node_id):
        try:
            if node_id in self._nodes:
                return self._nodes[node_id].get("code")

            if self._root in self._nodes:
                return self._nodes[self._root].get("code")

            return None
        except Exception:
            return None

    def rollback(self, node_id):
        try:
            node = self._nodes.get(node_id)
            if not node:
                return None

            parent_id = node.get("parent")
            if not parent_id:
                return None

            return self._nodes.get(parent_id, {}).get("code")
        except Exception:
            return None

    def best_node(self, scorer):
        if not callable(scorer):
            return self._root

        best_id = self._root
        best_score = float("-inf")

        try:
            with self._lock:
                items = list(self._nodes.items())

            for node_id, data in items:
                code = data.get("code")
                try:
                    score = scorer(code)
                except Exception:
                    score = 0

                if score > best_score:
                    best_score = score
                    best_id = node_id

        except Exception:
            return self._root

        return best_id

    def _new_id(self):
        return str(uuid.uuid4())

    def _safe(self, code):
        if not isinstance(code, str):
            return str(code or "")
        return code

    def _trim(self):
        """
        Prevent memory overflow
        (called under lock → do NOT lock again)
        """
        if len(self._nodes) <= self.MAX_NODES:
            return

        keys = [
            k for k in self._nodes.keys()
            if k != self._root and not self._children.get(k)
        ]

        for k in keys:
            if k == self._root:
                continue

            if k in self._children.get(self._root, []) and len(self._children.get(self._root, [])) <= 1:
                continue

            node = self._nodes.pop(k, None)

            if node:
                parent = node.get("parent")
                if parent in self._children:
                    try:
                        self._children[parent].remove(k)
                    except ValueError:
                        pass

            self._children.pop(k, None)

            if len(self._nodes) <= self.MAX_NODES:
                break