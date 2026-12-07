"""database.py - all SQLite code for the Inventory Management System."""

import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inventory.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def init_db():
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT, barcode TEXT UNIQUE,
                name TEXT NOT NULL, category TEXT DEFAULT '',
                price REAL NOT NULL CHECK (price >= 0), cost REAL NOT NULL DEFAULT 0,
                quantity INTEGER NOT NULL DEFAULT 0 CHECK (quantity >= 0),
                reorder_level INTEGER NOT NULL DEFAULT 5);
            CREATE TABLE IF NOT EXISTS stock_movements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL REFERENCES products(id),
                change INTEGER NOT NULL, reason TEXT NOT NULL, moved_on TEXT NOT NULL, username TEXT);
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT, sold_on TEXT NOT NULL,
                total REAL NOT NULL, username TEXT);
            CREATE TABLE IF NOT EXISTS sale_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_id INTEGER NOT NULL REFERENCES sales(id),
                product_id INTEGER NOT NULL REFERENCES products(id),
                name TEXT NOT NULL, qty INTEGER NOT NULL, price REAL NOT NULL, cost REAL NOT NULL);
        """)


def _num(value, label, integer=False, minimum=0):
    try:
        number = int(value) if integer else float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{label} must be a {'whole number' if integer else 'number'}.")
    if number < minimum:
        raise ValueError(f"{label} cannot be less than {minimum}.")
    return number


# ---------- products ----------

def _check_product(d):
    if not d["name"].strip():
        raise ValueError("Product name is required.")
    return (_num(d["price"], "Selling price"), _num(d.get("cost") or 0, "Cost price"),
            _num(d.get("reorder_level") or 5, "Reorder level", integer=True))


def add_product(d, username="admin"):
    price, cost, reorder = _check_product(d)
    opening = _num(d.get("quantity") or 0, "Opening stock", integer=True)
    barcode = d.get("barcode", "").strip()
    with get_connection() as conn:
        if barcode and conn.execute("SELECT 1 FROM products WHERE barcode=?", (barcode,)).fetchone():
            raise ValueError("A product with this barcode already exists.")
        cur = conn.execute(
            "INSERT INTO products (barcode, name, category, price, cost, quantity, reorder_level) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (barcode or None, d["name"].strip(), d.get("category", "").strip(), price, cost, opening, reorder))
        pid = cur.lastrowid
        if not barcode:  # no scanner code yet: make an internal one
            conn.execute("UPDATE products SET barcode=? WHERE id=?", (f"P{pid:05d}", pid))
        if opening:
            conn.execute("INSERT INTO stock_movements (product_id, change, reason, moved_on, username) "
                         "VALUES (?, ?, 'Opening stock', ?, ?)", (pid, opening, now(), username))


def update_product(pid, d):
    """Updates details only. Stock levels change through adjust_stock() so there is always a log."""
    price, cost, reorder = _check_product(d)
    barcode = d.get("barcode", "").strip()
    with get_connection() as conn:
        clash = conn.execute("SELECT 1 FROM products WHERE barcode=? AND id<>?", (barcode, pid)).fetchone()
        if barcode and clash:
            raise ValueError("Another product already uses this barcode.")
        conn.execute("UPDATE products SET barcode=?, name=?, category=?, price=?, cost=?, reorder_level=? "
                     "WHERE id=?", (barcode or None, d["name"].strip(), d.get("category", "").strip(),
                                    price, cost, reorder, pid))


def delete_product(pid):
    with get_connection() as conn:
        if conn.execute("SELECT 1 FROM sale_items WHERE product_id=?", (pid,)).fetchone():
            raise ValueError("This product appears in past sales, so it cannot be deleted.\n"
                             "Set its stock to zero instead.")
        conn.execute("DELETE FROM stock_movements WHERE product_id=?", (pid,))
        conn.execute("DELETE FROM products WHERE id=?", (pid,))


def search_products(text=""):
    like = f"%{text.strip()}%"
    with get_connection() as conn:
        return conn.execute("SELECT * FROM products WHERE name LIKE ? OR barcode LIKE ? OR category LIKE ? "
                            "ORDER BY name", (like, like, like)).fetchall()


def get_by_barcode(code):
    with get_connection() as conn:
        return conn.execute("SELECT * FROM products WHERE barcode=?", (code.strip(),)).fetchone()


def get_product(pid):
    with get_connection() as conn:
        return conn.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()


def low_stock():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM products WHERE quantity <= reorder_level "
                            "ORDER BY quantity, name").fetchall()


# ---------- stock tracking ----------

def adjust_stock(product_id, change, reason, username="admin"):
    change = _num(change, "Quantity", integer=True, minimum=-10**9)
    if change == 0:
        raise ValueError("Quantity cannot be zero.")
    if not reason.strip():
        raise ValueError("Please give a reason for the change.")
    with get_connection() as conn:
        row = conn.execute("SELECT quantity FROM products WHERE id=?", (product_id,)).fetchone()
        if row is None:
            raise ValueError("Choose a product.")
        if row["quantity"] + change < 0:
            raise ValueError(f"Only {row['quantity']} in stock - cannot remove {-change}.")
        conn.execute("UPDATE products SET quantity = quantity + ? WHERE id=?", (change, product_id))
        conn.execute("INSERT INTO stock_movements (product_id, change, reason, moved_on, username) "
                     "VALUES (?, ?, ?, ?, ?)", (product_id, change, reason.strip(), now(), username))


def list_movements(product_id=None, limit=300):
    sql = ("SELECT m.*, p.name AS product FROM stock_movements m "
           "JOIN products p ON p.id = m.product_id ")
    params = []
    if product_id:
        sql += "WHERE m.product_id = ? "
        params.append(product_id)
    sql += "ORDER BY m.id DESC LIMIT ?"
    params.append(limit)
    with get_connection() as conn:
        return conn.execute(sql, params).fetchall()


# ---------- selling ----------

def checkout(cart, username="admin"):
    """cart: [(product_id, qty), ...]. Everything happens in ONE transaction:
    either the whole sale is saved and stock reduced, or nothing changes."""
    if not cart:
        raise ValueError("The cart is empty.")
    conn = get_connection()
    try:
        total, lines = 0.0, []
        for pid, qty in cart:
            p = conn.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
            if p is None:
                raise ValueError("A product in the cart no longer exists.")
            if qty < 1:
                raise ValueError("Quantities must be at least 1.")
            if p["quantity"] < qty:
                raise ValueError(f"Not enough stock for {p['name']} (only {p['quantity']} left).")
            lines.append((p, qty))
            total += p["price"] * qty
        cur = conn.execute("INSERT INTO sales (sold_on, total, username) VALUES (?, ?, ?)",
                           (now(), total, username))
        sale_id = cur.lastrowid
        for p, qty in lines:
            conn.execute("INSERT INTO sale_items (sale_id, product_id, name, qty, price, cost) "
                         "VALUES (?, ?, ?, ?, ?, ?)", (sale_id, p["id"], p["name"], qty, p["price"], p["cost"]))
            conn.execute("UPDATE products SET quantity = quantity - ? WHERE id=?", (qty, p["id"]))
            conn.execute("INSERT INTO stock_movements (product_id, change, reason, moved_on, username) "
                         "VALUES (?, ?, ?, ?, ?)", (p["id"], -qty, f"Sale #{sale_id}", now(), username))
        conn.commit()
        return sale_id
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def receipt_text(sale_id):
    with get_connection() as conn:
        sale = conn.execute("SELECT * FROM sales WHERE id=?", (sale_id,)).fetchone()
        items = conn.execute("SELECT * FROM sale_items WHERE sale_id=?", (sale_id,)).fetchall()
    if sale is None:
        raise ValueError("Sale not found.")
    lines = ["INVENTORY STORE - RECEIPT", "=" * 44, f"Receipt #{sale['id']}   {sale['sold_on']}",
             f"Cashier: {sale['username']}", "-" * 44, f"{'Item':<22}{'Qty':>4}{'Price':>8}{'Total':>10}", "-" * 44]
    for i in items:
        lines.append(f"{i['name'][:21]:<22}{i['qty']:>4}{i['price']:>8.2f}{i['qty'] * i['price']:>10.2f}")
    lines += ["-" * 44, f"{'TOTAL':<34}{sale['total']:>10.2f}", "Thank you!"]
    return "\n".join(lines)


# ---------- reports ----------

def _period_filter(period, column="s.sold_on"):
    today = datetime.now().strftime("%Y-%m-%d")
    if period == "Today":
        return f"AND substr({column}, 1, 10) = '{today}'"
    if period == "This month":
        return f"AND substr({column}, 1, 7) = '{today[:7]}'"
    return ""


def sales_summary(period="Today"):
    cond = _period_filter(period)
    with get_connection() as conn:
        row = conn.execute(
            "SELECT COUNT(DISTINCT s.id) AS sales, COALESCE(SUM(i.qty), 0) AS items, "
            "COALESCE(SUM(i.qty * i.price), 0) AS revenue, "
            "COALESCE(SUM(i.qty * (i.price - i.cost)), 0) AS profit "
            f"FROM sales s LEFT JOIN sale_items i ON i.sale_id = s.id WHERE 1=1 {cond}").fetchone()
    return dict(row)


def top_products(period="Today", limit=10):
    cond = _period_filter(period)
    with get_connection() as conn:
        return conn.execute(
            "SELECT i.name, SUM(i.qty) AS qty, SUM(i.qty * i.price) AS revenue FROM sale_items i "
            f"JOIN sales s ON s.id = i.sale_id WHERE 1=1 {cond} GROUP BY i.product_id "
            "ORDER BY qty DESC LIMIT ?", (limit,)).fetchall()


def list_sales(period="Today"):
    cond = _period_filter(period)
    with get_connection() as conn:
        return conn.execute(
            "SELECT s.*, COALESCE(SUM(i.qty), 0) AS items FROM sales s "
            f"LEFT JOIN sale_items i ON i.sale_id = s.id WHERE 1=1 {cond} "
            "GROUP BY s.id ORDER BY s.id DESC").fetchall()


def inventory_stats():
    with get_connection() as conn:
        one = lambda sql: conn.execute(sql).fetchone()[0]
        return {"products": one("SELECT COUNT(*) FROM products"),
                "units": one("SELECT COALESCE(SUM(quantity), 0) FROM products"),
                "value": one("SELECT COALESCE(SUM(quantity * cost), 0) FROM products"),
                "low": one("SELECT COUNT(*) FROM products WHERE quantity <= reorder_level")}
