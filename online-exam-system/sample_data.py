"""Add a second demo exam and a student with a result.   python sample_data.py"""

import auth
import database as db

db.init_db()
auth.ensure_users(db.get_connection)
db.seed_sample_exam()
db.add_exam({"title": "General Knowledge", "duration": "8", "pass_percent": "50"})
exam_id = db.list_exams()[-1]["id"]
for text, a, b, c, d, correct in [
        ("What is the capital of India?", "Mumbai", "New Delhi", "Kolkata", "Chennai", "B"),
        ("How many states does India have?", "26", "28", "30", "32", "B"),
        ("Who wrote the national anthem of India?", "Tagore", "Gandhi", "Nehru", "Bose", "A"),
        ("Which planet is known as the Red Planet?", "Venus", "Jupiter", "Mars", "Saturn", "C")]:
    db.add_question(exam_id, {"text": text, "a": a, "b": b, "c": c, "d": d, "correct": correct, "marks": "1"})
try:
    auth.create_user(db.get_connection, "student1", "student123", "student", "Demo Student")
except ValueError:
    pass
first = db.list_exams()[0]
qs = db.questions_for_attempt(first["id"], shuffle=False)
ev = db.evaluate(first["id"], {q["id"]: "B" for q in qs})
db.save_result("student1", first["id"], ev, 140)
print("Demo data added. Student login: student1 / student123")
