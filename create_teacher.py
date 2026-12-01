from getpass import getpass
import sqlite3
from werkzeug.security import generate_password_hash

connection = sqlite3.connect("students.db")
username = input("username: ").strip()
password = getpass("password: ")

if not username or not password:
    print("Invalid input")
    connection.close()
    raise SystemExit(1)

password_hash = generate_password_hash(password)
existing_user = connection.execute("SELECT username from users WHERE username = ?", (username,)).fetchone()
if  existing_user:
    print("User already exists")
    connection.close()
    raise SystemExit(1)

connection.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)", (username, password_hash, "teacher"))
connection.commit()
connection.close()
print("Teacher account created successfully")


 