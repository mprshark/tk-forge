"""Check the inventory logic without any screens:   python test_database.py"""

import os
import database as db

db.DB_PATH = db.DB_PATH.replace("inventory.db", "test_inventory.db")
if os.path.exists(db.DB_PATH):
    os.remove(db.DB_PATH)
db.init_db()

db.add_product({"barcode": "8901", "name": "Notebook", "category": "Stationery", "price": "50",
                "cost": "30", "quantity": "10", "reorder_level": "3"})
db.add_product({"barcode": "", "name": "Pen", "category": "Stationery", "price": "10",
                "cost": "6", "quantity": "2", "reorder_level": "5"})
pen = db.search_products("Pen")[0]
print("Auto barcode for Pen:", pen["barcode"])
assert [p["name"] for p in db.low_stock()] == ["Pen"]

notebook = db.get_by_barcode("8901")            # what a barcode scanner would do
sale = db.checkout([(notebook["id"], 3)])
assert db.get_product(notebook["id"])["quantity"] == 7
print(db.receipt_text(sale))

try:
    db.checkout([(notebook["id"], 99)])
except ValueError as e:
    print("Overselling blocked ->", e)
assert db.get_product(notebook["id"])["quantity"] == 7      # nothing changed

db.adjust_stock(pen["id"], 20, "Supplier delivery")
assert db.get_product(pen["id"])["quantity"] == 22
print("Summary:", db.sales_summary("All time"))

os.remove(db.DB_PATH)
print("All good.")
