<p align="center">
  <img src="banner.svg" alt="Python Tkinter Projects" width="100%">
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white">
  <img alt="GUI" src="https://img.shields.io/badge/GUI-Tkinter-22d3ee">
  <img alt="Database" src="https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white">
  <img alt="Dependencies" src="https://img.shields.io/badge/dependencies-none-2ea44f">
</p>

# Tkinter Desktop Apps

Five complete desktop applications built with **pure Python Tkinter** and the standard-library `sqlite3`. No third-party packages, no installs beyond Python itself.

Every app follows the same clean layout: the screens (`ui/`) never write SQL, all data rules live in `database.py`, and each project ships a `test_database.py` that checks the logic without opening a window.

## Projects

| # | Project | Built by | ID | Highlights |
|---|---------|----------|----|------------|
| 1 | [Library Management System](library-management) | Pranshu Pathak | GF202565852 | Book issuing and returns, automatic fines, member management, search |
| 2 | [Personal Finance Manager](finance-manager) | Vinit Gill | GF202572138 | Income and expenses, budgets, Canvas-drawn charts, monthly reports |
| 3 | [Hospital Management System](hospital-management) | Harish Banjara | GF202571717 | Patients, doctors, appointments, medical history, billing |
| 4 | [Online Examination System](online-exam-system) | Mohit Boora | GF202572137 | MCQ exams, countdown timer, automatic marking, result slips |
| 5 | [Inventory Management System](inventory-management) | Aaditya Singh | GF202573250 | Stock tracking, barcode-driven point of sale, sales reports |

## Preview

| Library | Finance | Hospital |
|:---:|:---:|:---:|
| <img src="library-management/screenshots/01-lib_dash.png" width="260"> | <img src="finance-manager/screenshots/01-fin_dashboard.png" width="260"> | <img src="hospital-management/screenshots/01-hos_dash.png" width="260"> |

| Online Exam | Inventory |
|:---:|:---:|
| <img src="online-exam-system/screenshots/03-exam_taking.png" width="260"> | <img src="inventory-management/screenshots/04-inv_pos.png" width="260"> |

More screenshots are in each project's own README.

## Quick start

1. Install **Python 3.9 or newer** from [python.org](https://www.python.org/downloads/).
   Tkinter is included on Windows and macOS. On Ubuntu or Debian run `sudo apt install python3-tk`.
2. Clone the repository and open the project you want:
   ```bash
   git clone https://github.com/YOUR-USERNAME/tkinter-desktop-apps.git
   cd tkinter-desktop-apps/library-management
   ```
3. Start it:
   ```bash
   python main.py        # Windows
   python3 main.py       # macOS / Linux
   ```
   The database file is created automatically on the first run.

Optional: run `sample_data.py` once before `main.py` to load demo records, and `test_database.py` to check the logic.

## Logins

| Project | Username | Password |
|---------|----------|----------|
| Library Management | `admin` | `admin123` |
| Personal Finance Manager | none | none (opens straight to the dashboard) |
| Hospital Management | `admin` | `admin123` |
| Online Examination | `admin` | `admin123` |
| Inventory Management | `admin` | `admin123` |

In the exam system, students register themselves with **Create a new account** on the login screen.
Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes (standard-library `hashlib`), never as plain text. Change the default admin password after the first run.

## Repository layout

```
tkinter-desktop-apps/
|-- banner.svg
|-- README.md
|-- library-management/
|-- finance-manager/
|-- hospital-management/
|-- online-exam-system/
`-- inventory-management/
```

Inside each project:

```
main.py            window, login and tabs
database.py        all SQLite code and business rules
auth.py            login screen and password hashing (where the app has a login)
widgets.py         shared styling, tables and forms
ui/                one file per screen
test_database.py   logic checks without a GUI
sample_data.py     optional demo data
screenshots/
```

## Tech

- Python 3.9+
- Tkinter / ttk for the interface, `tkinter.Canvas` for the finance charts
- SQLite through the standard-library `sqlite3`
- `hashlib`, `csv`, `datetime` from the standard library

## Authors

Pranshu Pathak (GF202565852), Vinit Gill (GF202572138), Harish Banjara (GF202571717), Mohit Boora (GF202572137) and Aaditya Singh (GF202573250).
