"""database.py - all SQLite code for the Personal Finance Management System.

Uses only the Python standard library (sqlite3, datetime, os).
The UI never writes SQL directly; it only calls the functions in this file.
"""

import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "finance.db")

INCOME_CATEGORIES = ["Salary", "Pocket Money", "Freelance", "Gift", "Other Income"]
EXPENSE_CATEGORIES = ["Food", "Transport", "Rent", "Shopping", "Bills",
                      "Education", "Health", "Entertainment", "Other"]


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us read columns by name
    return conn


def init_db():
    """Create tables if they don't exist yet. Safe to call on every start."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                type     TEXT NOT NULL CHECK (type IN ('Income', 'Expense')),
                category TEXT NOT NULL,
                amount   REAL NOT NULL CHECK (amount > 0),
                date     TEXT NOT NULL,          -- stored as YYYY-MM-DD
                note     TEXT DEFAULT ''
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                category      TEXT PRIMARY KEY,
                monthly_limit REAL NOT NULL CHECK (monthly_limit > 0)
            )
        """)


# ---------- validation helpers ----------

def _validate(t_type, category, amount, date):
    if t_type not in ("Income", "Expense"):
        raise ValueError("Type must be Income or Expense.")
    if not category.strip():
        raise ValueError("Category is required.")
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        raise ValueError("Amount must be a number.")
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except (TypeError, ValueError):
        raise ValueError("Date must be in YYYY-MM-DD format.")
    return amount


# ---------- transactions (CRUD) ----------

def add_transaction(t_type, category, amount, date, note=""):
    amount = _validate(t_type, category, amount, date)
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO transactions (type, category, amount, date, note) "
            "VALUES (?, ?, ?, ?, ?)",
            (t_type, category.strip(), amount, date, note.strip()))
        return cur.lastrowid


def update_transaction(t_id, t_type, category, amount, date, note=""):
    amount = _validate(t_type, category, amount, date)
    with get_connection() as conn:
        conn.execute(
            "UPDATE transactions SET type=?, category=?, amount=?, date=?, note=? "
            "WHERE id=?",
            (t_type, category.strip(), amount, date, note.strip(), t_id))


def delete_transaction(t_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM transactions WHERE id=?", (t_id,))


def get_transactions(month=None, t_type=None, search=""):
    """Return a list of rows, newest first.
    month: 'YYYY-MM' or None for all time.  t_type: 'Income'/'Expense'/None.
    search: text matched against category and note."""
    query = "SELECT * FROM transactions WHERE 1=1"
    params = []
    if month:
        query += " AND substr(date, 1, 7) = ?"
        params.append(month)
    if t_type:
        query += " AND type = ?"
        params.append(t_type)
    if search.strip():
        query += " AND (category LIKE ? OR note LIKE ?)"
        like = f"%{search.strip()}%"
        params += [like, like]
    query += " ORDER BY date DESC, id DESC"
    with get_connection() as conn:
        return conn.execute(query, params).fetchall()


# ---------- budgets ----------

def set_budget(category, monthly_limit):
    try:
        monthly_limit = float(monthly_limit)
    except (TypeError, ValueError):
        raise ValueError("Budget must be a number.")
    if monthly_limit <= 0:
        raise ValueError("Budget must be greater than zero.")
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO budgets (category, monthly_limit) VALUES (?, ?) "
            "ON CONFLICT(category) DO UPDATE SET monthly_limit = excluded.monthly_limit",
            (category, monthly_limit))


def delete_budget(category):
    with get_connection() as conn:
        conn.execute("DELETE FROM budgets WHERE category=?", (category,))


def get_budgets():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM budgets ORDER BY category").fetchall()


# ---------- reports (these feed the charts and the monthly report) ----------

def monthly_summary(month):
    """Totals for one month ('YYYY-MM'): income, expense, balance."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT type, COALESCE(SUM(amount), 0) AS total FROM transactions "
            "WHERE substr(date, 1, 7) = ? GROUP BY type", (month,)).fetchall()
    totals = {"Income": 0.0, "Expense": 0.0}
    for r in rows:
        totals[r["type"]] = r["total"]
    return {"income": totals["Income"], "expense": totals["Expense"],
            "balance": totals["Income"] - totals["Expense"]}


def expense_by_category(month):
    """[(category, total), ...] for the pie/bar chart, biggest first."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT category, SUM(amount) AS total FROM transactions "
            "WHERE type='Expense' AND substr(date, 1, 7) = ? "
            "GROUP BY category ORDER BY total DESC", (month,)).fetchall()
    return [(r["category"], r["total"]) for r in rows]


def monthly_trend(months):
    """For a list of 'YYYY-MM' strings, return [(month, income, expense), ...]
    in the same order. Used for the income-vs-expense bar chart."""
    return [(m, *(lambda s: (s["income"], s["expense"]))(monthly_summary(m)))
            for m in months]


def budget_status(month):
    """[(category, limit, spent, percent_used), ...] for every budget set."""
    spent = dict(expense_by_category(month))
    result = []
    for b in get_budgets():
        used = spent.get(b["category"], 0.0)
        result.append((b["category"], b["monthly_limit"], used,
                       used / b["monthly_limit"] * 100))
    return result


# ---------- small helpers for the UI ----------

def recent_months(count=12):
    """['2026-12', '2026-11', ...] newest first, ending with the current month."""
    today = datetime.now()
    year, month = today.year, today.month
    months = []
    for _ in range(count):
        months.append(f"{year:04d}-{month:02d}")
        month -= 1
        if month == 0:
            month, year = 12, year - 1
    return months
