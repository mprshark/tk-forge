"""Personal Finance Management System - entry point.

Run with:  python main.py
"""

import tkinter as tk
from tkinter import ttk

import database
from widgets import apply_style
from ui.dashboard import Dashboard
from ui.transactions import TransactionsTab
from ui.budgets import BudgetsTab
from ui.reports import ReportsTab


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Personal Finance Manager")
        self.geometry("1050x700")
        self.minsize(900, 600)
        apply_style(self)
        database.init_db()

        months = database.recent_months(24)
        self.month_var = tk.StringVar(value=months[0])

        header = ttk.Frame(self, padding=(16, 12, 16, 0))
        header.pack(fill="x")
        ttk.Label(header, text="Personal Finance Manager", style="Title.TLabel").pack(side="left")
        month_box = ttk.Combobox(header, textvariable=self.month_var, values=months,
                                 state="readonly", width=10)
        month_box.pack(side="right")
        ttk.Label(header, text="Viewing month:").pack(side="right", padx=6)
        month_box.bind("<<ComboboxSelected>>", lambda e: self.refresh_all())

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=12, pady=12)
        self.tabs = [Dashboard(notebook, self), TransactionsTab(notebook, self),
                     BudgetsTab(notebook, self), ReportsTab(notebook, self)]
        for tab, name in zip(self.tabs, ["Dashboard", "Transactions", "Budgets", "Reports"]):
            notebook.add(tab, text=name)
        self.refresh_all()

    def refresh_all(self):
        """Called after any change so every tab shows fresh data."""
        for tab in self.tabs:
            tab.refresh()


if __name__ == "__main__":
    App().mainloop()
