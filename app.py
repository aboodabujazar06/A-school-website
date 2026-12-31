import os
import sqlite3
from flask import Flask, redirect, render_template, request, session
from werkzeug.security import check_password_hash
from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
CSRFProtect(app)


@app.route("/")
def index():
    if not session.get("user_id"):
        return redirect("/login")
    
    connection = sqlite3.connect("students.db")
    current_user = connection.execute(
            "SELECT * FROM users WHERE user_id = ?",
            (session["user_id"],),
        ).fetchone()
    connection.close()
    if not current_user:
        session.clear()
        return redirect("/login")
    if current_user[3] == "student":
        return redirect(f"/student/{current_user[4]}")

    return render_template("index.html", current_user = current_user)


@app.route("/addstudent", methods=["GET", "POST"])
def add():
    if not session.get("user_id"):
        return redirect("/login")
    # AI assistance: ChatGPT helped me write and debug this part,
    # including input validation and database error handling.  
    connection = sqlite3.connect("students.db")
    current_user = connection.execute(
        "SELECT * FROM users WHERE user_id = ?",
        (session["user_id"],),
    ).fetchone()
    connection.close()

    if not current_user:
        session.clear()
        return redirect("/login")

    if current_user[3] != "admin":
        return "Access denied", 403

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        national_id = request.form.get("national_id", "").strip()
        age = request.form.get("age")

        if not name or not national_id or not age:
            return "Missing required fields", 400

        try:
            age = int(age)
            if age < 1:
                return "Wrong age input", 400
        except ValueError:
            return "Wrong age input", 400

        connection = sqlite3.connect("students.db")
        connection.execute("PRAGMA foreign_keys = ON")

        try:
            cursor = connection.execute(
                "INSERT INTO students (name, national_id, age) VALUES (?, ?, ?)",
                (name, national_id, age),
            )
            student_id = cursor.lastrowid
            connection.execute("INSERT INTO grades (student_id, subject_id) SELECT ?, id from subjects" , (student_id,))
            connection.commit()
        except sqlite3.IntegrityError:
            connection.rollback()
            return "National ID exists", 400
        finally:
            connection.close()

        return redirect("/")

    return render_template("add_student.html", current_user = current_user)


@app.route("/registeredstudents", methods=["GET"])
def show():
    if not session.get("user_id"):
        return redirect("/login")
        

    connection = sqlite3.connect("students.db")
    
    current_user = connection.execute("SELECT * FROM users WHERE user_id = ?", ([session["user_id"]])).fetchone()
    
    if not current_user:
        session.clear()
        connection.close()
        return redirect("/login")
    if current_user[3] == "student":
      connection.close()
      return "Access denied", 403
    students = connection.execute("SELECT * FROM students").fetchall()
    connection.close()
    return render_template("registeredstudents.html", students=students)


@app.route("/student/<int:student_id>", methods=["GET", "POST"])
def student_page(student_id):
    if not session.get("user_id"):
        return redirect("/login")

    connection = sqlite3.connect("students.db")
    student = connection.execute(
        "SELECT * FROM students WHERE id = ?", (student_id,)
    ).fetchone()
    current_user = connection.execute(
        "SELECT * FROM users WHERE user_id = ?", ([session["user_id"]])
    ).fetchone()
    connection.close()

# AI assistance: ChatGPT helped me with this access check,
# which prevents students from viewing other students' records
    
    if not current_user:
        session.clear()
        return  redirect("/login")

    if current_user[3] == "student" and current_user[4] != student_id:
        return "Access denied", 403
   
        
    
        

    if not student:
        return "Student not found", 404
    if request.method == "POST":
        if current_user[3] not in ["admin", "teacher"]:
            return "Access denied", 403
        
        quiz = request.form.get("quiz")
        midterm = request.form.get("midterm")
        final = request.form.get("final")
        subject_id = request.form.get("subject_id", "")

        try:
            quiz = int(quiz)
            midterm = int(midterm)
            final = int(final)
            subject_id = int(subject_id)
        except (ValueError, TypeError):
            return "Enter valid whole-number grades", 400

        if quiz < 0 or quiz > 20:
            return "Quiz must be between 0 and 20", 400
        if midterm < 0 or midterm > 30:
            return "Midterm must be between 0 and 30", 400
        if final < 0 or final > 50:
            return "Final must be between 0 and 50", 400

        connection = sqlite3.connect("students.db")
        
        subject_record = connection.execute("SELECT teacher_id FROM subjects WHERE id = ?", (subject_id,)).fetchone()
        if not subject_record:
            connection.close()
            return "Subject Not found", 404

        if current_user[3] == "teacher" and subject_record[0] != current_user[0]:
            connection.close()
            return "Access Denied", 403
        connection.execute(
            "UPDATE grades SET quiz = ?, midterm = ?, final = ? WHERE student_id = ? AND subject_id = ?",
            (quiz, midterm, final, student_id, subject_id),
        )
        
        connection.commit()
        connection.close()

        return redirect(f"/student/{student_id}")

    # AI assistance: ChatGPT helped me with these queries, which show
# teachers only their own subjects, while other users see all grades.

    connection = sqlite3.connect("students.db")
    student_grades = connection.execute("SELECT subjects.name, grades.total, grades.quiz, grades.midterm, grades.final, subjects.id FROM subjects JOIN grades ON grades.subject_id = subjects.id WHERE grades.student_id = ?", (student_id,)).fetchall()
    if current_user[3] == "teacher":
        student_grades = connection.execute(
       "SELECT subjects.name, grades.total, grades.quiz, grades.midterm, grades.final, subjects.id FROM subjects JOIN grades ON grades.subject_id = subjects.id WHERE grades.student_id = ? AND subjects.teacher_id = ?",
       (student_id, current_user[0]),
       ).fetchall()
    else:
      student_grades = connection.execute(
             "SELECT subjects.name, grades.total, grades.quiz, grades.midterm, grades.final, subjects.id FROM subjects JOIN grades ON grades.subject_id = subjects.id WHERE grades.student_id = ?",
             (student_id,),
             ).fetchall()
    connection.close()
    return render_template("student.html", student=student, current_user = current_user, student_grades = student_grades)


@app.route("/student/<int:student_id>/delete", methods=["POST"])
def delete_student(student_id):
    if not session.get("user_id"):
        return redirect("/login")

    connection = sqlite3.connect("students.db")
   
    current_user = connection.execute(
        "SELECT * FROM users WHERE user_id = ?",
        (session["user_id"],),
    ).fetchone()
    connection.close()

    if not current_user:
        session.clear()
        return redirect("/login")

    if current_user[3] != "admin":
        return "Access denied", 403

    connection = sqlite3.connect("students.db")
    connection.execute("PRAGMA foreign_keys = ON")
    student = connection.execute(
        "SELECT * FROM students WHERE id = ?", (student_id,)
    ).fetchone()

    if not student:
        connection.close()
        return "Student not found", 404
    try:
        connection.execute("DELETE FROM users WHERE student_id =?", (student_id,))
        connection.execute("DELETE FROM students WHERE id = ?", (student_id,))
        connection.commit()
    except(sqlite3.Error):
        connection.rollback()
        return "An error occured while processing", 500     
    finally:
        connection.close()

    return redirect("/registeredstudents", )


@app.route("/login", methods=["GET", "POST"])
def login():

# AI assistance: ChatGPT helped me with this login logic,
# including input validation and password hash checking.
    
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username:
            return "Empty name", 400
        if not password:
            return "Empty password", 400

        connection = sqlite3.connect("students.db")
        user = connection.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        connection.close()


        if not user:
            return "Invalid username or password", 401
        if not check_password_hash(user[2], password):
            return "Invalid username or password", 401

        session.clear()
        session["user_id"] = user[0]
        return redirect("/")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect("/login")