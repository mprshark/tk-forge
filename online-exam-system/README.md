# Online Examination System

Create multiple-choice exams, let students take them against a countdown timer, and get automatic marking and result slips.

**Student:** Mohit Boora  |  **ID:** GF202572137
**Built with:** Python 3 and **Tkinter only** (plus the standard-library `sqlite3`, `hashlib`, `csv`, `datetime`). No third-party packages.

## Features

- **MCQ tests** - admin creates exams and questions (4 options, marks per question)
- **Timer** - live countdown; the exam is submitted automatically when time runs out
- **Automatic evaluation** - marking happens in `database.py`, so the screen never sees the correct answers
- **Result generation** - score, percentage, pass/fail and a full question review; save the slip as a text file
- **Student accounts** - students register themselves; admin sees every result and can export CSV
- **Question palette** - jump between questions, answered ones turn green
- **Salted PBKDF2 password hashing** from the standard library

## How to run

1. Install Python 3.9 or newer from python.org (Tkinter is included on Windows and macOS; on Ubuntu/Debian run `sudo apt install python3-tk`).
2. Download or clone this repository:
   ```
   git clone https://github.com/<your-github-username>/online-exam-system.git
   cd online-exam-system
   ```
3. Start the app:
   ```
   python main.py
   ```
   The SQLite database file is created automatically on the first run.

**Login:** Admin: `admin` / `admin123`. Students: use *Create a new account* on the login screen. A demo exam is created on the first run.

Want demo data for a quick look? Run `python sample_data.py` once before `python main.py`.

## Project structure

```
online-exam-system/
|-- main.py            # window, login and routing (admin / student)
|-- database.py        # ALL SQLite code and the marking logic
|-- auth.py            # login, registration, password hashing
|-- widgets.py         # shared styling, tables, forms
|-- ui/
|   |-- admin.py       # exams, questions, results
|   |-- student.py     # available exams, my results
|   |-- exam_taker.py  # timer, questions, result screen
|-- test_database.py   # checks the logic without a GUI
|-- sample_data.py     # optional extra exam + demo student
`-- screenshots/
```

The screens never write SQL. They call functions in `database.py`, so rules such as validation live in one place and can be tested without opening a window:

```
python test_database.py
```

## Screenshots

**Login**

![Login](screenshots/01-exam_login.png)

**Admin: questions**

![Admin: questions](screenshots/02-exam_admin_questions.png)

**Taking an exam**

![Taking an exam](screenshots/03-exam_taking.png)

**Result**

![Result](screenshots/04-exam_result.png)

**Admin: all results**

![Admin: all results](screenshots/05-exam_admin_results.png)

## Author

Mohit Boora (GF202572137)
