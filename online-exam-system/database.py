"""database.py - all SQLite code for the Online Examination System.

Marking is done HERE, never in the screens, so a student cannot cheat by
changing what the UI sends: the UI only reports which option was chosen.
"""

import os
import random
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exam.db")
OPTIONS = ["A", "B", "C", "D"]


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS exams (
                id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
                duration_min INTEGER NOT NULL CHECK (duration_min > 0),
                pass_percent REAL NOT NULL, created TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_id INTEGER NOT NULL REFERENCES exams(id) ON DELETE CASCADE,
                text TEXT NOT NULL, opt_a TEXT NOT NULL, opt_b TEXT NOT NULL,
                opt_c TEXT NOT NULL, opt_d TEXT NOT NULL,
                correct TEXT NOT NULL CHECK (correct IN ('A','B','C','D')),
                marks INTEGER NOT NULL DEFAULT 1 CHECK (marks > 0));
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL,
                exam_id INTEGER NOT NULL REFERENCES exams(id) ON DELETE CASCADE,
                score INTEGER NOT NULL, total INTEGER NOT NULL, percent REAL NOT NULL,
                passed INTEGER NOT NULL, seconds_taken INTEGER NOT NULL, taken_on TEXT NOT NULL);
        """)


def _int(value, label, minimum=1, maximum=None):
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{label} must be a whole number.")
    if number < minimum or (maximum is not None and number > maximum):
        raise ValueError(f"{label} must be between {minimum} and {maximum or 'a large number'}.")
    return number


# ---------- exams ----------

def _check_exam(d):
    if not d["title"].strip():
        raise ValueError("Exam title is required.")
    return _int(d["duration"], "Duration (minutes)", 1, 300), _int(d["pass_percent"], "Pass percent", 1, 100)


def add_exam(d):
    duration, pass_percent = _check_exam(d)
    with get_connection() as conn:
        conn.execute("INSERT INTO exams (title, duration_min, pass_percent, created) VALUES (?, ?, ?, ?)",
                     (d["title"].strip(), duration, pass_percent, datetime.now().strftime("%Y-%m-%d")))


def update_exam(exam_id, d):
    duration, pass_percent = _check_exam(d)
    with get_connection() as conn:
        conn.execute("UPDATE exams SET title=?, duration_min=?, pass_percent=? WHERE id=?",
                     (d["title"].strip(), duration, pass_percent, exam_id))


def delete_exam(exam_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM exams WHERE id=?", (exam_id,))


def list_exams(only_ready=False):
    """Exams with question count and total marks. only_ready hides empty exams."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT e.*, COUNT(q.id) AS questions, COALESCE(SUM(q.marks), 0) AS marks "
            "FROM exams e LEFT JOIN questions q ON q.exam_id = e.id GROUP BY e.id ORDER BY e.id").fetchall()
    return [r for r in rows if r["questions"] > 0] if only_ready else rows


def get_exam(exam_id):
    with get_connection() as conn:
        return conn.execute("SELECT * FROM exams WHERE id=?", (exam_id,)).fetchone()


# ---------- questions ----------

def _check_question(d):
    for key, label in (("text", "Question"), ("a", "Option A"), ("b", "Option B"),
                       ("c", "Option C"), ("d", "Option D")):
        if not d[key].strip():
            raise ValueError(f"{label} is required.")
    if d["correct"] not in OPTIONS:
        raise ValueError("Choose the correct option (A, B, C or D).")
    return _int(d["marks"], "Marks", 1, 100)


def add_question(exam_id, d):
    if not exam_id:
        raise ValueError("Choose an exam first.")
    marks = _check_question(d)
    with get_connection() as conn:
        conn.execute("INSERT INTO questions (exam_id, text, opt_a, opt_b, opt_c, opt_d, correct, marks) "
                     "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                     (exam_id, d["text"].strip(), d["a"].strip(), d["b"].strip(), d["c"].strip(),
                      d["d"].strip(), d["correct"], marks))


def update_question(qid, d):
    marks = _check_question(d)
    with get_connection() as conn:
        conn.execute("UPDATE questions SET text=?, opt_a=?, opt_b=?, opt_c=?, opt_d=?, correct=?, marks=? "
                     "WHERE id=?", (d["text"].strip(), d["a"].strip(), d["b"].strip(), d["c"].strip(),
                                    d["d"].strip(), d["correct"], marks, qid))


def delete_question(qid):
    with get_connection() as conn:
        conn.execute("DELETE FROM questions WHERE id=?", (qid,))


def list_questions(exam_id):
    with get_connection() as conn:
        return conn.execute("SELECT * FROM questions WHERE exam_id=? ORDER BY id", (exam_id,)).fetchall()


def questions_for_attempt(exam_id, shuffle=True):
    """Questions as plain dicts WITHOUT the correct answer (safe to show a student)."""
    rows = list_questions(exam_id)
    items = [{"id": r["id"], "text": r["text"], "marks": r["marks"],
              "options": {"A": r["opt_a"], "B": r["opt_b"], "C": r["opt_c"], "D": r["opt_d"]}}
             for r in rows]
    if shuffle:
        random.shuffle(items)
    return items


# ---------- marking and results ----------

def evaluate(exam_id, answers):
    """answers: {question_id: 'A'..'D'} (missing = unanswered). Returns the full marking."""
    exam = get_exam(exam_id)
    questions = list_questions(exam_id)
    score = total = right = 0
    review = []
    for q in questions:
        given = answers.get(q["id"], "")
        total += q["marks"]
        correct = given == q["correct"]
        if correct:
            score += q["marks"]
            right += 1
        review.append({"text": q["text"], "given": given, "correct_option": q["correct"],
                       "given_text": q[f"opt_{given.lower()}"] if given else "(not answered)",
                       "correct_text": q[f"opt_{q['correct'].lower()}"], "is_correct": correct})
    percent = round(score / total * 100, 1) if total else 0.0
    return {"exam_title": exam["title"], "score": score, "total": total, "right": right,
            "count": len(questions), "percent": percent,
            "passed": percent >= exam["pass_percent"], "pass_percent": exam["pass_percent"],
            "review": review}


def save_result(username, exam_id, evaluation, seconds_taken):
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO results (username, exam_id, score, total, percent, passed, seconds_taken, taken_on) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (username, exam_id, evaluation["score"], evaluation["total"], evaluation["percent"],
             int(evaluation["passed"]), int(seconds_taken), datetime.now().strftime("%Y-%m-%d %H:%M")))
        return cur.lastrowid


def list_results(username=None, exam_id=None):
    sql = ("SELECT r.*, e.title AS exam, COALESCE(u.full_name, r.username) AS student FROM results r "
           "JOIN exams e ON e.id = r.exam_id LEFT JOIN users u ON u.username = r.username WHERE 1=1 ")
    params = []
    if username:
        sql += "AND r.username = ? "
        params.append(username)
    if exam_id:
        sql += "AND r.exam_id = ? "
        params.append(exam_id)
    sql += "ORDER BY r.id DESC"
    with get_connection() as conn:
        return conn.execute(sql, params).fetchall()


def result_slip(evaluation, student_name):
    """The printable result sheet (the 'result generation' feature)."""
    verdict = "PASSED" if evaluation["passed"] else "FAILED"
    lines = ["ONLINE EXAMINATION - RESULT SLIP", "=" * 60,
             f"Student : {student_name}", f"Exam    : {evaluation['exam_title']}",
             f"Date    : {datetime.now().strftime('%Y-%m-%d %H:%M')}", "-" * 60,
             f"Score      : {evaluation['score']} / {evaluation['total']}",
             f"Percentage : {evaluation['percent']}%  (pass mark {evaluation['pass_percent']}%)",
             f"Correct    : {evaluation['right']} of {evaluation['count']} questions",
             f"Result     : {verdict}", "-" * 60, "QUESTION REVIEW"]
    for i, r in enumerate(evaluation["review"], 1):
        mark = "Correct" if r["is_correct"] else "Wrong"
        lines.append(f"{i}. {r['text']}")
        lines.append(f"   Your answer   : {r['given_text']}   [{mark}]")
        if not r["is_correct"]:
            lines.append(f"   Right answer  : {r['correct_text']}")
    return "\n".join(lines)


def seed_sample_exam():
    """Create a demo exam the first time the app runs, so there is something to take."""
    if list_exams():
        return
    add_exam({"title": "Python Basics Quiz", "duration": "5", "pass_percent": "40"})
    exam_id = list_exams()[0]["id"]
    sample = [
        ("Which keyword defines a function in Python?", "func", "def", "function", "lambda", "B"),
        ("What is the output of len('Tkinter')?", "6", "7", "8", "Error", "B"),
        ("Which data type is immutable?", "list", "dict", "tuple", "set", "C"),
        ("Which module gives Python a built-in GUI toolkit?", "pygame", "tkinter", "flask", "numpy", "B"),
        ("What does 3 ** 2 evaluate to?", "6", "9", "5", "32", "B"),
    ]
    for text, a, b, c, d, correct in sample:
        add_question(exam_id, {"text": text, "a": a, "b": b, "c": c, "d": d,
                               "correct": correct, "marks": "2"})
