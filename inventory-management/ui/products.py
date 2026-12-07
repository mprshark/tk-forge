"""Products tab, built from the reusable CrudTab."""

import database
from widgets import CrudTab, BAD


def make_products_tab(parent, user, on_change):
    def load(text):
        return [(p["id"], p["barcode"], p["name"], p["category"], f"{p['price']:.2f}", f"{p['cost']:.2f}",
                 p["quantity"], p["reorder_level"]) for p in database.search_products(text)]

    return CrudTab(
        parent, "Product details (stock levels change on the Stock tab)",
        fields=[{"key": "barcode", "label": "Barcode (blank = auto)"}, {"key": "name", "label": "Name"},
                {"key": "category", "label": "Category"},
                {"key": "price", "label": "Selling price"}, {"key": "cost", "label": "Cost price"},
                {"key": "quantity", "label": "Opening stock (new only)", "default": "0"},
                {"key": "reorder_level", "label": "Reorder level", "default": "5"}],
        columns=[("id", "ID", 40), ("barcode", "Barcode", 110), ("name", "Name", 220),
                 ("category", "Category", 110), ("price", "Price", 75), ("cost", "Cost", 75),
                 ("quantity", "In stock", 70), ("reorder_level", "Reorder at", 80)],
        load_rows=load, add=lambda d: database.add_product(d, user["username"]),
        update=database.update_product, delete=database.delete_product,
        on_change=on_change, form_columns=3, noun="product",
        row_tag=lambda r: "low" if int(r[6]) <= int(r[7]) else "", tag_colors={"low": BAD})
