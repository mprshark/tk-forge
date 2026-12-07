"""Stock tab: receive or remove stock, see the movement log and low-stock alerts."""

from tkinter import ttk

import database
from widgets import (make_tree, fill_tree, show_error, searchable_combo, combo_id, BAD, GOOD)

ACTIONS = ["Stock in (received)", "Stock out (damaged / lost)"]


def product_options():
    return [f"{p['id']} - {p['name']}" for p in database.search_products("")]


class StockTab(ttk.Frame):
    def __init__(self, parent, user, on_change):
        super().__init__(parent, padding=12)
        self.user, self.on_change = user, on_change

        box = ttk.LabelFrame(self, text="Change stock", padding=10)
        box.pack(fill="x")
        ttk.Label(box, text="Scan barcode").grid(row=0, column=0, sticky="w", pady=4)
        self.scan = ttk.Entry(box, width=22)
        self.scan.grid(row=0, column=1, padx=(6, 18))
        self.scan.bind("<Return>", lambda e: self.scan_code())
        ttk.Label(box, text="Product").grid(row=0, column=2, sticky="w")
        self.product = ttk.Combobox(box, width=34)
        self.product.grid(row=0, column=3, padx=(6, 18))
        self.product.bind("<<ComboboxSelected>>", lambda e: self.refresh_log())
        searchable_combo(self.product, product_options)
        self.current = ttk.Label(box, text="", font=("Segoe UI", 10, "bold"))
        self.current.grid(row=0, column=4, sticky="w")
        ttk.Label(box, text="Action").grid(row=1, column=0, sticky="w", pady=4)
        self.action = ttk.Combobox(box, state="readonly", values=ACTIONS, width=24)
        self.action.set(ACTIONS[0])
        self.action.grid(row=1, column=1, padx=(6, 18))
        ttk.Label(box, text="Quantity").grid(row=1, column=2, sticky="w")
        self.qty = ttk.Entry(box, width=10)
        self.qty.grid(row=1, column=3, sticky="w", padx=(6, 0))
        ttk.Label(box, text="Reason").grid(row=1, column=4, sticky="w", padx=(18, 0))
        self.reason = ttk.Entry(box, width=26)
        self.reason.grid(row=1, column=5, padx=6)
        ttk.Button(box, text="Apply", style="Accent.TButton", command=self.apply).grid(row=1, column=6, padx=6)
        ttk.Label(box, style="Sub.TLabel",
                  text="A barcode scanner types the code and presses Enter, so it works in the box above."
                  ).grid(row=2, column=0, columnspan=7, sticky="w", pady=(4, 0))

        panes = ttk.Frame(self)
        panes.pack(fill="both", expand=True, pady=(12, 0))
        left = ttk.Frame(panes)
        left.pack(side="left", fill="both", expand=True)
        ttk.Label(left, text="Stock movement log (all products, or the one selected above)",
                  style="Sub.TLabel").pack(anchor="w")
        frame, self.log = make_tree(left, [("when", "When", 120), ("product", "Product", 170),
                                           ("change", "Change", 60), ("reason", "Reason", 150),
                                           ("user", "By", 70)])
        frame.pack(fill="both", expand=True)
        self.log.tag_configure("in", foreground=GOOD)
        self.log.tag_configure("out", foreground=BAD)
        right = ttk.Frame(panes)
        right.pack(side="left", fill="both", padx=(14, 0))
        ttk.Label(right, text="Low stock - reorder these", style="Sub.TLabel").pack(anchor="w")
        frame, self.low = make_tree(right, [("name", "Product", 160), ("qty", "Left", 50), ("lvl", "Min", 50)])
        frame.pack(fill="both", expand=True)
        self.low.tag_configure("low", foreground=BAD)

    def scan_code(self):
        product = database.get_by_barcode(self.scan.get())
        if product is None:
            show_error(f"No product has the barcode '{self.scan.get().strip()}'.")
            return
        self.product.set(f"{product['id']} - {product['name']}")
        self.scan.delete(0, "end")
        self.qty.focus_set()
        self.refresh_log()

    def apply(self):
        pid = combo_id(self.product.get())
        try:
            qty = int(self.qty.get())
            if qty < 1:
                raise ValueError
        except ValueError:
            show_error("Quantity must be a whole number of at least 1.")
            return
        change = qty if self.action.get() == ACTIONS[0] else -qty
        try:
            database.adjust_stock(pid, change, self.reason.get(), self.user["username"])
        except ValueError as exc:
            show_error(str(exc))
            return
        self.qty.delete(0, "end")
        self.reason.delete(0, "end")
        self.on_change()

    def refresh_log(self):
        pid = combo_id(self.product.get())
        product = database.get_product(pid) if pid else None
        self.current.config(text=f"In stock: {product['quantity']}" if product else "")
        rows = database.list_movements(pid)
        fill_tree(self.log, [(m["moved_on"], m["product"], f"{m['change']:+d}", m["reason"], m["username"])
                             for m in rows], tag_func=lambda r: "in" if r[2].startswith("+") else "out")

    def refresh(self):
        self.product["values"] = product_options()
        self.refresh_log()
        fill_tree(self.low, [(p["name"], p["quantity"], p["reorder_level"]) for p in database.low_stock()],
                  tag_func=lambda r: "low")
