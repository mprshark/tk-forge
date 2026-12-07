"""charts.py - pie and bar charts drawn by hand on a Tkinter Canvas.

No matplotlib needed: a Canvas can draw arcs, rectangles and text, which is
all a simple chart is.
"""

from datetime import datetime

PALETTE = ["#2b5797", "#e08e0b", "#2e8b57", "#c0392b", "#8e44ad",
           "#16a0a8", "#d35400", "#7f8c8d", "#e84393"]
INCOME_COLOR = "#2e8b57"
EXPENSE_COLOR = "#c0392b"


def _size(canvas):
    w, h = canvas.winfo_width(), canvas.winfo_height()
    if w < 20 or h < 20:  # not drawn on screen yet
        w, h = int(canvas["width"]), int(canvas["height"])
    return w, h


def _money(value):
    return f"₹{value:,.0f}"


def draw_pie(canvas, data, title):
    """data: [(label, value), ...]"""
    canvas.delete("all")
    w, h = _size(canvas)
    canvas.create_text(12, 12, text=title, anchor="nw", font=("Segoe UI", 11, "bold"),
                       fill="#333333")
    total = sum(v for _, v in data)
    if total <= 0:
        canvas.create_text(w / 2, h / 2, text="No expenses recorded this month",
                           fill="#888888", font=("Segoe UI", 11))
        return
    size = min(h - 60, w * 0.4)
    x0, y0 = 20, 44
    box = (x0, y0, x0 + size, y0 + size)
    start = 90
    for i, (label, value) in enumerate(data):
        color = PALETTE[i % len(PALETTE)]
        extent = -value / total * 360
        if len(data) == 1:
            canvas.create_oval(*box, fill=color, outline="white", width=2)
        else:
            canvas.create_arc(*box, start=start, extent=extent, fill=color,
                              outline="white", width=2)
        start += extent
    lx, ly = x0 + size + 24, 52
    for i, (label, value) in enumerate(data[:9]):
        color = PALETTE[i % len(PALETTE)]
        canvas.create_rectangle(lx, ly, lx + 12, ly + 12, fill=color, outline=color)
        canvas.create_text(lx + 20, ly - 2, anchor="nw", font=("Segoe UI", 10),
                           text=f"{label}  {_money(value)} ({value / total * 100:.0f}%)")
        ly += 24


def draw_bars(canvas, data, title):
    """data: [(month 'YYYY-MM', income, expense), ...] oldest first."""
    canvas.delete("all")
    w, h = _size(canvas)
    canvas.create_text(12, 12, text=title, anchor="nw", font=("Segoe UI", 11, "bold"),
                       fill="#333333")
    top = max([max(i, e) for _, i, e in data] + [0])
    if top <= 0:
        canvas.create_text(w / 2, h / 2, text="No transactions yet",
                           fill="#888888", font=("Segoe UI", 11))
        return
    left, right, bottom, up = 60, 16, h - 34, 50
    plot_h = bottom - up
    # grid lines + y labels
    for step in range(5):
        value = top * step / 4
        y = bottom - plot_h * step / 4
        canvas.create_line(left, y, w - right, y, fill="#e3e6ec")
        canvas.create_text(left - 6, y, text=_money(value), anchor="e",
                           font=("Segoe UI", 8), fill="#666666")
    slot = (w - left - right) / len(data)
    bar_w = slot * 0.3
    for idx, (month, income, expense) in enumerate(data):
        cx = left + slot * idx + slot / 2
        for offset, value, color in ((-bar_w, income, INCOME_COLOR), (0, expense, EXPENSE_COLOR)):
            y = bottom - plot_h * value / top
            canvas.create_rectangle(cx + offset, y, cx + offset + bar_w, bottom,
                                    fill=color, outline=color)
        label = datetime.strptime(month, "%Y-%m").strftime("%b %y")
        canvas.create_text(cx, bottom + 14, text=label, font=("Segoe UI", 9), fill="#333333")
    # legend
    canvas.create_rectangle(w - 170, 14, w - 158, 26, fill=INCOME_COLOR, outline=INCOME_COLOR)
    canvas.create_text(w - 154, 12, text="Income", anchor="nw", font=("Segoe UI", 9))
    canvas.create_rectangle(w - 100, 14, w - 88, 26, fill=EXPENSE_COLOR, outline=EXPENSE_COLOR)
    canvas.create_text(w - 84, 12, text="Expense", anchor="nw", font=("Segoe UI", 9))
