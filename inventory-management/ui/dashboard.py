"""Dashboard tab: stock at a glance."""

from tkinter import ttk

import database


class Dashboard(ttk.Frame):
    CARDS = [("products", "Products"), ("units", "Units in stock"),
             ("value", "Stock value at cost (Rs)"), ("low", "Items to reorder")]

    def __init__(self, parent):
        super().__init__(parent, padding=16)
        self.values = {}
        for i, (key, title) in enumerate(self.CARDS):
            card = ttk.Frame(self, style="Card.TFrame", padding=16)
            card.grid(row=0, column=i, padx=8, pady=8, sticky="nsew")
            ttk.Label(card, text=title, style="CardTitle.TLabel").pack(anchor="w")
            self.values[key] = ttk.Label(card, text="0", style="CardValue.TLabel")
            self.values[key].pack(anchor="w")
            self.columnconfigure(i, weight=1)
        from widgets import make_tree
        ttk.Label(self, text="Low stock", style="Sub.TLabel").grid(row=1, column=0, sticky="w", padx=8, pady=(16, 2))
        frame, self.tree = make_tree(self, [("name", "Product", 260), ("category", "Category", 140),
                                            ("qty", "In stock", 80), ("lvl", "Reorder at", 80)], height=12)
        frame.grid(row=2, column=0, columnspan=4, sticky="nsew", padx=8)
        self.rowconfigure(2, weight=1)

    def refresh(self):
        from widgets import fill_tree
        stats = database.inventory_stats()
        for key, value in stats.items():
            self.values[key].config(text=f"{value:,.0f}")
        fill_tree(self.tree, [(p["name"], p["category"], p["quantity"], p["reorder_level"])
                              for p in database.low_stock()])
