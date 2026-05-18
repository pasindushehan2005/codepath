"""
CodePath — main.py
------------------
The desktop UI for CodePath, built with Tkinter.

Layout:
  ┌─────────────────────────────────────────────────────┐
  │  CodePath — Your path through computer science       │
  │  Overall progress: [██████░░░░░░░░░░░░] 23%          │
  ├──────────────────────┬──────────────────────────────┤
  │  MODULES             │  TOPICS                       │
  │  M1 History  ✅ 100% │  1.1 ✅ Done                  │
  │  M2 Math     🟡  45% │  1.2 ✅ Done                  │
  │  M3 Hardware ⬜   0% │  1.3 🟡 In Progress           │
  │  ...                 │  ...                          │
  │                      │                               │
  │                      │  [✅ Done] [🟡 In Progress]   │
  │                      │           [⬜ Not Started]    │
  └──────────────────────┴──────────────────────────────┘
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
from pathlib import Path

import database as db


import syllabus_loader as syl


def _find_asset(filename: str) -> Path | None:
    """
    Find an asset file (icon, etc.) whether running from source
    or from a PyInstaller bundle.
    """
    if hasattr(sys, "_MEIPASS"):
        candidate = Path(sys._MEIPASS) / "assets" / filename
    else:
        candidate = Path(__file__).parent / "assets" / filename
    return candidate if candidate.exists() else None


# ---------- Visual constants ----------
ICON_DONE = "✅"
ICON_IN_PROGRESS = "🟡"
ICON_NOT_STARTED = "⬜"

STATUS_ICONS = {
    db.STATUS_DONE: ICON_DONE,
    db.STATUS_IN_PROGRESS: ICON_IN_PROGRESS,
    db.STATUS_NOT_STARTED: ICON_NOT_STARTED,
}

STATUS_LABELS = {
    db.STATUS_DONE: "Done",
    db.STATUS_IN_PROGRESS: "In Progress",
    db.STATUS_NOT_STARTED: "Not Started",
}


# ---------- Main App ----------
class CodePathApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("CodePath — Your path through computer science")
        self.root.geometry("1000x650")
        self.root.minsize(850, 550)

        # Set window icon (works on Windows, macOS, Linux)
        self._set_window_icon()

        # Load data
        db.init_db()
        self.modules = syl.get_modules()
        self.progress = db.get_all_progress()  # dict: {topic_id: status}

        # Currently selected module id (e.g. "M1")
        self.current_module_id = None

        self._build_ui()
        # Auto-select the first module so the UI doesn't look empty
        if self.modules:
            self._select_module(self.modules[0]["id"])

    # ---------- UI construction ----------
    def _set_window_icon(self):
        """
        Set the app icon. Tries .ico on Windows first, falls back
        to .png on Linux/macOS. Silently skips if no icon is found.
        """
        try:
            # Windows: .ico gives the best taskbar icon
            ico_path = _find_asset("icon.ico")
            if ico_path and sys.platform.startswith("win"):
                self.root.iconbitmap(default=str(ico_path))
                return

            # Linux / macOS / fallback: use a PNG via PhotoImage
            png_path = _find_asset("icon.png")
            if png_path:
                self._icon_img = tk.PhotoImage(file=str(png_path))
                self.root.iconphoto(True, self._icon_img)
        except Exception as e:
            # An icon failure should never crash the app
            print(f"(Could not set icon: {e})")

    def _build_ui(self):
        # Top bar — overall progress
        top = ttk.Frame(self.root, padding=(12, 10))
        top.pack(side=tk.TOP, fill=tk.X)

        title = ttk.Label(
            top,
            text="CodePath",
            font=("TkDefaultFont", 16, "bold"),
        )
        title.pack(side=tk.LEFT)

        self.overall_label = ttk.Label(top, text="Overall: 0%")
        self.overall_label.pack(side=tk.RIGHT)

        self.overall_bar = ttk.Progressbar(
            top, orient="horizontal", mode="determinate", length=260
        )
        self.overall_bar.pack(side=tk.RIGHT, padx=10)

        # Separator
        ttk.Separator(self.root, orient="horizontal").pack(fill=tk.X)

        # Main area — two panels
        main = ttk.Frame(self.root)
        main.pack(fill=tk.BOTH, expand=True)

        # ---- Left panel: Modules list ----
        left = ttk.Frame(main, padding=(8, 8))
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=False)

        ttk.Label(left, text="MODULES", font=("TkDefaultFont", 10, "bold")).pack(
            anchor="w", pady=(0, 6)
        )

        # Treeview for modules
        self.modules_tree = ttk.Treeview(
            left,
            columns=("title", "percent"),
            show="headings",
            height=24,
            selectmode="browse",
        )
        self.modules_tree.heading("title", text="Module")
        self.modules_tree.heading("percent", text="Progress")
        self.modules_tree.column("title", width=260, anchor="w")
        self.modules_tree.column("percent", width=80, anchor="center")

        mod_scroll = ttk.Scrollbar(
            left, orient="vertical", command=self.modules_tree.yview
        )
        self.modules_tree.configure(yscrollcommand=mod_scroll.set)

        self.modules_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        mod_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.modules_tree.bind("<<TreeviewSelect>>", self._on_module_selected)

        # ---- Vertical separator ----
        ttk.Separator(main, orient="vertical").pack(side=tk.LEFT, fill=tk.Y)

        # ---- Right panel: Topics list + buttons ----
        right = ttk.Frame(main, padding=(8, 8))
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.module_header = ttk.Label(
            right, text="TOPICS", font=("TkDefaultFont", 10, "bold")
        )
        self.module_header.pack(anchor="w", pady=(0, 6))

        # Treeview for topics
        self.topics_tree = ttk.Treeview(
            right,
            columns=("id", "status", "title"),
            show="headings",
            height=20,
            selectmode="browse",
        )
        self.topics_tree.heading("id", text="ID")
        self.topics_tree.heading("status", text="Status")
        self.topics_tree.heading("title", text="Topic")
        self.topics_tree.column("id", width=60, anchor="center")
        self.topics_tree.column("status", width=50, anchor="center")
        self.topics_tree.column("title", width=520, anchor="w")

        topics_scroll = ttk.Scrollbar(
            right, orient="vertical", command=self.topics_tree.yview
        )
        self.topics_tree.configure(yscrollcommand=topics_scroll.set)

        self.topics_tree.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        topics_scroll.place(in_=self.topics_tree, relx=1.0, rely=0, relheight=1.0, anchor="ne")

        # Button row
        btn_row = ttk.Frame(right, padding=(0, 8))
        btn_row.pack(side=tk.BOTTOM, fill=tk.X)

        ttk.Button(
            btn_row,
            text=f"{ICON_DONE}  Mark Done",
            command=lambda: self._set_topic_status(db.STATUS_DONE),
        ).pack(side=tk.LEFT, padx=4)

        ttk.Button(
            btn_row,
            text=f"{ICON_IN_PROGRESS}  In Progress",
            command=lambda: self._set_topic_status(db.STATUS_IN_PROGRESS),
        ).pack(side=tk.LEFT, padx=4)

        ttk.Button(
            btn_row,
            text=f"{ICON_NOT_STARTED}  Not Started",
            command=lambda: self._set_topic_status(db.STATUS_NOT_STARTED),
        ).pack(side=tk.LEFT, padx=4)

        ttk.Button(
            btn_row,
            text="Reset All",
            command=self._reset_all_confirm,
        ).pack(side=tk.RIGHT, padx=4)

        # Populate modules
        self._refresh_modules_list()
        self._refresh_overall_progress()

    # ---------- Data refresh ----------
    def _refresh_modules_list(self):
        """Repopulate the modules list with current progress %."""
        # Remember selection
        selected_iid = None
        sel = self.modules_tree.selection()
        if sel:
            selected_iid = sel[0]

        # Clear
        for item in self.modules_tree.get_children():
            self.modules_tree.delete(item)

        # Re-add
        for module in self.modules:
            pct = self._module_percent(module)
            label = f"{module['id']}  {module['title']}"
            self.modules_tree.insert(
                "",
                "end",
                iid=module["id"],
                values=(label, f"{pct}%"),
            )

        # Restore selection
        if selected_iid and self.modules_tree.exists(selected_iid):
            self.modules_tree.selection_set(selected_iid)

    def _refresh_topics_list(self):
        """Repopulate the topics list for the currently selected module."""
        # Clear
        for item in self.topics_tree.get_children():
            self.topics_tree.delete(item)

        if not self.current_module_id:
            return

        module = syl.get_module(self.current_module_id)
        if not module:
            return

        # Update header
        self.module_header.config(
            text=f"{module['id']} — {module['title']}  "
            f"({len(module['topics'])} topics)"
        )

        for topic in module["topics"]:
            status = self.progress.get(topic["id"], db.STATUS_NOT_STARTED)
            icon = STATUS_ICONS[status]
            self.topics_tree.insert(
                "",
                "end",
                iid=topic["id"],
                values=(topic["id"], icon, topic["title"]),
            )

    def _refresh_overall_progress(self):
        """Update the top bar with overall % done."""
        total = syl.total_topic_count()
        done = sum(1 for s in self.progress.values() if s == db.STATUS_DONE)
        pct = round((done / total) * 100) if total else 0
        self.overall_bar["value"] = pct
        self.overall_label.config(text=f"Overall: {done}/{total}  ({pct}%)")

    # ---------- Helpers ----------
    def _module_percent(self, module: dict) -> int:
        """Calculate % of topics in this module that are 'done'."""
        topics = module["topics"]
        if not topics:
            return 0
        done_count = sum(
            1
            for t in topics
            if self.progress.get(t["id"]) == db.STATUS_DONE
        )
        return round((done_count / len(topics)) * 100)

    def _select_module(self, module_id: str):
        """Programmatically select a module."""
        if self.modules_tree.exists(module_id):
            self.modules_tree.selection_set(module_id)
            self.modules_tree.see(module_id)
            self.current_module_id = module_id
            self._refresh_topics_list()

    # ---------- Event handlers ----------
    def _on_module_selected(self, event):
        sel = self.modules_tree.selection()
        if not sel:
            return
        self.current_module_id = sel[0]
        self._refresh_topics_list()

    def _set_topic_status(self, new_status: str):
        sel = self.topics_tree.selection()
        if not sel:
            messagebox.showinfo(
                "No topic selected",
                "Click a topic in the right panel first, then set its status.",
            )
            return

        topic_id = sel[0]

        if new_status == db.STATUS_NOT_STARTED:
            # Remove the row from DB so it's a clean reset
            db.reset_topic(topic_id)
            self.progress.pop(topic_id, None)
        else:
            db.set_status(topic_id, new_status)
            self.progress[topic_id] = new_status

        # Refresh everything that depends on progress
        self._refresh_topics_list()
        self._refresh_modules_list()
        self._refresh_overall_progress()

        # Reselect the topic so the user keeps context
        if self.topics_tree.exists(topic_id):
            self.topics_tree.selection_set(topic_id)
            self.topics_tree.see(topic_id)

    def _reset_all_confirm(self):
        confirm = messagebox.askyesno(
            "Reset All Progress",
            "This will clear ALL your progress across every module.\n\n"
            "Are you sure you want to continue?",
        )
        if confirm:
            db.reset_all()
            self.progress = {}
            self._refresh_topics_list()
            self._refresh_modules_list()
            self._refresh_overall_progress()


def main():
    root = tk.Tk()
    # Use a slightly nicer ttk theme if available
    try:
        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")
    except Exception:
        pass

    CodePathApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
