"""Student home: available exams and personal results."""

from tkinter import ttk

import database
from widgets import make_tree, fill_tree, selected, show_error, confirm, GOOD, BAD


class AvailableExamsTab(ttk.Frame):
    def __init__(self, parent, on_start):
        super().__init__(parent, padding=12)
        self.on_start = on_start
        ttk.Label(self, text="Choose an exam and press Start. The timer begins immediately.",
                  style="Sub.TLabel").pack(anchor="w", pady=(0, 8))
        frame, self.tree = make_tree(self, [
            ("id", "ID", 45), ("title", "Exam", 300), ("duration", "Minutes", 80),
            ("questions", "Questions", 90), ("marks", "Total marks", 100), ("pass", "Pass %", 80)])
        frame.pack(fill="both", expand=True)
        ttk.Button(self, text="Start selected exam", style="Accent.TButton",
                   command=self.start).pack(anchor="w", pady=(10, 0))

    def start(self):
        row = selected(self.tree)
        if not row:
            show_error("Select an exam first.")
            return
        if confirm(f"Start '{row[1]}' now?\nYou will have {row[2]} minutes.", "Start exam"):
            self.on_start(database.get_exam(int(row[0])))

    def refresh(self):
        fill_tree(self.tree, [(e["id"], e["title"], e["duration_min"], e["questions"],
                               e["marks"], f"{e['pass_percent']:.0f}")
                              for e in database.list_exams(only_ready=True)])


class MyResultsTab(ttk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent, padding=12)
        self.user = user
        frame, self.tree = make_tree(self, [
            ("exam", "Exam", 250), ("score", "Score", 90), ("percent", "Percent", 80),
            ("result", "Result", 80), ("time", "Time taken", 90), ("date", "Taken on", 130)])
        frame.pack(fill="both", expand=True)
        self.tree.tag_configure("Pass", foreground=GOOD)
        self.tree.tag_configure("Fail", foreground=BAD)

    def refresh(self):
        rows = []
        for r in database.list_results(username=self.user["username"]):
            m, s = divmod(r["seconds_taken"], 60)
            rows.append((r["exam"], f"{r['score']} / {r['total']}", f"{r['percent']}%",
                         "Pass" if r["passed"] else "Fail", f"{m}m {s:02d}s", r["taken_on"]))
        fill_tree(self.tree, rows, tag_func=lambda r: r[3])
