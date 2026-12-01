import os
import tkinter as tk
from tkinter import ttk


class ScrollableFrame:
    def __init__(self, parent):
        self.container = ttk.Frame(parent)
        self.container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(self.container)
        scrollbar = ttk.Scrollbar(self.container, orient="vertical", command=self.canvas.yview)

        self.inner = ttk.Frame(self.canvas)

        self.inner.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.bind("<Enter>", lambda e: self._bind_mousewheel())
        self.canvas.bind("<Leave>", lambda e: self._unbind_mousewheel())

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _bind_mousewheel(self):
        self.canvas.focus_set()
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind("<Button-4>", self._on_mousewheel_linux)
        self.canvas.bind("<Button-5>", self._on_mousewheel_linux)

    def _unbind_mousewheel(self):
        self.canvas.unbind("<MouseWheel>")
        self.canvas.unbind("<Button-4>")
        self.canvas.unbind("<Button-5>")

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_mousewheel_linux(self, event):
        if event.num == 4:
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self.canvas.yview_scroll(1, "units")


class TreeCheckbox:
    def __init__(self, parent, on_toggle_callback):
        self.parent = parent
        self.on_toggle_callback = on_toggle_callback

        container = ttk.Frame(parent)
        container.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(container)

        self.tree["columns"] = ("check",)

        # ✅ FIX: proper sizing
        self.tree.column("#0", width=500, stretch=True)
        self.tree.column("check", width=50, anchor="center")
        self.tree.heading("check", text="✔")

        self.tree.pack(side="left", fill="both", expand=True)

        # ✅ vertical scroll
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # ✅ horizontal scroll (NEW)
        x_scroll = ttk.Scrollbar(container, orient="horizontal", command=self.tree.xview)
        x_scroll.pack(side="bottom", fill="x")
        self.tree.configure(xscrollcommand=x_scroll.set)

        # symbols
        self.checked_symbol = "☑"
        self.unchecked_symbol = "☐"
        self.deleted_symbol = "❌"
        self.renamed_symbol = "🔁"

        self.state_map = {}
        self.vars = {}

        # styles
        self.tree.tag_configure("changed", foreground="green")
        self.tree.tag_configure("normal", foreground="black")
        self.tree.tag_configure("deleted", foreground="red")
        self.tree.tag_configure("renamed", foreground="blue")

        self.tree.bind("<Button-1>", self.on_click)

    def build_tree(self, paths):
        tree = {}
        for path in paths:
            parts = path.split(os.sep)
            current = tree
            for part in parts:
                current = current.setdefault(part, {})
        return tree

    def insert_tree(self, parent, tree_dict, full_path=""):
        for key, subtree in tree_dict.items():
            node_path = os.path.join(full_path, key) if full_path else key

            item_id = self.tree.insert(
                parent,
                "end",
                text=key,
                values=(self.unchecked_symbol,),
                open=True
            )

            if subtree:
                self.insert_tree(item_id, subtree, node_path)
            else:
                self.vars[item_id] = node_path
                self.state_map[node_path] = {
                    "changed": False,
                    "deleted": False,
                    "renamed": False
                }

    def render(self, file_paths, state):
        self.tree.delete(*self.tree.get_children())
        self.vars.clear()
        self.state_map.clear()

        tree_data = self.build_tree(file_paths)
        self.insert_tree("", tree_data)

        for item_id, path in self.vars.items():
            file_state = state.get(path, {})
            changed = file_state.get("changed", False)
            deleted = file_state.get("deleted", False)
            renamed_from = file_state.get("renamed_from")

            self.state_map[path] = {
                "changed": changed,
                "deleted": deleted,
                "renamed": bool(renamed_from)
            }

            # ✅ FIX: better naming
            base_name = os.path.basename(path) if os.path.isfile(path) else path.split(os.sep)[-1]

            if deleted:
                self.tree.item(
                    item_id,
                    text=base_name,
                    values=(self.deleted_symbol,),
                    tags=("deleted",)
                )

            elif renamed_from:
                old_name = os.path.basename(renamed_from.rstrip(os.sep)) if renamed_from else ""
                display_text = f"{base_name}  ({old_name} → {base_name})"

                self.tree.item(
                    item_id,
                    text=display_text,
                    values=(self.renamed_symbol,),
                    tags=("renamed",)
                )

            else:
                symbol = self.checked_symbol if changed else self.unchecked_symbol
                tag = "changed" if changed else "normal"

                self.tree.item(
                    item_id,
                    text=base_name,
                    values=(symbol,),
                    tags=(tag,)
                )

    def on_click(self, event):
        item = self.tree.identify_row(event.y)
        column = self.tree.identify_column(event.x)

        if not item or item not in self.vars or column != "#1":
            return

        tags = self.tree.item(item, "tags")
        if "deleted" in tags or "renamed" in tags:
            return

        path = self.vars[item]
        current = self.state_map.get(path, {}).get("changed", False)
        new_val = not current

        self.state_map[path]["changed"] = new_val

        symbol = self.checked_symbol if new_val else self.unchecked_symbol
        tag = "changed" if new_val else "normal"

        self.tree.item(item, values=(symbol,), tags=(tag,))

        if self.on_toggle_callback:
            self.on_toggle_callback(path, new_val)

    def set_checked(self, path, value=True):
        if path not in self.state_map:
            return

        if self.state_map[path]["deleted"] or self.state_map[path]["renamed"]:
            return

        self.state_map[path]["changed"] = value

        for item_id, p in self.vars.items():
            if p == path:
                symbol = self.checked_symbol if value else self.unchecked_symbol
                tag = "changed" if value else "normal"
                self.tree.item(item_id, values=(symbol,), tags=(tag,))
                break

    def reset_all(self):
        for path in self.state_map:
            if self.state_map[path]["deleted"] or self.state_map[path]["renamed"]:
                continue
            self.state_map[path]["changed"] = False

        for item_id, path in self.vars.items():
            state = self.state_map.get(path, {})
            if state.get("deleted") or state.get("renamed"):
                continue
            self.tree.item(item_id, values=(self.unchecked_symbol,), tags=("normal",))

    def get_all_states(self):
        return {k: v.copy() for k, v in self.state_map.items()}


class SessionSidebar:
    def __init__(self, parent, on_select_callback):
        self.parent = parent
        self.on_select_callback = on_select_callback

    def render(self, sessions):
        for widget in self.parent.winfo_children():
            widget.destroy()

        for s in sessions:
            btn = ttk.Button(
                self.parent,
                text=f"{s['id']}\n{s['timestamp']}",
                command=lambda sid=s["id"]: self.on_select_callback(sid)
            )
            btn.pack(fill="x", pady=2)


class ButtonBar:
    def __init__(self, parent, actions: dict):
        self.frame = ttk.Frame(parent)
        self.frame.pack(fill="x")

        for name, func in actions.items():
            ttk.Button(self.frame, text=name, command=func).pack(side="left", padx=2)


class DiffViewer:
    def __init__(self, parent):
        self.frame = ttk.Frame(parent)
        self.frame.grid(row=1, column=0, sticky="nsew")

        container = ttk.Frame(self.frame)
        container.pack(fill="both", expand=True)

        self.text = tk.Text(container, wrap="none")
        self.text.pack(side="left", fill="both", expand=True)

        y_scroll = ttk.Scrollbar(container, command=self.text.yview)
        y_scroll.pack(side="right", fill="y")

        x_scroll = ttk.Scrollbar(self.frame, orient="horizontal", command=self.text.xview)
        x_scroll.pack(fill="x")

        self.text.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

    def show_diff(self, diff, summary):
        self.text.delete("1.0", tk.END)

        self.text.insert(tk.END, f"🔥 SUMMARY:\n{summary}\n\n")

        for key in ["added", "removed", "changed", "deleted", "renamed"]:
            items = diff.get(key, [])
            if not items:
                continue

            self.text.insert(tk.END, f"{key.upper()}:\n")
            for item in items:
                self.text.insert(tk.END, f"  - {item}\n")
            self.text.insert(tk.END, "\n")


class HeatmapView:
    def __init__(self, parent):
        self.canvas = tk.Canvas(parent, height=80)
        self.canvas.grid(row=2, column=0, sticky="ew")

        self.history = []

        self.canvas.bind("<Configure>", self._on_resize)

    def render(self, history):
        self.history = history or []
        self._draw()

    def _on_resize(self, event):
        self._draw()

    def _draw(self):
        self.canvas.delete("all")

        if not self.history:
            return

        width = max(self.canvas.winfo_width(), 300)
        step = max(5, width // len(self.history))

        max_intensity = max(
            (entry.get("changed_count", 0) for entry in self.history),
            default=1
        )

        for i, entry in enumerate(self.history):
            intensity = entry.get("changed_count", 0)

            ratio = intensity / max_intensity if max_intensity else 0
            red = int(255 * ratio)

            color = f"#{red:02x}0000"

            self.canvas.create_rectangle(
                i * step,
                0,
                (i + 1) * step,
                80,
                fill=color,
                outline=""
            )
            
# ADD BELOW EXISTING COMPONENTS (FINAL FIXED)


class TimelineViewer:
    def __init__(self, parent):
        container = ttk.Frame(parent)
        container.grid(row=3, column=0, sticky="nsew")

        self.text = tk.Text(container, height=8, wrap="none")
        self.text.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(container, command=self.text.yview)
        scrollbar.pack(side="right", fill="y")

        self.text.configure(yscrollcommand=scrollbar.set)

    def render(self, timeline):
        self.text.delete("1.0", tk.END)

        if not timeline:
            return

        for file, times in timeline.items():
            self.text.insert(tk.END, f"{file}\n")
            for t in times:
                self.text.insert(tk.END, f"   - {t}\n")


class MostEditedViewer:
    def __init__(self, parent):
        self.label = ttk.Label(parent, text="🔥 Most Edited Files")
        self.label.grid(row=4, column=0, sticky="w")

        container = ttk.Frame(parent)
        container.grid(row=5, column=0, sticky="ew")

        self.text = tk.Text(container, height=5, wrap="none")
        self.text.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(container, command=self.text.yview)
        scrollbar.pack(side="right", fill="y")

        self.text.configure(yscrollcommand=scrollbar.set)

    def render(self, items):
        self.text.delete("1.0", tk.END)

        if not items:
            return

        for f, count in items:
            self.text.insert(tk.END, f"{f} → {count} edits\n")


class ClusterViewer:
    def __init__(self, parent):
        container = ttk.Frame(parent)
        container.grid(row=6, column=0, sticky="nsew")

        self.text = tk.Text(container, height=6, wrap="none")
        self.text.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(container, command=self.text.yview)
        scrollbar.pack(side="right", fill="y")

        self.text.configure(yscrollcommand=scrollbar.set)

    def render(self, clusters):
        self.text.delete("1.0", tk.END)

        if not clusters:
            return

        for folder, files in clusters.items():
            self.text.insert(tk.END, f"[{folder}]\n")
            for f in files:
                self.text.insert(tk.END, f"  - {f}\n")


class CommitViewer:
    def __init__(self, parent, on_commit, on_refresh=None):
        self.frame = ttk.Frame(parent)
        self.frame.grid(row=7, column=0, sticky="ew")

        self.entry = ttk.Entry(self.frame)
        self.entry.pack(side="left", fill="x", expand=True)

        ttk.Button(self.frame, text="Commit", command=self.commit).pack(side="right")

        container = ttk.Frame(parent)
        container.grid(row=8, column=0, sticky="nsew")

        self.text = tk.Text(container, height=6, wrap="none")
        self.text.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(container, command=self.text.yview)
        scrollbar.pack(side="right", fill="y")

        self.text.configure(yscrollcommand=scrollbar.set)

        self.on_commit = on_commit
        self.on_refresh = on_refresh

    def commit(self):
        msg = self.entry.get().strip()
        if not msg:
            return

        self.on_commit(msg)
        self.entry.delete(0, "end")

        if self.on_refresh:
            self.on_refresh()

    def render(self, commits):
        self.text.delete("1.0", tk.END)

        if not commits:
            return

        for c in commits:
            time = c.get("time", "")
            msg = c.get("message", "")
            self.text.insert(tk.END, f"{time} → {msg}\n")