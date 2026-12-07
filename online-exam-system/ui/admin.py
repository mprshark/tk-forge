"""Admin screens: manage exams, manage questions, see every result."""

import csv
from tkinter import ttk, filedialog

import database
from widgets import (CrudTab, make_tree, fill_tree, show_error, show_info, combo_id, GOOD, BAD)


def make_exams_tab(parent, on_change):
    def load(text):
        like = text.strip().lower()
        return [(e["id"], e["title"], e["duration_min"], f"{e['pass_percent']:.0f}", e["questions"], e["marks"])
                for e in database.list_exams() if like in e["title"].lower()]

    return CrudTab(
        parent, "Exam details",
        fields=[{"key": "title", "label": "Exam title"},
                {"key": "duration", "label": "Duration (minutes)", "default": "10"},
                {"key": "pass_percent", "label": "Pass percent", "default": "40"}],
        columns=[("id", "ID", 45), ("title", "Title", 300), ("duration", "Minutes", 80),
                 ("pass_percent", "Pass %", 70), ("questions", "Questions", 90), ("marks", "Marks", 70)],
        load_rows=load, add=database.add_exam, update=database.update_exam,
        delete=database.delete_exam, on_change=on_change, form_columns=3, noun="exam")


class QuestionsTab(ttk.Frame):
    def __init__(self, parent, on_change):
        super().__init__(parent, padding=0)
        top = ttk.Frame(self, padding=(12, 12, 12, 0))
        top.pack(fill="x")
        ttk.Label(top, text="Exam").pack(side="left")
        self.exam = ttk.Combobox(top, state="readonly", width=44)
        self.exam.pack(side="left", padx=8)
        self.exam.bind("<<ComboboxSelected>>", lambda e: self.crud.refresh())

        def load(text):
            like = text.strip().lower()
            return [(q["id"], q["text"], q["opt_a"], q["opt_b"], q["opt_c"], q["opt_d"],
                     q["correct"], q["marks"]) for q in database.list_questions(self.exam_id() or 0)
                    if like in q["text"].lower()]

        self.crud = CrudTab(
            self, "Question",
            fields=[{"key": "text", "label": "Question"}, {"key": "a", "label": "Option A"},
                    {"key": "b", "label": "Option B"}, {"key": "c", "label": "Option C"},
                    {"key": "d", "label": "Option D"},
                    {"key": "correct", "label": "Correct option", "kind": "combo", "values": database.OPTIONS},
                    {"key": "marks", "label": "Marks", "default": "1"}],
            columns=[("id", "ID", 45), ("text", "Question", 300), ("a", "A", 110), ("b", "B", 110),
                     ("c", "C", 110), ("d", "D", 110), ("correct", "Ans", 45), ("marks", "Marks", 55)],
            load_rows=load, add=lambda d: database.add_question(self.exam_id(), d),
            update=database.update_question, delete=database.delete_question,
            on_change=on_change, form_columns=2, noun="question")
        self.crud.pack(fill="both", expand=True)

    def exam_id(self):
        return combo_id(self.exam.get())

    def refresh(self):
        options = [f"{e['id']} - {e['title']}" for e in database.list_exams()]
        self.exam["values"] = options
        if options and self.exam_id() not in [combo_id(o) for o in options]:
            self.exam.set(options[0])
        if not options:
            self.exam.set("")
        self.crud.refresh()


class ResultsTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=12)
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Label(bar, text="Exam").pack(side="left")
        self.exam = ttk.Combobox(bar, state="readonly", width=36)
        self.exam.pack(side="left", padx=8)
        self.exam.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        ttk.Button(bar, text="Export to CSV", command=self.export).pack(side="right")
        self.summary = ttk.Label(bar, style="Sub.TLabel")
        self.summary.pack(side="right", padx=12)
        frame, self.tree = make_tree(self, [
            ("student", "Student", 180), ("exam", "Exam", 220), ("score", "Score", 80),
            ("percent", "Percent", 70), ("result", "Result", 65), ("time", "Time", 70),
            ("date", "Taken on", 130)])
        frame.pack(fill="both", expand=True)
        self.tree.tag_configure("Pass", foreground=GOOD)
        self.tree.tag_configure("Fail", foreground=BAD)
        self.rows = []

    def refresh(self):
        options = ["All exams"] + [f"{e['id']} - {e['title']}" for e in database.list_exams()]
        self.exam["values"] = options
        if self.exam.get() not in options:
            self.exam.set(options[0])
        results = database.list_results(exam_id=combo_id(self.exam.get()))
        self.rows = []
        for r in results:
            m, s = divmod(r["seconds_taken"], 60)
            self.rows.append((r["student"], r["exam"], f"{r['score']} / {r['total']}", f"{r['percent']}%",
                              "Pass" if r["passed"] else "Fail", f"{m}m {s:02d}s", r["taken_on"]))
        fill_tree(self.tree, self.rows, tag_func=lambda r: r[4])
        passed = sum(1 for r in results if r["passed"])
        self.summary.config(text=f"{len(results)} attempt(s), {passed} passed")

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="results.csv",
                                            filetypes=[("CSV file", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["Student", "Exam", "Score", "Percent", "Result", "Time", "Taken on"])
                w.writerows(self.rows)
        except OSError as exc:
            show_error(f"Could not save the file:\n{exc}")
            return
        show_info(f"Saved to {path}")
