from getpass import getpass
import sqlite3
from werkzeug.security import generate_password_hash

username = input("username: ").strip()
password = getpass("New password: ")
confirmation = getpass("Confirm password: ")

if not username or not password or  password != confirmation:
    print("Invalid input or passwords do not match!")
    raise SystemExit(1)

connection = sqlite3.connect("students.db")
new_password = connection.execute(
    "UPDATE users SET password_hash = ? WHERE username = ? AND role = ?", (generate_password_hash(password), username, "teacher")
)

connection.commit()
connection.close()

if new_password.rowcount == 1:
    print("Password updated successfully")
else:
    print("Teacher not found")    