# Prepared with assistance from ChatGPT.
from getpass import getpass
import sqlite3
from werkzeug.security import generate_password_hash

connection = sqlite3.connect("students.db")
connection.execute("PRAGMA foreign_keys = ON")

national_id = input("National ID: ").strip()
password = getpass("Password: ")
confirmation = getpass("Confirm password: ")

if not national_id or not password or password != confirmation:
    print("Invalid input or passwords do not match")
    connection.close()
    raise SystemExit(1)

# Find the student's record.
student = connection.execute(
    "SELECT * FROM students WHERE national_id = ?",
    (national_id,),
).fetchone()

if not student:
    print("No student found")
    connection.close()
    raise SystemExit(1)

# The first value in the student's row is their internal ID.
student_id = student[0]

# Prevent duplicate usernames or multiple accounts for one student.
existing_user = connection.execute(
    "SELECT user_id FROM users WHERE username = ? OR student_id = ?",
    (national_id, student_id),
).fetchone()

if existing_user:
    print("User already exists for this username or student")
    connection.close()
    raise SystemExit(1)

password_hash = generate_password_hash(password)

try:
    connection.execute(
        """
        INSERT INTO users (username, password_hash, role, student_id)
        VALUES (?, ?, ?, ?)
        """,
        (national_id, password_hash, "student", student_id),
    )
    connection.commit()
except sqlite3.IntegrityError:
    connection.rollback()
    print("Could not create the student account")
    raise SystemExit(1)
finally:
    connection.close()

print("Student account created successfully")