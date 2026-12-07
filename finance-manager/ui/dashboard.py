"""Dashboard tab: summary cards plus two charts."""

import tkinter as tk
from tkinter import ttk

import database
from ui import charts


class Dashboard(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app

        cards = ttk.Frame(self)
        cards.pack(fill="x")
        self.card_values = {}
        for key, title in (("income", "Income"), ("expense", "Expenses"),
                           ("balance", "Balance")):
            card = ttk.Frame(cards, style="Card.TFrame", padding=14)
            card.pack(side="left", fill="x", expand=True, padx=6)
            ttk.Label(card, text=title, style="CardTitle.TLabel").pack(anchor="w")
            value = ttk.Label(card, text="₹0", style="CardValue.TLabel")
            value.pack(anchor="w")
            self.card_values[key] = value

        row = ttk.Frame(self)
        row.pack(fill="both", expand=True, pady=(12, 0))
        self.pie = tk.Canvas(row, width=460, height=300, bg="white",
                             highlightthickness=1, highlightbackground="#d0d5dd")
        self.pie.pack(side="left", fill="both", expand=True, padx=6)
        self.bars = tk.Canvas(row, width=460, height=300, bg="white",
                              highlightthickness=1, highlightbackground="#d0d5dd")
        self.bars.pack(side="left", fill="both", expand=True, padx=6)
        self.pie.bind("<Configure>", lambda e: self.draw_charts())
        self.bars.bind("<Configure>", lambda e: self.draw_charts())

    def refresh(self):
        month = self.app.month_var.get()
        summary = database.monthly_summary(month)
        for key in ("income", "expense", "balance"):
            value = summary[key]
            sign = "-" if value < 0 else ""
            self.card_values[key].config(text=f"{sign}₹{abs(value):,.2f}")
        self.draw_charts()

    def draw_charts(self):
        month = self.app.month_var.get()
        charts.draw_pie(self.pie, database.expense_by_category(month),
                        f"Where the money went ({month})")
        last_six = list(reversed(database.recent_months(6)))
        charts.draw_bars(self.bars, database.monthly_trend(last_six),
                         "Income vs expenses (last 6 months)")
