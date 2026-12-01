import os
import json
import threading

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from config import TRACK_FILE
from file_loader import load_file_list


class ChangeHandler(FileSystemEventHandler):
    def __init__(self, engine):
        self.engine = engine

    def on_modified(self, event):
        if event.is_directory:
            return

        path = os.path.normpath(event.src_path)

        if path in self.engine.tracked_set:
            self.engine.handle_change(path)

    def on_deleted(self, event):
        if event.is_directory:
            return

        path = os.path.normpath(event.src_path)

        if path in self.engine.tracked_set:
            self.engine.handle_delete(path)

    def on_moved(self, event):
        if event.is_directory:
            return

        src = os.path.normpath(event.src_path)
        dest = os.path.normpath(event.dest_path)

        self.engine.handle_rename(src, dest)


class TrackerEngine:
    def __init__(self):
        self.state = self.load_state()
        self.file_paths = load_file_list()

        self.tracked_set = set(os.path.normpath(p) for p in self.file_paths)

        self.ui_callback = None
        self.ui_refresh_callback = None

        self.running = False
        self.observer = None

        self.lock = threading.Lock()  # RESTORED

    # ---------------- STATE ----------------
    def load_state(self):
        if os.path.exists(TRACK_FILE):
            try:
                with open(TRACK_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def save_state(self):
        with open(TRACK_FILE, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2)

    def get_state(self):
        return self.state

    def reset_state(self):
        with self.lock:
            self.state = {}
            self.save_state()

    # ---------------- INIT SYNC ----------------
    def initialize_state(self):
        for path in self.tracked_set:
            try:
                mtime = os.path.getmtime(path) if os.path.exists(path) else 0
            except:
                mtime = 0

            if path not in self.state:
                self.state[path] = {"mtime": mtime, "changed": False}
            else:
                old = self.state[path].get("mtime", 0)
                if mtime != old:
                    self.state[path]["mtime"] = mtime
                    self.state[path]["changed"] = True

        self.save_state()

    # ---------------- UI ----------------
    def set_ui_callback(self, callback):
        self.ui_callback = callback  # must be thread-safe externally

    def set_ui_refresh_callback(self, callback):
        self.ui_refresh_callback = callback  # must be thread-safe externally

    # ---------------- MANUAL ----------------
    def manual_update(self, path, value):
        path = os.path.normpath(path)

        with self.lock:
            if path not in self.state:
                self.state[path] = {}

            try:
                mtime = os.path.getmtime(path) if os.path.exists(path) else 0
            except:
                mtime = 0

            self.state[path]["changed"] = value
            self.state[path]["mtime"] = mtime

            self.save_state()

    # ---------------- CHANGE ----------------
    def handle_change(self, path):
        path = os.path.normpath(path)

        try:
            mtime = os.path.getmtime(path) if os.path.exists(path) else 0
        except:
            mtime = 0

        with self.lock:
            if path not in self.state:
                self.state[path] = {"mtime": mtime, "changed": True}
            else:
                old = self.state[path].get("mtime", 0)
                if mtime != old:
                    self.state[path]["mtime"] = mtime
                    self.state[path]["changed"] = True

            self.save_state()

        if self.ui_callback:
            self.ui_callback(path)

    # ---------------- DELETE ----------------
    def handle_delete(self, path):
        path = os.path.normpath(path)

        with self.lock:
            if path not in self.state:
                self.state[path] = {}

            self.state[path]["mtime"] = 0
            self.state[path]["changed"] = True
            self.state[path]["deleted"] = True

            self.save_state()

        if self.ui_callback:
            self.ui_callback(path)

        if self.ui_refresh_callback:
            self.ui_refresh_callback()

    # ---------------- RENAME ----------------
    def handle_rename(self, src, dest):
        src = os.path.normpath(src)
        dest = os.path.normpath(dest)

        with self.lock:
            if src in self.tracked_set:
                self.tracked_set.remove(src)
                self.tracked_set.add(dest)

                # update file_paths safely
                self.file_paths = [
                    dest if os.path.normpath(p) == src else p
                    for p in self.file_paths
                ]

                if src in self.state:
                    self.state[dest] = self.state.pop(src)
                    self.state[dest]["changed"] = True
                    self.state[dest]["renamed_from"] = src

            elif dest in self.tracked_set:
                self.handle_change(dest)

            self.save_state()

        if self.ui_refresh_callback:
            self.ui_refresh_callback()

    # ---------------- ROOT OPTIMIZATION ----------------
    def get_root_directories(self):
        dirs = sorted(set(os.path.dirname(p) for p in self.tracked_set))

        optimized = []

        for d in dirs:
            d_norm = os.path.normcase(d)

            if not any(
                d_norm.startswith(os.path.normcase(parent) + os.sep)
                for parent in optimized
            ):
                optimized.append(d)

        return optimized

    # ---------------- WATCH ----------------
    def start(self):
        if self.running:
            return

        self.running = True

        self.initialize_state()

        self.observer = Observer()
        handler = ChangeHandler(self)

        for directory in self.get_root_directories():
            if os.path.exists(directory):
                self.observer.schedule(handler, directory, recursive=True)

        self.observer.start()

    def stop(self):
        if not self.running:
            return

        self.running = False

        if self.observer:
            self.observer.stop()
            self.observer.join()
            self.observer = None