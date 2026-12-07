"""Budgets tab: set a monthly limit per category and watch the progress."""

from tkinter import ttk

import database
from widgets import (Form, make_tree, fill_tree, selected, show_error, confirm,
                     BAD, WARN, GOOD)


class BudgetsTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app

        box = ttk.LabelFrame(self, text="Monthly budget for a category", padding=10)
        box.pack(fill="x")
        self.form = Form(box, [
            {"key": "category", "label": "Category", "kind": "combo",
             "values": database.EXPENSE_CATEGORIES},
            {"key": "limit", "label": "Monthly limit (₹)"},
        ], columns=2)
        self.form.pack(side="left")
        ttk.Button(box, text="Save budget", style="Accent.TButton",
                   command=self.save).pack(side="left", padx=(20, 6))
        ttk.Button(box, text="Remove budget", style="Danger.TButton",
                   command=self.remove).pack(side="left", padx=6)

        self.title = ttk.Label(self, style="Sub.TLabel")
        self.title.pack(anchor="w", pady=(14, 4))
        frame, self.tree = make_tree(self, [
            ("category", "Category", 150), ("limit", "Limit (₹)", 110),
            ("spent", "Spent (₹)", 110), ("used", "Used", 80), ("status", "Status", 200)])
        frame.pack(fill="both", expand=True)
        self.tree.tag_configure("over", foreground=BAD)
        self.tree.tag_configure("near", foreground=WARN)
        self.tree.tag_configure("ok", foreground=GOOD)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def on_select(self, _event=None):
        row = selected(self.tree)
        if row:
            self.form.set({"category": row[0], "limit": row[1].replace(",", "")})

    def save(self):
        d = self.form.get()
        try:
            if not d["category"]:
                raise ValueError("Choose a category.")
            database.set_budget(d["category"], d["limit"])
        except ValueError as exc:
            show_error(str(exc))
            return
        self.form.clear()
        self.app.refresh_all()

    def remove(self):
        row = selected(self.tree)
        if row and confirm(f"Remove the budget for {row[0]}?"):
            database.delete_budget(row[0])
            self.form.clear()
            self.app.refresh_all()

    def refresh(self):
        month = self.app.month_var.get()
        self.title.config(text=f"Progress for {month}")
        rows = []
        for category, limit, spent, pct in database.budget_status(month):
            if pct >= 100:
                status = f"Over budget by ₹{spent - limit:,.0f}"
            elif pct >= 80:
                status = f"Careful: ₹{limit - spent:,.0f} left"
            else:
                status = f"₹{limit - spent:,.0f} left"
            rows.append((category, f"{limit:,.0f}", f"{spent:,.2f}", f"{pct:.0f}%", status))

        def tag(row):
            pct = float(row[3].rstrip("%"))
            return "over" if pct >= 100 else "near" if pct >= 80 else "ok"

        fill_tree(self.tree, rows, tag_func=tag)
