import os
import sqlite3
from datetime import date, datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(APP_DIR, "attendance.db"))
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-demo-secret")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            course TEXT NOT NULL,
            semester TEXT NOT NULL,
            email TEXT
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Present','Absent')),
            UNIQUE(student_id, attendance_date),
            FOREIGN KEY(student_id) REFERENCES students(id)
        )""")
        existing = db.execute("SELECT id FROM users WHERE username='admin'").fetchone()
        if not existing:
            db.execute("INSERT INTO users(username,password_hash) VALUES(?,?)",
                       ("admin", generate_password_hash("admin123")))
        db.commit()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/", methods=["GET"])
def index():
    return redirect(url_for("dashboard" if "user_id" in session else "login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        with get_db() as db:
            user = db.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    today = date.today().isoformat()
    with get_db() as db:
        total = db.execute("SELECT COUNT(*) n FROM students").fetchone()["n"]
        present = db.execute("SELECT COUNT(*) n FROM attendance WHERE attendance_date=? AND status='Present'", (today,)).fetchone()["n"]
        absent = db.execute("SELECT COUNT(*) n FROM attendance WHERE attendance_date=? AND status='Absent'", (today,)).fetchone()["n"]
        recent = db.execute("""SELECT s.roll_no,s.name,a.status,a.attendance_date
                               FROM attendance a JOIN students s ON s.id=a.student_id
                               ORDER BY a.attendance_date DESC, a.id DESC LIMIT 8""").fetchall()
    return render_template("dashboard.html", total=total, present=present, absent=absent, recent=recent, today=today)

@app.route("/students", methods=["GET", "POST"])
@login_required
def students():
    if request.method == "POST":
        roll = request.form.get("roll_no", "").strip()
        name = request.form.get("name", "").strip()
        course = request.form.get("course", "").strip()
        semester = request.form.get("semester", "").strip()
        email = request.form.get("email", "").strip()
        if not all([roll, name, course, semester]):
            flash("Roll number, name, course and semester are required.", "error")
        else:
            try:
                with get_db() as db:
                    db.execute("INSERT INTO students(roll_no,name,course,semester,email) VALUES(?,?,?,?,?)",
                               (roll, name, course, semester, email))
                    db.commit()
                flash("Student added successfully.", "success")
            except sqlite3.IntegrityError:
                flash("That roll number already exists.", "error")
        return redirect(url_for("students"))
    with get_db() as db:
        rows = db.execute("SELECT * FROM students ORDER BY roll_no").fetchall()
    return render_template("students.html", students=rows)

@app.route("/students/<int:student_id>/delete", methods=["POST"])
@login_required
def delete_student(student_id):
    with get_db() as db:
        db.execute("DELETE FROM attendance WHERE student_id=?", (student_id,))
        db.execute("DELETE FROM students WHERE id=?", (student_id,))
        db.commit()
    flash("Student and related attendance records deleted.", "success")
    return redirect(url_for("students"))

@app.route("/attendance", methods=["GET", "POST"])
@login_required
def attendance():
    selected_date = request.values.get("attendance_date", date.today().isoformat())
    if request.method == "POST":
        with get_db() as db:
            students = db.execute("SELECT id FROM students").fetchall()
            for student in students:
                status = request.form.get(f"status_{student['id']}", "Absent")
                db.execute("""INSERT INTO attendance(student_id,attendance_date,status)
                              VALUES(?,?,?)
                              ON CONFLICT(student_id,attendance_date)
                              DO UPDATE SET status=excluded.status""",
                           (student["id"], selected_date, status))
            db.commit()
        flash("Attendance saved for " + selected_date + ".", "success")
        return redirect(url_for("attendance", attendance_date=selected_date))
    with get_db() as db:
        rows = db.execute("""SELECT s.*, a.status FROM students s
                             LEFT JOIN attendance a ON a.student_id=s.id AND a.attendance_date=?
                             ORDER BY s.roll_no""", (selected_date,)).fetchall()
    return render_template("attendance.html", students=rows, selected_date=selected_date)

@app.route("/reports")
@login_required
def reports():
    with get_db() as db:
        rows = db.execute("""SELECT s.id,s.roll_no,s.name,
             COUNT(a.id) AS marked,
             SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) AS present
             FROM students s LEFT JOIN attendance a ON a.student_id=s.id
             GROUP BY s.id ORDER BY s.roll_no""").fetchall()
    report_rows = []
    for row in rows:
        marked = row["marked"] or 0
        present = row["present"] or 0
        pct = round((present / marked) * 100, 2) if marked else 0
        report_rows.append(dict(roll_no=row["roll_no"], name=row["name"],
                                marked=marked, present=present, percentage=pct))
    return render_template("reports.html", rows=report_rows)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
