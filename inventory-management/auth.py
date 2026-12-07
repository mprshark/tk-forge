"""auth.py - simple, safe-enough login using only the standard library.

Passwords are never stored in plain text: each one is salted and hashed
with PBKDF2-HMAC-SHA256 (hashlib). The first run creates a default admin
account: username  admin  /  password  admin123  - change it after first login!
"""

import hashlib
import os
import tkinter as tk
from tkinter import ttk

from widgets import PRIMARY, show_error, show_info

ITERATIONS = 100_000


def _hash(password, salt_hex):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                               bytes.fromhex(salt_hex), ITERATIONS).hex()


def ensure_users(get_connection):
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                username  TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                role      TEXT NOT NULL,
                salt      TEXT NOT NULL,
                pw_hash   TEXT NOT NULL
            )""")
        count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if count == 0:
        create_user(get_connection, "admin", "admin123", "admin", "Administrator")


def create_user(get_connection, username, password, role, full_name):
    username = username.strip().lower()
    if len(username) < 3:
        raise ValueError("Username must be at least 3 characters.")
    if len(password) < 6:
        raise ValueError("Password must be at least 6 characters.")
    if not full_name.strip():
        raise ValueError("Full name is required.")
    salt = os.urandom(16).hex()
    try:
        with get_connection() as conn:
            conn.execute("INSERT INTO users VALUES (?, ?, ?, ?, ?)",
                         (username, full_name.strip(), role, salt, _hash(password, salt)))
    except Exception as exc:
        if "UNIQUE" in str(exc).upper():
            raise ValueError("That username is already taken.")
        raise


def verify_login(get_connection, username, password):
    """Return {'username','full_name','role'} or None."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE username = ?",
                           (username.strip().lower(),)).fetchone()
    if row and _hash(password, row["salt"]) == row["pw_hash"]:
        return {"username": row["username"], "full_name": row["full_name"],
                "role": row["role"]}
    return None


class LoginFrame(ttk.Frame):
    """Login screen. Calls on_success(user_dict) when the login is correct."""

    def __init__(self, parent, get_connection, on_success, app_title,
                 allow_register=False, register_role="student"):
        super().__init__(parent)
        self.get_connection = get_connection
        self.on_success = on_success
        self.allow_register = allow_register
        self.register_role = register_role

        box = ttk.Frame(self)
        box.place(relx=0.5, rely=0.45, anchor="center")
        ttk.Label(box, text=app_title, style="Title.TLabel").grid(
            row=0, column=0, columnspan=2, pady=(0, 4))
        ttk.Label(box, text="Please sign in to continue", style="Sub.TLabel").grid(
            row=1, column=0, columnspan=2, pady=(0, 16))
        self.user = tk.StringVar()
        self.pw = tk.StringVar()
        ttk.Label(box, text="Username").grid(row=2, column=0, sticky="w", pady=4)
        user_entry = ttk.Entry(box, textvariable=self.user, width=26)
        user_entry.grid(row=2, column=1, pady=4, padx=(8, 0))
        ttk.Label(box, text="Password").grid(row=3, column=0, sticky="w", pady=4)
        pw_entry = ttk.Entry(box, textvariable=self.pw, show="*", width=26)
        pw_entry.grid(row=3, column=1, pady=4, padx=(8, 0))
        ttk.Button(box, text="Sign in", style="Accent.TButton",
                   command=self.login).grid(row=4, column=0, columnspan=2,
                                            sticky="we", pady=(14, 4))
        if allow_register:
            ttk.Button(box, text="Create a new account",
                       command=self.register).grid(row=5, column=0, columnspan=2,
                                                   sticky="we")
        user_entry.focus_set()
        pw_entry.bind("<Return>", lambda e: self.login())
        user_entry.bind("<Return>", lambda e: pw_entry.focus_set())

    def login(self):
        user = verify_login(self.get_connection, self.user.get(), self.pw.get())
        if user is None:
            show_error("Wrong username or password.", "Login failed")
            self.pw.set("")
            return
        self.on_success(user)

    def register(self):
        win = tk.Toplevel(self)
        win.title("Create account")
        win.configure(bg="#f4f6fa")
        win.resizable(False, False)
        win.grab_set()
        entries = {}
        for i, (key, label, show) in enumerate([("name", "Full name", ""),
                                                ("user", "Username", ""),
                                                ("pw", "Password (6+ chars)", "*")]):
            ttk.Label(win, text=label).grid(row=i, column=0, sticky="w", padx=12, pady=6)
            e = ttk.Entry(win, width=26, show=show)
            e.grid(row=i, column=1, padx=12, pady=6)
            entries[key] = e

        def save():
            try:
                create_user(self.get_connection, entries["user"].get(),
                            entries["pw"].get(), self.register_role,
                            entries["name"].get())
            except ValueError as exc:
                show_error(str(exc))
                return
            show_info("Account created. You can sign in now.")
            self.user.set(entries["user"].get().strip().lower())
            win.destroy()

        ttk.Button(win, text="Create account", style="Accent.TButton",
                   command=save).grid(row=3, column=0, columnspan=2, pady=12)
