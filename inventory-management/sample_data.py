"""Add demo products and a few sales.   python sample_data.py"""

import database as db

db.init_db()
items = [("8901001", "A4 Notebook", "Stationery", 50, 32, 40, 10), ("8901002", "Blue Pen (Pack of 10)", "Stationery", 80, 52, 25, 8),
         ("8901003", "Stapler", "Office", 120, 75, 6, 5), ("8901004", "Water Bottle 1L", "Home", 150, 95, 18, 6),
         ("8901005", "USB Cable", "Electronics", 199, 120, 4, 5), ("8901006", "Desk Lamp", "Electronics", 599, 410, 9, 3),
         ("8901007", "Marker Set", "Stationery", 140, 85, 2, 4), ("8901008", "Backpack", "Bags", 899, 600, 7, 3)]
for barcode, name, cat, price, cost, qty, lvl in items:
    db.add_product({"barcode": barcode, "name": name, "category": cat, "price": str(price),
                    "cost": str(cost), "quantity": str(qty), "reorder_level": str(lvl)})
for cart in ([(1, 3), (2, 2)], [(4, 1), (6, 1)], [(1, 2), (8, 1), (2, 1)], [(5, 1)]):
    db.checkout(cart)
print("Demo data added.")
