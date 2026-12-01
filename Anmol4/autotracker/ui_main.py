from tkinter import ttk

from ui_components import (
    ScrollableFrame,
    TreeCheckbox,
    SessionSidebar,
    ButtonBar,
    DiffViewer,
    HeatmapView,
    TimelineViewer,
    MostEditedViewer,
    ClusterViewer,
    CommitViewer
)
from file_loader import load_file_list
from session_manager import (
    create_new_session,
    load_sessions,
    update_session,
    get_session,
    compute_session_diff,
    generate_summary,
    build_file_timeline,
    get_most_edited_files,
    cluster_by_folder,
    create_commit,
    get_commits
)


class MainUI:
    def __init__(self, root, tracker_engine):
        self.root = root
        self.engine = tracker_engine

        self.root.title("Auto File Tracker")

        self.session = create_new_session()
        self.session_id = self.session["id"]

        self.file_paths = load_file_list()

        self.build_layout()
        self.render_all()

    # ---------------- LAYOUT ----------------
    def build_layout(self):
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill="both", expand=True)

        main_frame.columnconfigure(0, weight=0)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)

        # LEFT SIDEBAR
        self.left_panel = ttk.Frame(main_frame, width=220)
        self.left_panel.grid(row=0, column=0, sticky="ns")

        # RIGHT SIDE → NOTEBOOK (TABS)
        notebook = ttk.Notebook(main_frame)
        notebook.grid(row=0, column=1, sticky="nsew")

        # ---------------- TAB 1: FILES ----------------
        tab_files = ttk.Frame(notebook)
        notebook.add(tab_files, text="📂 Files")

        self.scrollable = ScrollableFrame(tab_files)
        self.scrollable.container.pack(fill="both", expand=True)

        self.checkbox_list = TreeCheckbox(
            self.scrollable.inner,
            self.on_manual_toggle
        )

        # ---------------- TAB 2: DIFF ----------------
        tab_diff = ttk.Frame(notebook)
        notebook.add(tab_diff, text="🧾 Diff")

        self.diff_viewer = DiffViewer(tab_diff)

        # ---------------- TAB 3: HEATMAP ----------------
        tab_heatmap = ttk.Frame(notebook)
        notebook.add(tab_heatmap, text="🔥 Heatmap")

        self.heatmap = HeatmapView(tab_heatmap)

        # ---------------- TAB 4: TIMELINE ----------------
        tab_timeline = ttk.Frame(notebook)
        notebook.add(tab_timeline, text="📊 Timeline")

        self.timeline = TimelineViewer(tab_timeline)

        # ---------------- TAB 5: MOST EDITED ----------------
        tab_most = ttk.Frame(notebook)
        notebook.add(tab_most, text="⭐ Most Edited")

        self.most_edited = MostEditedViewer(tab_most)

        # ---------------- TAB 6: CLUSTER ----------------
        tab_cluster = ttk.Frame(notebook)
        notebook.add(tab_cluster, text="🧩 Cluster")

        self.cluster = ClusterViewer(tab_cluster)

        # ---------------- TAB 7: COMMITS ----------------
        tab_commit = ttk.Frame(notebook)
        notebook.add(tab_commit, text="💾 Commits")

        self.commit_view = CommitViewer(
            tab_commit,
            lambda msg: self._handle_commit(msg),
            on_refresh=self._refresh_commits
        )

        # ---------------- TAB 8: COMBINED VIEW ----------------
        tab_all = ttk.Frame(notebook)
        notebook.add(tab_all, text="📦 All")

        tab_all.columnconfigure(0, weight=1)

        self.diff_viewer_all = DiffViewer(tab_all)
        self.heatmap_all = HeatmapView(tab_all)
        self.timeline_all = TimelineViewer(tab_all)
        self.most_edited_all = MostEditedViewer(tab_all)
        self.cluster_all = ClusterViewer(tab_all)
        self.commit_view_all = CommitViewer(
            tab_all,
            lambda msg: self._handle_commit(msg),
            on_refresh=self._refresh_commits
        )

        # TOP BUTTON BAR
        self.button_bar = ButtonBar(
            self.root,
            {
                "Reset": self.reset,
                "Reload Files": self.reload_files,
                "New Session": self.new_session
            }
        )

        # SIDEBAR
        self.sidebar = SessionSidebar(
            self.left_panel,
            self.load_session
        )

    # ---------------- RENDER ----------------
    def render_all(self):
        self.render_files()
        self.render_sessions()

    def render_files(self):
        state = self.engine.get_state()
        self.checkbox_list.render(self.file_paths, state)

    def render_sessions(self):
        sessions = load_sessions()["sessions"]
        self.sidebar.render(sessions)

    # ---------------- INTERNAL HELPERS ----------------
    def _handle_commit(self, msg):
        create_commit(self.session_id, msg)
        self._refresh_commits()

    def _refresh_commits(self):
        commits = get_commits(self.session_id)
        self.commit_view.render(commits)

    def _clear_analysis_views(self):
        self.diff_viewer.show_diff({}, "")
        self.heatmap.render([])
        self.timeline.render({})
        self.most_edited.render([])
        self.cluster.render({})
        self.commit_view.render([])

    # ---------------- ACTIONS ----------------
    def on_manual_toggle(self, path, value):
        self.engine.manual_update(path, value)

        file_state = self.checkbox_list.get_all_states()
        update_session(self.session_id, file_state)

    def reset(self):
        self.engine.reset_state()
        self.checkbox_list.reset_all()

        file_state = self.checkbox_list.get_all_states()
        update_session(self.session_id, file_state)

    def reload_files(self):
        self.file_paths = load_file_list()
        self.render_files()

    def new_session(self):
        self.session = create_new_session()
        self.session_id = self.session["id"]

        self.checkbox_list.reset_all()
        self.render_sessions()

        # ✅ FIX: clear old analytics UI
        self._clear_analysis_views()

    def load_session(self, session_id):
        current_session = get_session(self.session_id)
        new_session = get_session(session_id)

        if not new_session:
            return

        # ✅ FIX: update both
        self.session = new_session
        self.session_id = session_id

        self.checkbox_list.reset_all()

        for path, val in new_session["files"].items():
            changed = val.get("changed", False) if isinstance(val, dict) else bool(val)

            self.checkbox_list.set_checked(path, changed)
            self.engine.manual_update(path, changed)

        # DIFF
        if current_session:
            diff = compute_session_diff(current_session, new_session)
            summary = generate_summary(diff)
            self.diff_viewer.show_diff(diff, summary)

        # HEATMAP
        history = new_session.get("history", [])
        self.heatmap.render(history)

        # TIMELINE
        timeline = build_file_timeline(new_session)
        self.timeline.render(timeline)

        # MOST EDITED
        top = get_most_edited_files(new_session)
        self.most_edited.render(top)

        # CLUSTER
        clusters = cluster_by_folder(new_session.get("files", {}).keys())
        self.cluster.render(clusters)

        # COMMITS
        self._refresh_commits()