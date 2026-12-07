"""Reports tab: sales totals, best sellers, stock value, CSV export."""

import csv
from tkinter import ttk, filedialog

import database
from widgets import make_tree, fill_tree, show_error, show_info


class ReportsTab(ttk.Frame):
    CARDS = [("revenue", "Revenue (Rs)"), ("profit", "Estimated profit (Rs)"),
             ("sales", "Sales made"), ("items", "Items sold"), ("value", "Stock value at cost (Rs)")]

    def __init__(self, parent):
        super().__init__(parent, padding=12)
        bar = ttk.Frame(self)
        bar.pack(fill="x")
        ttk.Label(bar, text="Period").pack(side="left")
        self.period = ttk.Combobox(bar, state="readonly", width=12, values=["Today", "This month", "All time"])
        self.period.set("Today")
        self.period.pack(side="left", padx=8)
        self.period.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        ttk.Button(bar, text="Export sales to CSV", command=self.export).pack(side="right")

        cards = ttk.Frame(self)
        cards.pack(fill="x", pady=10)
        self.values = {}
        for key, title in self.CARDS:
            card = ttk.Frame(cards, style="Card.TFrame", padding=12)
            card.pack(side="left", fill="x", expand=True, padx=4)
            ttk.Label(card, text=title, style="CardTitle.TLabel").pack(anchor="w")
            self.values[key] = ttk.Label(card, text="0", style="CardValue.TLabel")
            self.values[key].pack(anchor="w")

        panes = ttk.Frame(self)
        panes.pack(fill="both", expand=True)
        left = ttk.Frame(panes)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        ttk.Label(left, text="Best sellers", style="Sub.TLabel").pack(anchor="w")
        frame, self.top = make_tree(left, [("name", "Product", 200), ("qty", "Units", 60), ("rev", "Revenue", 90)])
        frame.pack(fill="both", expand=True)
        right = ttk.Frame(panes)
        right.pack(side="left", fill="both", expand=True)
        ttk.Label(right, text="Sales", style="Sub.TLabel").pack(anchor="w")
        frame, self.sales = make_tree(right, [("id", "Sale", 50), ("when", "When", 120),
                                              ("items", "Items", 50), ("total", "Total", 90), ("by", "By", 70)])
        frame.pack(fill="both", expand=True)
        self.rows = []

    def refresh(self):
        period = self.period.get()
        s = database.sales_summary(period)
        self.values["revenue"].config(text=f"{s['revenue']:,.2f}")
        self.values["profit"].config(text=f"{s['profit']:,.2f}")
        self.values["sales"].config(text=str(s["sales"]))
        self.values["items"].config(text=str(s["items"]))
        self.values["value"].config(text=f"{database.inventory_stats()['value']:,.2f}")
        fill_tree(self.top, [(t["name"], t["qty"], f"{t['revenue']:.2f}") for t in database.top_products(period)])
        self.rows = [(r["id"], r["sold_on"], r["items"], f"{r['total']:.2f}", r["username"])
                     for r in database.list_sales(period)]
        fill_tree(self.sales, self.rows)

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="sales-report.csv",
                                            filetypes=[("CSV file", "*.csv")])
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["Sale", "When", "Items", "Total", "By"])
                w.writerows(self.rows)
        except OSError as exc:
            show_error(f"Could not save the file:\n{exc}")
            return
        show_info(f"Saved to {path}")
