from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB_NAME = "database.db"

# ساخت جدول بیماران (فقط بار اول اجرا میشه)
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            file_number TEXT NOT NULL,
            next_visit TEXT NOT NULL,
            follow_up TEXT
        )
    """)
    conn.commit()
    conn.close()

# افزودن بیمار جدید
def add_patient(name, file_number, next_visit, follow_up):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO patients (name, file_number, next_visit, follow_up) VALUES (?, ?, ?, ?)",
                   (name, file_number, next_visit, follow_up))
    conn.commit()
    conn.close()

# گرفتن بیماران (با امکان فیلتر بر اساس تاریخ)
def get_patients(filter_date=None):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    if filter_date:
        cursor.execute("SELECT * FROM patients WHERE next_visit = ? ORDER BY next_visit", (filter_date,))
    else:
        cursor.execute("SELECT * FROM patients ORDER BY next_visit")
    patients = cursor.fetchall()
    conn.close()
    return patients

# حذف بیمار
def delete_patient(patient_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
    conn.commit()
    conn.close()

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form["name"]
        file_number = request.form["file_number"]
        next_visit = request.form["next_visit"]
        follow_up = request.form["follow_up"]

        try:
            datetime.strptime(next_visit, "%Y-%m-%d")
            add_patient(name, file_number, next_visit, follow_up)
        except ValueError:
            pass

        return redirect("/")

    query_date = request.args.get("date")
    patients = get_patients(query_date)
    return render_template("index.html", patients=patients)

@app.route("/delete/<int:patient_id>")
def delete(patient_id):
    delete_patient(patient_id)
    return redirect("/")

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
