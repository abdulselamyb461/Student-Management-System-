
import sqlite3
from pathlib import Path

# Database file location
DB_PATH = Path(__file__).resolve().parent / "students.db"


def connect_db():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Create database tables
def create_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            department TEXT NOT NULL,
            phone TEXT
        )
    """)
    # Add photo column if it does not already exist
    cursor.execute("PRAGMA table_info(students)")
    columns = [column[1] for column in cursor.fetchall()]

    if "photo" not in columns:
        cursor.execute(
            "ALTER TABLE students ADD COLUMN photo TEXT"
        )
    # Store each student's course results separately
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_courses (
            result_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            course_code TEXT NOT NULL,
            course_name TEXT NOT NULL,
            score REAL NOT NULL CHECK(score >= 0 AND score <= 100),
            grade TEXT NOT NULL,
            status TEXT NOT NULL,
            credit_hours INTEGER NOT NULL CHECK(credit_hours > 0),
            semester TEXT NOT NULL,
            FOREIGN KEY(student_id)
                REFERENCES students(student_id)
                ON DELETE CASCADE,
            UNIQUE(student_id, course_code, semester)
        )
    """)

    conn.commit()
    conn.close()

def add_student(student):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO students
            (student_id, name, age, department, phone, photo)
            VALUES (?, ?, ?, ?, ?, ?)
        """, student)
        conn.commit()
    finally:
        conn.close()
# Get all students
def get_students():
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students ORDER BY name")
        return cursor.fetchall()
    finally:
        conn.close()


# Search students
def search_students(keyword):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM students
            WHERE student_id LIKE ?
            OR name LIKE ?
            OR department LIKE ?
        """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))
        return cursor.fetchall()
    finally:
        conn.close()


# Update student information
def update_student(student_id, student):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE students
            SET name = ?, age = ?, department = ?, phone = ?, photo = ?
            WHERE student_id = ?
        """, (*student, student_id))
        conn.commit()
    finally:
        conn.close()


# Delete a student
def delete_student(student_id):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM students WHERE student_id = ?",
            (student_id,)
        )
        conn.commit()
    finally:
        conn.close()


# Count total students
def count_students():
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM students")
        return cursor.fetchone()[0]
    finally:
        conn.close()


# Count departments
def count_departments():
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COUNT(DISTINCT department) FROM students"
        )
        return cursor.fetchone()[0]
    finally:
        conn.close()


# Calculate grade automatically
def calculate_grade(score):
    if score >= 90:
        return "A+"
    elif score >= 80:
        return "A"
    elif score >= 70:
        return "B"
    elif score >= 60:
        return "C"
    elif score >= 50:
        return "D"
    return "F"


# Calculate pass/fail automatically
def calculate_status(score):
    return "Pass" if score >= 50 else "Fail"


# Add a course result
def add_course_result(result):
    student_id, code, name, score, credits, semester = result

    grade = calculate_grade(score)
    status = calculate_status(score)

    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO student_courses
            (student_id, course_code, course_name, score,
             grade, status, credit_hours, semester)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            student_id, code, name, score,
            grade, status, credits, semester
        ))
        conn.commit()
    finally:
        conn.close()


# Get course results
def get_course_results(student_id=None):
    conn = connect_db()
    try:
        cursor = conn.cursor()

        if student_id:
            cursor.execute("""
                SELECT result_id, student_id, course_code,
                       course_name, score, grade, status,
                       credit_hours, semester
                FROM student_courses
                WHERE student_id = ?
                ORDER BY semester, course_name
            """, (student_id,))
        else:
            cursor.execute("""
                SELECT result_id, student_id, course_code,
                       course_name, score, grade, status,
                       credit_hours, semester
                FROM student_courses
                ORDER BY student_id, semester, course_name
            """)

        return cursor.fetchall()
    finally:
        conn.close()


# Update a course result
def update_course_result(result_id, result):
    student_id, code, name, score, credits, semester = result

    grade = calculate_grade(score)
    status = calculate_status(score)

    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE student_courses
            SET student_id = ?, course_code = ?, course_name = ?,
                score = ?, grade = ?, status = ?,
                credit_hours = ?, semester = ?
            WHERE result_id = ?
        """, (
            student_id, code, name, score,
            grade, status, credits, semester, result_id
        ))
        conn.commit()
    finally:
        conn.close()


# Delete a course result
def delete_course_result(result_id):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM student_courses WHERE result_id = ?",
            (result_id,)
        )
        conn.commit()
    finally:
        conn.close()


# Count courses
def count_courses():
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM student_courses")
        return cursor.fetchone()[0]
    finally:
        conn.close()


# Calculate average score
def get_average_score():
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT AVG(score) FROM student_courses")
        result = cursor.fetchone()[0]
        return round(result, 2) if result is not None else 0
    finally:
        conn.close()


# Create tables automatically
create_table()
