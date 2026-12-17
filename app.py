import os
import sqlite3
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash, abort, session

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "camp.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret-before-publishing")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                parent_name TEXT NOT NULL,
                child_name TEXT NOT NULL,
                child_age TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT,
                message TEXT,
                created_at TEXT NOT NULL
            )
        """)

@app.route("/")
def home():
    return render_template("index.html", page="home")

@app.route("/about")
def about():
    return render_template("about.html", page="about")

@app.route("/program")
def program():
    return render_template("program.html", page="program")

@app.route("/journal")
def journal():
    return render_template("journal.html", page="journal")

@app.route("/contacts")
def contacts():
    return render_template("contacts.html", page="contacts")

@app.route("/apply", methods=["GET", "POST"])
def apply():
    if request.method == "POST":
        parent_name = request.form.get("parent_name", "").strip()
        child_name = request.form.get("child_name", "").strip()
        child_age = request.form.get("child_age", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        message = request.form.get("message", "").strip()

        if not all([parent_name, child_name, child_age, email]):
            flash("Пожалуйста, заполните все обязательные поля.", "error")
            return render_template("apply.html", page="apply")

        with get_db() as db:
            db.execute("""
                INSERT INTO applications
                (parent_name, child_name, child_age, email, phone, message, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (parent_name, child_name, child_age, email, phone, message,
                  datetime.now().strftime("%Y-%m-%d %H:%M")))
        flash("Спасибо! Заявка сохранена. Мы свяжемся с вами.", "success")
        return redirect(url_for("apply"))
    return render_template("apply.html", page="apply")

@app.route("/staff/login", methods=["GET", "POST"])
def staff_login():
    if request.method == "POST":
        password = request.form.get("password", "")
        expected = os.environ.get("ADMIN_PASSWORD", "change-me")
        if password == expected:
            session["staff"] = True
            return redirect(url_for("staff_applications"))
        flash("Неверный пароль.", "error")
    return render_template("staff_login.html", page="")

@app.route("/staff/applications")
def staff_applications():
    if not session.get("staff"):
        return redirect(url_for("staff_login"))
    with get_db() as db:
        applications = db.execute(
            "SELECT * FROM applications ORDER BY id DESC"
        ).fetchall()
    return render_template("staff_applications.html", applications=applications, page="")

@app.route("/staff/logout")
def staff_logout():
    session.pop("staff", None)
    return redirect(url_for("home"))

@app.errorhandler(404)
def not_found(error):
    return render_template("404.html", page=""), 404

init_db()

if __name__ == "__main__":
    app.run(debug=True)
