"""Sales tab: a small point-of-sale with barcode entry."""

import tkinter as tk
from tkinter import ttk, filedialog

import database
from widgets import (make_tree, fill_tree, selected, show_error, show_info,
                     searchable_combo, combo_id, BAD, GOOD)
from ui.stock import product_options


class SalesTab(ttk.Frame):
    def __init__(self, parent, user, on_change):
        super().__init__(parent, padding=12)
        self.user, self.on_change = user, on_change
        self.cart = {}   # product id -> quantity

        box = ttk.LabelFrame(self, text="Add items", padding=10)
        box.pack(fill="x")
        ttk.Label(box, text="Scan barcode").grid(row=0, column=0, sticky="w")
        self.scan = ttk.Entry(box, width=24, font=("Segoe UI", 12))
        self.scan.grid(row=0, column=1, padx=(6, 18))
        self.scan.bind("<Return>", lambda e: self.scan_code())
        ttk.Label(box, text="or choose").grid(row=0, column=2)
        self.product = ttk.Combobox(box, width=34)
        self.product.grid(row=0, column=3, padx=6)
        searchable_combo(self.product, product_options)
        ttk.Button(box, text="Add to cart", command=self.add_chosen).grid(row=0, column=4, padx=6)
        self.status = ttk.Label(box, text="Scan or type a barcode and press Enter.", style="Sub.TLabel")
        self.status.grid(row=1, column=0, columnspan=5, sticky="w", pady=(6, 0))

        ttk.Label(self, text="Cart", style="Sub.TLabel").pack(anchor="w", pady=(12, 2))
        frame, self.tree = make_tree(self, [("id", "ID", 40), ("barcode", "Barcode", 110),
                                            ("name", "Item", 280), ("qty", "Qty", 60),
                                            ("price", "Price", 80), ("total", "Line total", 100)], height=9)
        frame.pack(fill="both", expand=True)
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(8, 0))
        ttk.Button(bar, text="+1", width=4, command=lambda: self.bump(1)).pack(side="left")
        ttk.Button(bar, text="-1", width=4, command=lambda: self.bump(-1)).pack(side="left", padx=4)
        ttk.Button(bar, text="Remove item", command=self.remove).pack(side="left", padx=4)
        ttk.Button(bar, text="Clear cart", command=self.clear).pack(side="left", padx=4)
        ttk.Button(bar, text="Checkout", style="Accent.TButton", command=self.checkout).pack(side="right")
        self.total = ttk.Label(bar, text="Total: Rs 0.00", font=("Segoe UI", 16, "bold"))
        self.total.pack(side="right", padx=20)

    # ----- cart -----
    def put(self, product, qty=1):
        have = self.cart.get(product["id"], 0)
        if have + qty > product["quantity"]:
            self.set_status(f"Only {product['quantity']} of {product['name']} in stock.", bad=True)
            return
        self.cart[product["id"]] = have + qty
        self.set_status(f"Added: {product['name']}", bad=False)
        self.draw()

    def set_status(self, text, bad):
        self.status.config(text=text, foreground=BAD if bad else GOOD)

    def scan_code(self):
        code = self.scan.get().strip()
        if not code:
            return
        product = database.get_by_barcode(code)
        self.scan.delete(0, "end")
        if product is None:
            self.set_status(f"Barcode '{code}' not found.", bad=True)
        else:
            self.put(product)

    def add_chosen(self):
        pid = combo_id(self.product.get())
        product = database.get_product(pid) if pid else None
        if product is None:
            show_error("Choose a product first.")
            return
        self.put(product)

    def bump(self, delta):
        row = selected(self.tree)
        if not row:
            return
        pid = int(row[0])
        product = database.get_product(pid)
        new_qty = self.cart[pid] + delta
        if new_qty < 1:
            return self.remove()
        if new_qty > product["quantity"]:
            self.set_status(f"Only {product['quantity']} in stock.", bad=True)
            return
        self.cart[pid] = new_qty
        self.draw(keep=pid)

    def remove(self):
        row = selected(self.tree)
        if row:
            self.cart.pop(int(row[0]), None)
            self.draw()

    def clear(self):
        self.cart.clear()
        self.draw()

    def draw(self, keep=None):
        rows, total = [], 0.0
        for pid, qty in self.cart.items():
            p = database.get_product(pid)
            rows.append((pid, p["barcode"], p["name"], qty, f"{p['price']:.2f}", f"{p['price'] * qty:.2f}"))
            total += p["price"] * qty
        fill_tree(self.tree, rows)
        if keep is not None:
            for item in self.tree.get_children():
                if int(self.tree.item(item, "values")[0]) == keep:
                    self.tree.selection_set(item)
        self.total.config(text=f"Total: Rs {total:,.2f}")

    def checkout(self):
        try:
            sale_id = database.checkout(list(self.cart.items()), self.user["username"])
        except ValueError as exc:
            show_error(str(exc))
            return
        text = database.receipt_text(sale_id)
        self.cart.clear()
        self.draw()
        self.on_change()
        self.show_receipt(text)

    def show_receipt(self, text):
        win = tk.Toplevel(self)
        win.title("Receipt")
        box = tk.Text(win, font=("Consolas", 10), width=48, height=16)
        box.insert("1.0", text)
        box.config(state="disabled")
        box.pack(padx=10, pady=10)

        def save():
            path = filedialog.asksaveasfilename(parent=win, defaultextension=".txt",
                                                filetypes=[("Text file", "*.txt")])
            if path:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
                show_info(f"Saved to {path}")
        ttk.Button(win, text="Save receipt", command=save).pack(pady=(0, 10))

    def refresh(self):
        self.product["values"] = product_options()
        # drop cart lines whose product disappeared or ran out
        for pid in list(self.cart):
            p = database.get_product(pid)
            if p is None or p["quantity"] < self.cart[pid]:
                self.cart.pop(pid)
        self.draw()
