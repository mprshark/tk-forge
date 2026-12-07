"""widgets.py - small reusable Tkinter helpers (styling, tables, forms).

Pure Tkinter / ttk. No third-party packages.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

PRIMARY = "#2b5797"
PRIMARY_DARK = "#1e3f73"
BG = "#f4f6fa"
GOOD = "#2e8b57"
BAD = "#c0392b"
WARN = "#e08e0b"


def today():
    return date.today().isoformat()


def apply_style(root, primary=PRIMARY):
    """Give the whole app one consistent look."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    root.configure(bg=BG)
    style.configure("TFrame", background=BG)
    style.configure("TLabelframe", background=BG)
    style.configure("TLabelframe.Label", background=BG, foreground=primary,
                    font=("Segoe UI", 10, "bold"))
    style.configure("TLabel", background=BG, font=("Segoe UI", 10))
    style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"), foreground=primary)
    style.configure("Sub.TLabel", foreground="#555555")
    style.configure("CardValue.TLabel", font=("Segoe UI", 20, "bold"), background="white")
    style.configure("CardTitle.TLabel", foreground="#666666", background="white")
    style.configure("Card.TFrame", background="white", relief="solid", borderwidth=1)
    style.configure("Treeview", rowheight=26, font=("Segoe UI", 10))
    style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
    style.configure("TButton", padding=6, font=("Segoe UI", 10))
    style.configure("Accent.TButton", background=primary, foreground="white",
                    font=("Segoe UI", 10, "bold"))
    style.map("Accent.TButton", background=[("active", PRIMARY_DARK)])
    style.configure("Danger.TButton", background=BAD, foreground="white")
    style.map("Danger.TButton", background=[("active", "#962d22")])
    style.configure("TNotebook", background=BG)
    style.configure("TNotebook.Tab", padding=(16, 8), font=("Segoe UI", 10, "bold"))


def make_tree(parent, columns, height=12):
    """columns: list of (key, heading, width). Returns (frame, tree)."""
    frame = ttk.Frame(parent)
    tree = ttk.Treeview(frame, columns=[c[0] for c in columns], show="headings",
                        height=height, selectmode="browse")
    for key, heading, width in columns:
        tree.heading(key, text=heading)
        tree.column(key, width=width, anchor="w")
    bar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=bar.set)
    tree.pack(side="left", fill="both", expand=True)
    bar.pack(side="right", fill="y")
    return frame, tree


def fill_tree(tree, rows, tag_func=None):
    """Replace all rows. rows = list of tuples. tag_func(row) -> tag name or ''."""
    tree.delete(*tree.get_children())
    for row in rows:
        tree.insert("", "end", values=row, tags=(tag_func(row),) if tag_func else ())


def selected(tree):
    """Values of the selected row, or None."""
    sel = tree.selection()
    return tree.item(sel[0], "values") if sel else None


def show_error(message, title="Error"):
    messagebox.showerror(title, message)


def show_info(message, title="Done"):
    messagebox.showinfo(title, message)


def confirm(message, title="Please confirm"):
    return messagebox.askyesno(title, message)


class Form(ttk.Frame):
    """A grid of labelled inputs.

    fields: list of dicts:
        {"key": "name", "label": "Name", "kind": "entry"|"combo"|"text",
         "values": [...], "default": "..."}
    """

    def __init__(self, parent, fields, columns=2, entry_width=24):
        super().__init__(parent)
        self.fields = fields
        self.widgets = {}
        self.vars = {}
        for i, f in enumerate(fields):
            r, c = divmod(i, columns)
            ttk.Label(self, text=f["label"]).grid(row=r, column=c * 2, sticky="w",
                                                  padx=(0, 6), pady=4)
            kind = f.get("kind", "entry")
            if kind == "combo":
                var = tk.StringVar()
                w = ttk.Combobox(self, textvariable=var, values=f.get("values", []),
                                 width=entry_width - 2,
                                 state=f.get("state", "readonly"))
            elif kind == "text":
                var = None
                w = tk.Text(self, width=entry_width, height=3, font=("Segoe UI", 10),
                            wrap="word", relief="solid", borderwidth=1)
            else:
                var = tk.StringVar()
                w = ttk.Entry(self, textvariable=var, width=entry_width,
                              show=f.get("show", ""))
            w.grid(row=r, column=c * 2 + 1, sticky="we", padx=(0, 16), pady=4)
            self.widgets[f["key"]] = w
            self.vars[f["key"]] = var
        self.clear()

    def get(self):
        data = {}
        for f in self.fields:
            k = f["key"]
            if f.get("kind") == "text":
                data[k] = self.widgets[k].get("1.0", "end").strip()
            else:
                data[k] = self.vars[k].get().strip()
        return data

    def set(self, data):
        for f in self.fields:
            k = f["key"]
            if k not in data:  # only touch the fields we were given
                continue
            value = "" if data[k] is None else str(data[k])
            if f.get("kind") == "text":
                self.widgets[k].delete("1.0", "end")
                self.widgets[k].insert("1.0", value)
            else:
                self.vars[k].set(value)

    def clear(self):
        self.set({f["key"]: f.get("default", "") for f in self.fields})

    def set_values(self, key, values):
        """Change the options of a combobox."""
        self.widgets[key]["values"] = values


def searchable_combo(combo, all_values_func):
    """Make a Combobox filter its drop-down list as the user types.
    all_values_func() must return the full list of strings."""
    def on_key(event):
        if event.keysym in ("Up", "Down", "Return", "Tab", "Escape"):
            return
        typed = combo.get().lower()
        values = all_values_func()
        combo["values"] = [v for v in values if typed in v.lower()] if typed else values
    combo.bind("<KeyRelease>", on_key)


def combo_id(text):
    """'12 - Some name' -> 12 (the id the user picked), or None."""
    head = text.split(" - ", 1)[0].strip()
    return int(head) if head.isdigit() else None


class CrudTab(ttk.Frame):
    """A ready-made Add / Update / Delete / Search screen.

    fields     : Form field dicts (see Form)
    columns    : make_tree columns; the first must be ("id", ...). A column whose
                 key matches a form field key is copied into the form on click.
    load_rows  : function(search_text) -> list of tuples, one per column
    add        : function(data_dict)            -> raises ValueError on bad input
    update     : function(id, data_dict)
    delete     : function(id)
    on_change  : called after every successful change (to refresh other tabs)
    extra_buttons : [(label, function(id))] for screen-specific actions
    """

    def __init__(self, parent, title, fields, columns, load_rows, add, update, delete,
                 on_change=None, form_columns=2, extra_buttons=(), row_tag=None,
                 tag_colors=None, noun="record"):
        super().__init__(parent, padding=12)
        self.load_rows, self._add, self._update, self._delete = load_rows, add, update, delete
        self.on_change = on_change
        self.row_tag = row_tag
        self.noun = noun
        self.selected_id = None

        box = ttk.LabelFrame(self, text=title, padding=10)
        box.pack(fill="x")
        self.form = Form(box, fields, columns=form_columns)
        self.form.pack(fill="x")
        buttons = ttk.Frame(box)
        buttons.pack(fill="x", pady=(8, 0))
        ttk.Button(buttons, text="Add new", style="Accent.TButton",
                   command=self.do_add).pack(side="left", padx=(0, 6))
        ttk.Button(buttons, text="Update selected", command=self.do_update).pack(side="left", padx=6)
        ttk.Button(buttons, text="Delete selected", style="Danger.TButton",
                   command=self.do_delete).pack(side="left", padx=6)
        ttk.Button(buttons, text="Clear form", command=self.clear).pack(side="left", padx=6)
        for label, func in extra_buttons:
            ttk.Button(buttons, text=label,
                       command=lambda f=func: self.run_extra(f)).pack(side="left", padx=6)

        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(12, 4))
        ttk.Label(bar, text="Search").pack(side="left")
        self.search = ttk.Entry(bar, width=32)
        self.search.pack(side="left", padx=6)
        self.search.bind("<KeyRelease>", lambda e: self.refresh())
        self.count = ttk.Label(bar, style="Sub.TLabel")
        self.count.pack(side="right")

        frame, self.tree = make_tree(self, columns)
        frame.pack(fill="both", expand=True)
        for tag, color in (tag_colors or {}).items():
            self.tree.tag_configure(tag, foreground=color)
        self.column_keys = [c[0] for c in columns]
        self.form_keys = {f["key"] for f in fields}
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def on_select(self, _event=None):
        row = selected(self.tree)
        if not row:
            return
        self.selected_id = int(row[0])
        self.form.set({k: v for k, v in zip(self.column_keys, row) if k in self.form_keys})

    def clear(self):
        self.selected_id = None
        self.form.clear()
        self.tree.selection_remove(self.tree.selection())

    def _need_selection(self):
        if self.selected_id is None:
            show_error(f"Click a {self.noun} in the table first.")
            return False
        return True

    def _finish(self):
        self.clear()
        self.refresh()
        if self.on_change:
            self.on_change()

    def do_add(self):
        try:
            self._add(self.form.get())
        except ValueError as exc:
            show_error(str(exc))
            return
        self._finish()

    def do_update(self):
        if not self._need_selection():
            return
        try:
            self._update(self.selected_id, self.form.get())
        except ValueError as exc:
            show_error(str(exc))
            return
        self._finish()

    def do_delete(self):
        if not self._need_selection():
            return
        if not confirm(f"Delete this {self.noun}? This cannot be undone."):
            return
        try:
            self._delete(self.selected_id)
        except ValueError as exc:
            show_error(str(exc))
            return
        self._finish()

    def run_extra(self, func):
        if not self._need_selection():
            return
        try:
            func(self.selected_id)
        except ValueError as exc:
            show_error(str(exc))
            return
        self._finish()

    def refresh(self):
        rows = self.load_rows(self.search.get())
        fill_tree(self.tree, rows, tag_func=self.row_tag)
        self.count.config(text=f"{len(rows)} {self.noun}(s)")
