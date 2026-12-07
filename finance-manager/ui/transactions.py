"""Transactions tab: add, edit, delete, filter and search."""

from tkinter import ttk

import database
from widgets import (Form, make_tree, fill_tree, selected, show_error, confirm,
                     today, GOOD, BAD)


class TransactionsTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app
        self.selected_id = None

        box = ttk.LabelFrame(self, text="Add / edit a transaction", padding=10)
        box.pack(fill="x")
        self.form = Form(box, [
            {"key": "type", "label": "Type", "kind": "combo",
             "values": ["Income", "Expense"], "default": "Expense"},
            {"key": "category", "label": "Category", "kind": "combo",
             "values": database.EXPENSE_CATEGORIES, "state": "normal"},
            {"key": "amount", "label": "Amount (₹)"},
            {"key": "date", "label": "Date (YYYY-MM-DD)", "default": today()},
            {"key": "note", "label": "Note"},
        ], columns=3)
        self.form.pack(fill="x")
        self.form.vars["type"].trace_add("write", self.update_categories)

        buttons = ttk.Frame(box)
        buttons.pack(fill="x", pady=(8, 0))
        ttk.Button(buttons, text="Add", style="Accent.TButton",
                   command=self.add).pack(side="left", padx=(0, 6))
        ttk.Button(buttons, text="Update selected", command=self.update).pack(side="left", padx=6)
        ttk.Button(buttons, text="Delete selected", style="Danger.TButton",
                   command=self.delete).pack(side="left", padx=6)
        ttk.Button(buttons, text="Clear form", command=self.clear_form).pack(side="left", padx=6)

        flt = ttk.Frame(self)
        flt.pack(fill="x", pady=(12, 4))
        ttk.Label(flt, text="Month").pack(side="left")
        self.f_month = ttk.Combobox(flt, state="readonly", width=10,
                                    values=["All"] + database.recent_months(24))
        self.f_month.set("All")
        self.f_month.pack(side="left", padx=(4, 14))
        ttk.Label(flt, text="Type").pack(side="left")
        self.f_type = ttk.Combobox(flt, state="readonly", width=9,
                                   values=["All", "Income", "Expense"])
        self.f_type.set("All")
        self.f_type.pack(side="left", padx=(4, 14))
        ttk.Label(flt, text="Search").pack(side="left")
        self.f_search = ttk.Entry(flt, width=24)
        self.f_search.pack(side="left", padx=4)
        for w in (self.f_month, self.f_type):
            w.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        self.f_search.bind("<KeyRelease>", lambda e: self.refresh())

        frame, self.tree = make_tree(self, [
            ("id", "ID", 50), ("date", "Date", 100), ("type", "Type", 80),
            ("category", "Category", 130), ("amount", "Amount (₹)", 110),
            ("note", "Note", 320)])
        frame.pack(fill="both", expand=True)
        self.tree.tag_configure("Income", foreground=GOOD)
        self.tree.tag_configure("Expense", foreground=BAD)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.count_label = ttk.Label(self, style="Sub.TLabel")
        self.count_label.pack(anchor="w", pady=(4, 0))

    # ----- helpers -----
    def update_categories(self, *_):
        cats = (database.INCOME_CATEGORIES if self.form.vars["type"].get() == "Income"
                else database.EXPENSE_CATEGORIES)
        self.form.set_values("category", cats)
        if self.form.vars["category"].get() not in cats:
            self.form.vars["category"].set("")

    def clear_form(self):
        self.selected_id = None
        self.form.clear()
        self.tree.selection_remove(self.tree.selection())

    def on_select(self, _event=None):
        row = selected(self.tree)
        if not row:
            return
        self.selected_id = int(row[0])
        self.form.set({"type": row[2]})
        self.update_categories()
        self.form.set({"category": row[3], "amount": row[4].replace(",", ""),
                       "date": row[1], "note": row[5]})

    def _form_values(self):
        d = self.form.get()
        return d["type"], d["category"], d["amount"], d["date"], d["note"]

    # ----- actions -----
    def add(self):
        try:
            database.add_transaction(*self._form_values())
        except ValueError as exc:
            show_error(str(exc))
            return
        self.clear_form()
        self.app.refresh_all()

    def update(self):
        if self.selected_id is None:
            show_error("Click a transaction in the table first.")
            return
        try:
            database.update_transaction(self.selected_id, *self._form_values())
        except ValueError as exc:
            show_error(str(exc))
            return
        self.clear_form()
        self.app.refresh_all()

    def delete(self):
        if self.selected_id is None:
            show_error("Click a transaction in the table first.")
            return
        if confirm("Delete this transaction permanently?"):
            database.delete_transaction(self.selected_id)
            self.clear_form()
            self.app.refresh_all()

    def refresh(self):
        month = None if self.f_month.get() in ("", "All") else self.f_month.get()
        t_type = None if self.f_type.get() in ("", "All") else self.f_type.get()
        rows = database.get_transactions(month, t_type, self.f_search.get())
        fill_tree(self.tree,
                  [(r["id"], r["date"], r["type"], r["category"],
                    f"{r['amount']:.2f}", r["note"]) for r in rows],
                  tag_func=lambda row: row[2])
        self.count_label.config(text=f"{len(rows)} transaction(s) shown")
