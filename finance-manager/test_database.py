"""Run this to check database.py works BEFORE building any screens:
    python test_database.py
It uses a throw-away database file, so your real finance.db is untouched."""

import os
import database

database.DB_PATH = database.DB_PATH.replace("finance.db", "test_finance.db")
if os.path.exists(database.DB_PATH):
    os.remove(database.DB_PATH)

database.init_db()
database.add_transaction("Income", "Salary", 20000, "2026-12-01", "December pay")
database.add_transaction("Expense", "Food", 450.5, "2026-12-03", "Groceries")
database.add_transaction("Expense", "Transport", 300, "2026-12-04")
database.set_budget("Food", 3000)

print("Summary :", database.monthly_summary("2026-12"))
print("By cat  :", database.expense_by_category("2026-12"))
print("Budgets :", database.budget_status("2026-12"))
print("Search  :", [dict(r) for r in database.get_transactions(search="Groc")])

try:
    database.add_transaction("Expense", "Food", -5, "2026-12-05")
except ValueError as e:
    print("Bad amount rejected ->", e)

os.remove(database.DB_PATH)
print("All good.")
