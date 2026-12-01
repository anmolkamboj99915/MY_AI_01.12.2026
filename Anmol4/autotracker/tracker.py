import os
import json
import time
import threading
import tkinter as tk
from tkinter import ttk

from config import TRACK_FILE, FILE_LIST_PATH, REFRESH_INTERVAL


# ---------------- STATE ----------------
def load_state():
    if os.path.exists(TRACK_FILE):
        try:
            with open(TRACK_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}
    return {}


def save_state(state):
    with open(TRACK_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


# ---------------- FILE LOADER ----------------
def load_file_list():
    if not os.path.exists(FILE_LIST_PATH):
        return []

    valid = []

    with open(FILE_LIST_PATH, "r", encoding="utf-8") as f:
        for line in f:
            path = line.strip()
            if path and os.path.exists(path) and os.path.isfile(path):
                valid.append(os.path.normpath(path))

    return valid


# ---------------- FILE SCAN ----------------
def get_mtime_map(paths):
    result = {}
    for path in paths:
        if os.path.exists(path):
            try:
                result[path] = os.path.getmtime(path)
            except:
                result[path] = 0
        else:
            result[path] = 0
    return result


# ---------------- GUI APP ----------------
class TrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Auto File Tracker")

        self.state = load_state()
        self.file_paths = load_file_list()
        self.vars = {}

        self.build_ui()

        self.running = True
        threading.Thread(target=self.auto_update_loop, daemon=True).start()

    def build_ui(self):
        frame = ttk.Frame(self.root)
        frame.pack(fill="both", expand=True)

        canvas = tk.Canvas(frame)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)

        self.inner = ttk.Frame(canvas)

        self.inner.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Buttons
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill="x")

        ttk.Button(btn_frame, text="Reset", command=self.reset).pack(side="left")
        ttk.Button(btn_frame, text="Reload Files", command=self.reload_files).pack(side="left")

        self.render_list()

    def render_list(self):
        for widget in self.inner.winfo_children():
            widget.destroy()

        self.vars.clear()

        for path in self.file_paths:
            var = tk.BooleanVar()

            checked = self.state.get(path, {}).get("changed", False)
            var.set(checked)

            cb = ttk.Checkbutton(
                self.inner,
                text=path,
                variable=var,
                command=lambda p=path, v=var: self.manual_toggle(p, v)
            )
            cb.pack(anchor="w")

            self.vars[path] = var

    def manual_toggle(self, path, var):
        if path not in self.state:
            self.state[path] = {}

        self.state[path]["changed"] = var.get()
        self.state[path]["mtime"] = os.path.getmtime(path) if os.path.exists(path) else 0

        save_state(self.state)

    def reset(self):
        self.state = {}
        save_state(self.state)

        for var in self.vars.values():
            var.set(False)

    def reload_files(self):
        self.file_paths = load_file_list()
        self.render_list()

    def safe_set(self, path):
        if path in self.vars:
            self.vars[path].set(True)

    # ---------------- AUTO WATCH ----------------
    def auto_update_loop(self):
        while self.running:
            time.sleep(REFRESH_INTERVAL)

            current = get_mtime_map(self.file_paths)
            changed_flag = False

            for path, mtime in current.items():
                if path not in self.state:
                    self.state[path] = {"mtime": mtime, "changed": False}

                old_mtime = self.state[path].get("mtime", 0)

                if mtime != old_mtime:
                    self.state[path]["mtime"] = mtime
                    self.state[path]["changed"] = True
                    changed_flag = True

                    self.root.after(0, lambda p=path: self.safe_set(p))

            if changed_flag:
                save_state(self.state)

    def on_close(self):
        self.running = False
        self.root.destroy()


# ---------------- RUN ----------------
if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("900x600")

    app = TrackerApp(root)

    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()