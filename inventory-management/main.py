"""Inventory Management System - entry point.   Run with:  python main.py"""

import tkinter as tk
from tkinter import ttk

import auth
import database
from widgets import apply_style
from ui.dashboard import Dashboard
from ui.products import make_products_tab
from ui.stock import StockTab
from ui.pos import SalesTab
from ui.reports import ReportsTab


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Inventory Management System")
        self.geometry("1150x740")
        self.minsize(1000, 650)
        apply_style(self, primary="#b45309")
        database.init_db()
        auth.ensure_users(database.get_connection)
        self.show_login()

    def clear_window(self):
        for child in self.winfo_children():
            child.destroy()

    def show_login(self):
        self.clear_window()
        auth.LoginFrame(self, database.get_connection, self.show_main,
                        "Inventory Management System").pack(fill="both", expand=True)

    def show_main(self, user):
        self.clear_window()
        header = ttk.Frame(self, padding=(16, 12, 16, 0))
        header.pack(fill="x")
        ttk.Label(header, text="Inventory Management System", style="Title.TLabel").pack(side="left")
        ttk.Button(header, text="Log out", command=self.show_login).pack(side="right")
        ttk.Label(header, text=f"Signed in as {user['full_name']}").pack(side="right", padx=12)

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=12, pady=12)
        self.tabs = [Dashboard(notebook), make_products_tab(notebook, user, self.refresh_all),
                     StockTab(notebook, user, self.refresh_all), SalesTab(notebook, user, self.refresh_all),
                     ReportsTab(notebook)]
        for tab, name in zip(self.tabs, ["Dashboard", "Products", "Stock", "Sales (POS)", "Reports"]):
            notebook.add(tab, text=name)
        self.refresh_all()

    def refresh_all(self):
        for tab in self.tabs:
            tab.refresh()


if __name__ == "__main__":
    App().mainloop()
