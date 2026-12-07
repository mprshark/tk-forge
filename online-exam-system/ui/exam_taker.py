"""The exam-taking screen (with countdown timer) and the result screen."""

import time
import tkinter as tk
from tkinter import ttk, filedialog

import database
from widgets import confirm, show_info, show_error, BAD, GOOD, PRIMARY


class ExamFrame(ttk.Frame):
    """One student's attempt. Calls on_finish(evaluation, auto_submitted) when done."""

    def __init__(self, parent, user, exam, on_finish):
        super().__init__(parent, padding=16)
        self.user, self.exam, self.on_finish = user, exam, on_finish
        self.questions = database.questions_for_attempt(exam["id"])
        self.answers = {}            # question id -> 'A'..'D'
        self.index = 0
        self.remaining = exam["duration_min"] * 60
        self.started = time.monotonic()
        self.finished = False
        self.choice = tk.StringVar()

        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Label(top, text=exam["title"], style="Title.TLabel").pack(side="left")
        self.timer = ttk.Label(top, text="", font=("Segoe UI", 18, "bold"))
        self.timer.pack(side="right")
        ttk.Label(top, text="Time left:").pack(side="right", padx=8)

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True, pady=12)
        card = ttk.Frame(body, style="Card.TFrame", padding=20)
        card.pack(side="left", fill="both", expand=True)
        self.progress = ttk.Label(card, style="CardTitle.TLabel")
        self.progress.pack(anchor="w")
        self.question = ttk.Label(card, font=("Segoe UI", 14, "bold"), background="white",
                                  wraplength=620, justify="left")
        self.question.pack(anchor="w", pady=(8, 16))
        style = ttk.Style()
        style.configure("Opt.TRadiobutton", background="white", font=("Segoe UI", 12))
        self.radios = {}
        for letter in database.OPTIONS:
            rb = ttk.Radiobutton(card, variable=self.choice, value=letter, style="Opt.TRadiobutton",
                                 command=self.save_choice)
            rb.pack(anchor="w", pady=6)
            self.radios[letter] = rb

        side = ttk.LabelFrame(body, text="Questions", padding=10)
        side.pack(side="right", fill="y", padx=(16, 0))
        self.palette = []
        for i in range(len(self.questions)):
            b = tk.Button(side, text=str(i + 1), width=3, relief="flat",
                          command=lambda n=i: self.go(n))
            b.grid(row=i // 5, column=i % 5, padx=2, pady=2)
            self.palette.append(b)
        ttk.Label(side, text="Green = answered\nGrey = not yet", style="Sub.TLabel").grid(
            row=(len(self.questions) // 5) + 1, column=0, columnspan=5, pady=(10, 0), sticky="w")

        nav = ttk.Frame(self)
        nav.pack(fill="x")
        ttk.Button(nav, text="< Previous", command=lambda: self.go(self.index - 1)).pack(side="left")
        ttk.Button(nav, text="Next >", command=lambda: self.go(self.index + 1)).pack(side="left", padx=8)
        ttk.Button(nav, text="Submit exam", style="Accent.TButton", command=self.submit).pack(side="right")

        self.show_question()
        self.update_timer()
        self.tick_id = self.after(1000, self.tick)

    # ----- navigation -----
    def go(self, n):
        if 0 <= n < len(self.questions):
            self.index = n
            self.show_question()

    def show_question(self):
        q = self.questions[self.index]
        self.progress.config(text=f"Question {self.index + 1} of {len(self.questions)}   |   {q['marks']} mark(s)")
        self.question.config(text=q["text"])
        for letter, rb in self.radios.items():
            rb.config(text=f"{letter}.  {q['options'][letter]}")
        self.choice.set(self.answers.get(q["id"], ""))
        self.paint_palette()

    def save_choice(self):
        self.answers[self.questions[self.index]["id"]] = self.choice.get()
        self.paint_palette()

    def paint_palette(self):
        for i, b in enumerate(self.palette):
            answered = self.questions[i]["id"] in self.answers
            b.config(bg=GOOD if answered else "#d9dde3", fg="white" if answered else "black",
                     relief="solid" if i == self.index else "flat", bd=2 if i == self.index else 0)

    # ----- timer -----
    def update_timer(self):
        minutes, seconds = divmod(max(self.remaining, 0), 60)
        self.timer.config(text=f"{minutes:02d}:{seconds:02d}",
                          foreground=BAD if self.remaining <= 60 else "#333333")

    def tick(self):
        if self.finished:
            return
        self.remaining -= 1
        self.update_timer()
        if self.remaining <= 0:
            show_info("Time is up! Your answers are being submitted.", "Time up")
            self.finish(auto=True)
        else:
            self.tick_id = self.after(1000, self.tick)

    # ----- submitting -----
    def submit(self):
        unanswered = len(self.questions) - len(self.answers)
        message = "Submit your exam now?"
        if unanswered:
            message = f"You have {unanswered} unanswered question(s).\n\nSubmit anyway?"
        if confirm(message, "Submit exam"):
            self.finish(auto=False)

    def finish(self, auto):
        if self.finished:
            return
        self.finished = True
        self.after_cancel(self.tick_id) if getattr(self, "tick_id", None) else None
        evaluation = database.evaluate(self.exam["id"], self.answers)
        database.save_result(self.user["username"], self.exam["id"], evaluation,
                             time.monotonic() - self.started)
        self.on_finish(evaluation, auto)


class ResultFrame(ttk.Frame):
    def __init__(self, parent, user, evaluation, on_back):
        super().__init__(parent, padding=20)
        self.slip = database.result_slip(evaluation, user["full_name"])
        verdict = "PASSED" if evaluation["passed"] else "FAILED"
        ttk.Label(self, text=f"{evaluation['exam_title']} - Result", style="Title.TLabel").pack(anchor="w")
        ttk.Label(self, text=verdict, font=("Segoe UI", 28, "bold"),
                  foreground=GOOD if evaluation["passed"] else BAD).pack(anchor="w", pady=(10, 0))
        ttk.Label(self, font=("Segoe UI", 13), text=(
            f"Score {evaluation['score']} / {evaluation['total']}   ({evaluation['percent']}%)   "
            f"|   {evaluation['right']} of {evaluation['count']} correct   "
            f"|   pass mark {evaluation['pass_percent']}%")).pack(anchor="w", pady=(0, 10))
        box = tk.Text(self, font=("Consolas", 10), wrap="word", relief="solid", borderwidth=1)
        bar = ttk.Scrollbar(self, orient="vertical", command=box.yview)
        box.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        box.pack(fill="both", expand=True)
        box.insert("1.0", self.slip)
        box.config(state="disabled")
        row = ttk.Frame(self)
        row.pack(fill="x", pady=(10, 0), before=box)
        ttk.Button(row, text="Back to my exams", style="Accent.TButton", command=on_back).pack(side="left")
        ttk.Button(row, text="Save result slip (.txt)", command=self.save).pack(side="left", padx=8)

    def save(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt", initialfile="result-slip.txt",
                                            filetypes=[("Text file", "*.txt")])
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(self.slip)
            except OSError as exc:
                show_error(f"Could not save the file:\n{exc}")
                return
            show_info(f"Saved to {path}")
