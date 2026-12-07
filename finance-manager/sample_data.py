"""Fill the database with 6 months of demo data (handy for screenshots/viva).
    python sample_data.py
"""

import random
import database

random.seed(7)
database.init_db()
for month in database.recent_months(6):
    database.add_transaction("Income", "Pocket Money", 12000, f"{month}-01", "Monthly allowance")
    if random.random() > 0.4:
        database.add_transaction("Income", "Freelance", random.choice([3000, 4500, 6000]),
                                 f"{month}-15", "Side project")
    for cat, low, high in [("Food", 2200, 3600), ("Transport", 500, 1200), ("Rent", 5000, 5000),
                           ("Shopping", 600, 2500), ("Bills", 700, 1100),
                           ("Entertainment", 300, 1400), ("Education", 400, 1500)]:
        database.add_transaction("Expense", cat, random.randint(low, high),
                                 f"{month}-{random.randint(2, 27):02d}")
for cat, limit in [("Food", 3500), ("Shopping", 1500), ("Entertainment", 1000)]:
    database.set_budget(cat, limit)
print("Demo data added.")
