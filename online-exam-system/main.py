"""Online Examination System - entry point.   Run with:  python main.py

Admin login   : admin / admin123   (creates exams and questions, sees all results)
Student login : click "Create a new account" on the login screen.
"""

import tkinter as tk
from tkinter import ttk

import auth
import database
from widgets import apply_style, confirm
from ui.admin import make_exams_tab, QuestionsTab, ResultsTab
from ui.student import AvailableExamsTab, MyResultsTab
from ui.exam_taker import ExamFrame, ResultFrame


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Online Examination System")
        self.geometry("1050x700")
        self.minsize(900, 620)
        apply_style(self, primary="#6d28d9")
        database.init_db()
        auth.ensure_users(database.get_connection)
        database.seed_sample_exam()
        self.user = None
        self.exam_frame = None
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.show_login()

    def clear_window(self):
        for child in self.winfo_children():
            child.destroy()
        self.exam_frame = None

    def show_login(self):
        self.clear_window()
        self.user = None
        auth.LoginFrame(self, database.get_connection, self.after_login, "Online Examination System",
                        allow_register=True, register_role="student").pack(fill="both", expand=True)

    def after_login(self, user):
        self.user = user
        self.show_home()

    def header(self, title):
        bar = ttk.Frame(self, padding=(16, 12, 16, 0))
        bar.pack(fill="x")
        ttk.Label(bar, text=title, style="Title.TLabel").pack(side="left")
        ttk.Button(bar, text="Log out", command=self.show_login).pack(side="right")
        ttk.Label(bar, text=f"{self.user['full_name']} ({self.user['role']})").pack(side="right", padx=12)

    def show_home(self):
        self.clear_window()
        notebook = ttk.Notebook(self)
        if self.user["role"] == "admin":
            self.header("Online Examination System - Admin")
            self.tabs = [make_exams_tab(notebook, self.refresh_all), QuestionsTab(notebook, self.refresh_all),
                         ResultsTab(notebook)]
            names = ["Exams", "Questions", "All Results"]
        else:
            self.header("Online Examination System")
            self.tabs = [AvailableExamsTab(notebook, self.start_exam), MyResultsTab(notebook, self.user)]
            names = ["Available Exams", "My Results"]
        notebook.pack(fill="both", expand=True, padx=12, pady=12)
        for tab, name in zip(self.tabs, names):
            notebook.add(tab, text=name)
        self.refresh_all()

    def refresh_all(self):
        for tab in self.tabs:
            tab.refresh()

    def start_exam(self, exam):
        self.clear_window()
        self.exam_frame = ExamFrame(self, self.user, exam, self.show_result)
        self.exam_frame.pack(fill="both", expand=True)

    def show_result(self, evaluation, auto):
        self.clear_window()
        ResultFrame(self, self.user, evaluation, self.show_home).pack(fill="both", expand=True)

    def on_close(self):
        if self.exam_frame is not None and not self.exam_frame.finished:
            if not confirm("An exam is in progress.\nClosing now will submit your answers. Continue?"):
                return
            self.exam_frame.finish(auto=True)
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
