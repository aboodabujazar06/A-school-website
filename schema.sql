CREATE TABLE students (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    national_id TEXT NOT NULL UNIQUE,
    age INTEGER NOT NULL CHECK(age > 0)
, quiz INTEGER CHECK(quiz BETWEEN 0 AND 20), midterm INTEGER CHECK(midterm BETWEEN 0 AND 30), final INTEGER CHECK(final BETWEEN 0 AND 50), total integer generated always as (quiz+ midterm+ final) virtual);
