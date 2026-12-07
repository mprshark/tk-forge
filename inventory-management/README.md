# Inventory Management System

Track products and stock levels, sell through a barcode-driven point of sale and view sales reports.

**Student:** Aaditya Singh  |  **ID:** GF202573250
**Built with:** Python 3 and **Tkinter only** (plus the standard-library `sqlite3`, `hashlib`, `csv`, `datetime`). No third-party packages.

## Features

- **Product management** - add, edit, delete, search; auto-generated barcode when none is given
- **Stock tracking** - stock in / out with a reason, a full movement log and low-stock alerts
- **Barcode scanning** - USB barcode scanners act like a keyboard that types the code and presses Enter, so scanning works in the Stock and Sales screens; you can also type codes by hand (no scanner hardware needed)
- **Point of sale** - cart, quantity controls, stock checks, receipt; checkout is one database transaction
- **Sales reports** - revenue, estimated profit, items sold, best sellers, sales list, CSV export
- **Admin login** - salted PBKDF2 password hashing from the standard library

## How to run

1. Install Python 3.9 or newer from python.org (Tkinter is included on Windows and macOS; on Ubuntu/Debian run `sudo apt install python3-tk`).
2. Download or clone this repository:
   ```
   git clone https://github.com/<your-github-username>/inventory-management.git
   cd inventory-management
   ```
3. Start the app:
   ```
   python main.py
   ```
   The SQLite database file is created automatically on the first run.

**Login:** Username `admin`, password `admin123` (change it after the first run).

Want demo data for a quick look? Run `python sample_data.py` once before `python main.py`.

## Project structure

```
inventory-management/
|-- main.py            # window, login and tabs
|-- database.py        # ALL SQLite code, stock rules, checkout
|-- auth.py            # login screen + password hashing
|-- widgets.py         # shared styling, tables, forms
|-- ui/                # one file per screen
|-- test_database.py   # checks the logic without a GUI
|-- sample_data.py     # optional demo data
`-- screenshots/
```

The screens never write SQL. They call functions in `database.py`, so rules such as validation live in one place and can be tested without opening a window:

```
python test_database.py
```

## Screenshots

**Dashboard**

![Dashboard](screenshots/01-inv_dash.png)

**Products**

![Products](screenshots/02-inv_products.png)

**Stock**

![Stock](screenshots/03-inv_stock.png)

**Sales (POS)**

![Sales (POS)](screenshots/04-inv_pos.png)

**Reports**

![Reports](screenshots/05-inv_reports.png)

## Author

Aaditya Singh (GF202573250)
