# A school website
## the video's link on Youtube:
https://youtu.be/uzHTc1KtqNI
## Description
School's Portal is a web application for managing high school students and their grades across eight subjects. It is built with Python, Flask, and SQLite and provides separate access for administrators, teachers, and students.

## Teacher's features
The admin can create an account for each teacher using a script in the terminal. The account is saved in the program's database, and the admin gives the teacher a username and password to log in to the website. Each teacher is assigned to one subject.

After logging in, the teacher will find a link to the registered students list. When they open a student's page, the student's name, national ID, and age will appear at the top. Below, they will find a form for their assigned subject with three grade inputs: Quiz, Midterm, and Final. The total is calculated automatically and displays "Not graded yet" until grades have been entered.

The teacher can click "Save Grades" to save their changes. They can only update grades for their assigned subject. At the bottom of the page, they will find a link to go back to the registered students list.

## Student Features
The admin can create an account for each student using a script in the terminal. The account is saved in the program's database, and the student's national ID is used as the username. The admin gives the student a password to log in to the website.

After logging in, the student is taken directly to their own page. They can see their Quiz, Midterm, Final, and Total grades for each of the eight subjects. Students can only view their own page, and they cannot edit their grades. At the bottom of the page, they can log out using the "Logout" button.

## Admin Features
The admin can manage all students and their grades on the website. The admin account is created using a script in the terminal, When selecting "Registered Students", the admin can open a student's page, edit grades for all subjects, and delete the student along with their account and grades.

After signing in, the admin will find two links: "Add a Student" and "Registered Students", as well as a "Logout" button. When selecting "Add a Student", a form will appear with fields for the student's name, national ID, and age. A "Home Page" link is also available.

After clicking "Add Student", the student's record is saved in the database and appears in the registered students list. The student is automatically registered in all eight subjects. Creating a login account for the student is a separate process using a script in the terminal.

## Project Files

### app.py
the responsibilities of the main file of the system(app.py) are defining routes like "/login", "/addstudent", and etc, verifying the login process and the user's access, and managing updating, selecting, deleting, and inserting into the database, and showing the HTML pages using templates

### schema.sql

- Defines the structure of the program's database and its four tables: students, users, subjects, and grades.
- Defines columns, their data types, and the foreign keys that connect the tables.
- Sets constraints, such as unique national IDs, an age greater than zero, and minimum and maximum grade values.
- Defines "total" as an automatically calculated sum of "quiz", "midterm", and "final". 

### seed_subjects.sql
Inserts the names of the eight subjects into the "subjects" table. It uses ON CONFLICT(name) DO NOTHING to skip subject names that already exist. 

### templates/

#### layout.html
The common structure for all the files in "templates/"

#### index.html
The main page and the available actions

#### login.html
A form for users to log in contains labels for username , and password

#### add_student.html
A form to add a new student with his/her data

#### registeredstudents.html
A list of all registered students and their links

#### student.html
The student's data, their grades, and options for displaying and editing based on the user's permissions 

### static/

#### style.css
the main style sheet for the website, and the controller of colors, fonts, buttons, and forms

#### login.css
The style sheet for the log in page

### Account Management Scripts

#### create_admin.py
The responsible script for creating the admin's account

#### create_teacher.py
The responsible script for creating a teacher's account

#### create_student.py
The responsible script for creating a student's account that already exists in the data base, and connecting it to its record, using his/her ID number as a username

#### reset_teacher_password.py
Resetting the password for an existing teacher account

### requirements.txt
A list containing all required Python libraries, in addition to their versions, in order to install them when setting up the program.

### .env.example
An example of the required environment settings, such as SECRET_KEY.

### .gitignore
A list of files and folders that will be ignored by Git, like .env, the database file, and the .venv folder.

## Installation and Setup
These instructions are for Linux or WSL on Windows

### Prerequisites

- Python 3 with pip and venv support
- Git
- SQLite 3 CL tool

### 1. Clone the Repository

```bash
git clone https://github.com/aboodabujazar06/a-schools-website.git
cd a-schools-website
```

### 2. Create and Activate a Virtual Environment

Inside the project folder, run:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

With the virtual environment activated, install the required libraries:

```bash
python3 -m pip install -r requirements.txt
```

### 4. Create the Database and Add Subjects

For a new installation, open SQLite from the project folder:

```bash
sqlite3 students.db
```

Then run these commands at the SQLite prompt:

```text
.read schema.sql
.read seed_subjects.sql
.quit
```

This creates the four database tables and adds the eight subjects.

### 5. Configure the Environment

From the project folder, generate a private secret key and save it in a new .env file:

```bash
python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))" > .env
```

The SECRET_KEY is used for Flask sessions and CSRF protection. Keep the .env file private; .env.example shows the required setting without a real key.

### 6. Create the First Admin Account

From the project folder, run:

```bash
python3 create_admin.py
```

Enter a username and password when prompted. The password will not appear while typing.

### 7. Run the Website

Start the development server:

```bash
python3 -m flask --app app run --debug
```

Open http://127.0.0.1:5000 in your browser and log in using the admin account you created.

Keep the terminal running while using the website. To stop the server, press Ctrl+C.

## Account Management

Run account management commands from the project folder with the virtual environment activated. If the server is running in the same terminal, stop it with Ctrl+C first.

### Create a Teacher Account

```bash
python3 create_teacher.py
```

Enter a username and password when prompted. The account is created with the teacher role.

The teacher must be assigned to a subject before they can view or update its grades.

### Assign a Teacher to a Subject

Open the database from the project folder:

```bash
sqlite3 students.db
```

Enable foreign key checks, then find the teacher's account ID and the subject ID:

```sql
PRAGMA foreign_keys = ON;

SELECT user_id, username
FROM users
WHERE role = 'teacher';

SELECT id, name, teacher_id
FROM subjects;
```

Use the teacher's user_id as teacher_id, and the subject's id to select the subject.

For example, if the teacher's user_id is 2 and the Mathematics subject's id is 1:

```sql
UPDATE subjects
SET teacher_id = 2
WHERE id = 1;
```

Replace these example IDs with the IDs returned by the queries above.

Check the assignment using the same subject ID:

```sql
SELECT id, name, teacher_id
FROM subjects
WHERE id = 1;
```

Exit SQLite when finished:

```text
.quit
```

### Create a Student Account

Start the website, log in as an admin, and add the student through "Add a Student" first.

Open a second terminal in the project folder and run:

```bash
source .venv/bin/activate
python3 create_student.py
```

Enter the exact national ID saved for that student, then choose a password when prompted.

The script finds the existing student record and creates a login account linked to it through users.student_id.

The student can then log in using their national ID as the username and the password you chose.

## Design Decisions

### Separating Student Records from User Accounts
Separating students from users allows adding a student before creating a login account. Teachers and admins can also have accounts without student records.

### Storing Grades in a Separate Table
Each student has a separate grade record for each subject. Using student_id and subject_id as a combined primary key prevents duplicate records for the same student and subject.

### Checking Permissions on the Server
Flask checks the user's role and permissions before allowing an action. Checking permissions on the server protects the data from unauthorized requests.

## Acknowledgements
I used ChatGPT to understand concepts, review the database and permissions, fix errors, and help write parts of the code and README, however, I was the primary engine of the project, the use of chatGPT is to get its consulting, and instructions in some parts of the code ONLY.
