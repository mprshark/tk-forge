# Personal Finance Management System

Track income and expenses, set monthly budgets and see where your money goes on charts drawn with the Tkinter Canvas.

**Student:** Vinit Gill  |  **ID:** GF202572138
**Built with:** Python 3 and **Tkinter only** (plus the standard-library `sqlite3`, `hashlib`, `csv`, `datetime`). No third-party packages.

## Features

- **Income and expenses** - add, edit, delete, filter by month/type and search
- **Budgets** - monthly limit per category with progress and over-budget warnings
- **Financial charts** - pie chart of spending by category and a 6-month income vs expense bar chart, both drawn on a Tkinter `Canvas` (no matplotlib)
- **Monthly reports** - readable report with totals, savings rate, category breakdown, budgets and every transaction
- **CSV export** - export any month to a spreadsheet file
- **Dashboard** - income, expenses and balance for the selected month

## How to run

1. Install Python 3.9 or newer from python.org (Tkinter is included on Windows and macOS; on Ubuntu/Debian run `sudo apt install python3-tk`).
2. Download or clone this repository:
   ```
   git clone https://github.com/<your-github-username>/finance-manager.git
   cd finance-manager
   ```
3. Start the app:
   ```
   python main.py
   ```
   The SQLite database file is created automatically on the first run.

**Login:** No login: it is a personal tool and opens straight to the dashboard.

Want demo data for a quick look? Run `python sample_data.py` once before `python main.py`.

## Project structure

```
finance-manager/
|-- main.py            # window, month selector and tabs
|-- database.py        # ALL SQLite code and report queries
|-- widgets.py         # shared styling, tables, forms
|-- ui/
|   |-- dashboard.py   # summary cards + charts
|   |-- charts.py      # pie and bar charts on a Canvas
|   |-- transactions.py, budgets.py, reports.py
|-- test_database.py   # checks the logic without a GUI
|-- sample_data.py     # optional 6 months of demo data
`-- screenshots/
```

The screens never write SQL. They call functions in `database.py`, so rules such as validation live in one place and can be tested without opening a window:

```
python test_database.py
```

## Screenshots

**Dashboard with charts**

![Dashboard with charts](screenshots/01-fin_dashboard.png)

**Transactions**

![Transactions](screenshots/02-fin_transactions.png)

**Budgets**

![Budgets](screenshots/03-fin_budgets.png)

**Monthly report**

![Monthly report](screenshots/04-fin_reports.png)

## Author

Vinit Gill (GF202572138)
