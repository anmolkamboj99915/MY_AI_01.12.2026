from flask import Flask, jsonify, request
from core.logger import log_error
import threading

app = Flask(__name__)

STATUS_LOCK = threading.Lock()

STATUS = {
    "state": "idle",
    "iteration": 0,
    "last_error": "",
    "last_update": ""
}


@app.route("/status")
def status():
    try:
        with STATUS_LOCK:
            return jsonify(STATUS.copy())
    except Exception as e:
        log_error(f"[DASHBOARD] Status failed: {e}")
        return jsonify({"error": "status unavailable"}), 500


@app.route("/update", methods=["POST"])
def update():
    try:
        data = request.get_json(silent=True) or {}

        with STATUS_LOCK:
            # ✅ safe reads inside lock
            current_state = STATUS["state"]
            current_iteration = STATUS["iteration"]
            current_error = STATUS["last_error"]
            current_update = STATUS["last_update"]

            # ✅ validation + limits
            state = str(data.get("state", current_state))[:100]
            iteration = data.get("iteration", current_iteration)
            last_error = str(data.get("last_error", current_error))[:1000]
            last_update = str(data.get("last_update", current_update))[:100]

            if not isinstance(iteration, int):
                iteration = current_iteration

            STATUS["state"] = state
            STATUS["iteration"] = iteration
            STATUS["last_error"] = last_error
            STATUS["last_update"] = last_update

        return jsonify({"ok": True})

    except Exception as e:
        log_error(f"[DASHBOARD] Update failed: {e}")
        return jsonify({"error": "update failed"}), 500


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    try:
        app.run(host="0.0.0.0", port=5000, threaded=True)
    except Exception as e:
        log_error(f"[DASHBOARD] Server failed: {e}")