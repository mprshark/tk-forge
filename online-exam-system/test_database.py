"""Check the exam logic without any screens:   python test_database.py"""

import os
import auth
import database as db

db.DB_PATH = db.DB_PATH.replace("exam.db", "test_exam.db")
if os.path.exists(db.DB_PATH):
    os.remove(db.DB_PATH)
db.init_db()
auth.ensure_users(db.get_connection)
db.seed_sample_exam()

exam = db.list_exams()[0]
questions = db.questions_for_attempt(exam["id"], shuffle=False)
assert "correct" not in questions[0], "the correct answer must never reach the student"

answers = {q["id"]: "B" for q in questions}        # answer B everywhere
ev = db.evaluate(exam["id"], answers)
print("Score", ev["score"], "/", ev["total"], "-", ev["percent"], "%  passed:", ev["passed"])
assert ev["score"] == 8      # Q1, Q2, Q4, Q5 are B -> 4 x 2 marks

db.save_result("admin", exam["id"], ev, 95)
assert len(db.list_results("admin")) == 1
print(db.result_slip(ev, "Test Student").splitlines()[0])

os.remove(db.DB_PATH)
print("All good.")
