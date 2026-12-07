"""Reports tab: a readable monthly report that can be exported to CSV."""

import csv
import tkinter as tk
from tkinter import ttk, filedialog

import database
from widgets import show_info, show_error


def build_report(month):
    s = database.monthly_summary(month)
    lines = [f"MONTHLY REPORT - {month}", "=" * 52, "",
             f"Total income   : ₹{s['income']:>12,.2f}",
             f"Total expenses : ₹{s['expense']:>12,.2f}",
             f"Balance        : ₹{s['balance']:>12,.2f}"]
    if s["income"] > 0:
        lines.append(f"Savings rate   : {s['balance'] / s['income'] * 100:>11.1f} %")
    lines += ["", "EXPENSES BY CATEGORY", "-" * 52]
    breakdown = database.expense_by_category(month)
    if not breakdown:
        lines.append("(no expenses this month)")
    for cat, total in breakdown:
        share = total / s["expense"] * 100 if s["expense"] else 0
        lines.append(f"{cat:<18} ₹{total:>12,.2f}   {share:5.1f} %")
    lines += ["", "BUDGETS", "-" * 52]
    status = database.budget_status(month)
    if not status:
        lines.append("(no budgets set)")
    for cat, limit, spent, pct in status:
        flag = "OVER BUDGET" if pct >= 100 else "ok"
        lines.append(f"{cat:<18} ₹{spent:>9,.0f} of ₹{limit:>9,.0f}  {pct:5.0f} %  {flag}")
    lines += ["", "TRANSACTIONS", "-" * 52]
    rows = database.get_transactions(month)
    if not rows:
        lines.append("(none)")
    for r in sorted(rows, key=lambda r: (r["date"], r["id"])):
        sign = "+" if r["type"] == "Income" else "-"
        lines.append(f"{r['date']}  {r['category']:<14} {sign}₹{r['amount']:>10,.2f}  {r['note']}")
    return "\n".join(lines)


class ReportsTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Button(bar, text="Export this month to CSV", style="Accent.TButton",
                   command=self.export_csv).pack(side="left")
        self.text = tk.Text(self, font=("Consolas", 10), wrap="none", relief="solid",
                            borderwidth=1, state="disabled")
        scroll = ttk.Scrollbar(self, orient="vertical", command=self.text.yview)
        self.text.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.text.pack(fill="both", expand=True)

    def refresh(self):
        self.text.config(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", build_report(self.app.month_var.get()))
        self.text.config(state="disabled")

    def export_csv(self):
        month = self.app.month_var.get()
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", initialfile=f"report-{month}.csv",
            filetypes=[("CSV file", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Date", "Type", "Category", "Amount", "Note"])
                for r in database.get_transactions(month):
                    writer.writerow([r["date"], r["type"], r["category"], r["amount"], r["note"]])
        except OSError as exc:
            show_error(f"Could not save the file:\n{exc}")
            return
        show_info(f"Saved to {path}")
