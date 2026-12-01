import tkinter as tk

from tracker_engine import TrackerEngine
from ui_main import MainUI


def main():
    """Start the desktop tracker and stop its watcher when the window closes."""
    root = tk.Tk()
    root.geometry("1000x600")

    # initialize engine
    engine = TrackerEngine()

    # initialize UI
    ui = MainUI(root, engine)

    # connect engine → UI updates
    engine.set_ui_callback(ui.checkbox_list.set_checked)

    # start background watcher
    engine.start()

    # clean exit
    def on_close():
        engine.stop()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)

    root.mainloop()


if __name__ == "__main__":
    main()