CREATE TABLE students (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    national_id TEXT NOT NULL UNIQUE,
    age INTEGER NOT NULL CHECK(age > 0)
, quiz INTEGER CHECK(quiz BETWEEN 0 AND 20), midterm INTEGER CHECK(midterm BETWEEN 0 AND 30), final INTEGER CHECK(final BETWEEN 0 AND 50), total integer generated always as (quiz+ midterm+ final) virtual);

CREATE TABLE users (
 user_id INTEGER PRIMARY KEY,
 username TEXT NOT NULL UNIQUE,
 password_hash TEXT NOT NULL,
role TEXT NOT NULL CHECK(role IN ('student', 'admin', 'teacher')),
student_id INTEGER UNIQUE REFERENCES students(id),

CHECK (
    (role = 'student' AND student_id IS NOT NULL)
    OR
    (role IN ('teacher', 'admin') AND student_id IS NULL)
)

);