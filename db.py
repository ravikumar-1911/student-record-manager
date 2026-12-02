import csv
import sqlite3
from contextlib import closing
from pathlib import Path

from student import Student

DB_FILE = "students.db"

SORT_OPTIONS = {
    "roll": "roll_no",
    "name": "LOWER(name)",
    "marks": "marks DESC",
    "course": "LOWER(course), roll_no",
}


def _open_db(db_path: str = DB_FILE) -> sqlite3.Connection:
    if db_path != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str = DB_FILE) -> None:
    with closing(_open_db(db_path)) as conn:
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS students (
                    roll_no TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    course TEXT NOT NULL,
                    marks REAL NOT NULL,
                    email TEXT DEFAULT ''
                )
                """
            )


def _to_student(row: sqlite3.Row) -> Student:
    return Student(
        roll_no=row["roll_no"],
        name=row["name"],
        age=row["age"],
        course=row["course"],
        marks=row["marks"],
        email=row["email"] or "",
    )


def add_student(student: Student, db_path: str = DB_FILE) -> None:
    with closing(_open_db(db_path)) as conn:
        try:
            with conn:
                conn.execute(
                    "INSERT INTO students (roll_no, name, age, course, marks, email) VALUES (?, ?, ?, ?, ?, ?)",
                    (student.roll_no, student.name, student.age, student.course, student.marks, student.email),
                )
        except sqlite3.IntegrityError:
            raise ValueError(f"Roll number {student.roll_no} already exists.")


def get_student(roll_no: str, db_path: str = DB_FILE) -> Student | None:
    roll = roll_no.strip().upper()
    with closing(_open_db(db_path)) as conn:
        row = conn.execute("SELECT * FROM students WHERE roll_no = ?", (roll,)).fetchone()
        return _to_student(row) if row else None


def get_all_students(sort_by: str = "roll", db_path: str = DB_FILE) -> list[Student]:
    order_by = SORT_OPTIONS.get(sort_by)
    if not order_by:
        raise ValueError(f"Unknown sort option '{sort_by}'. Use: {', '.join(SORT_OPTIONS)}")

    with closing(_open_db(db_path)) as conn:
        rows = conn.execute(f"SELECT * FROM students ORDER BY {order_by}").fetchall()
        return [_to_student(r) for r in rows]


def search_students(keyword: str, db_path: str = DB_FILE) -> list[Student]:
    q = f"%{keyword.strip()}%"
    with closing(_open_db(db_path)) as conn:
        rows = conn.execute(
            """
            SELECT * FROM students
            WHERE roll_no LIKE ? COLLATE NOCASE
               OR name LIKE ? COLLATE NOCASE
               OR course LIKE ? COLLATE NOCASE
            ORDER BY roll_no
            """,
            (q, q, q),
        ).fetchall()
        return [_to_student(r) for r in rows]


def update_student(student: Student, db_path: str = DB_FILE) -> bool:
    with closing(_open_db(db_path)) as conn:
        with conn:
            cur = conn.execute(
                """
                UPDATE students
                SET name = ?, age = ?, course = ?, marks = ?, email = ?
                WHERE roll_no = ?
                """,
                (student.name, student.age, student.course, student.marks, student.email, student.roll_no),
            )
            return cur.rowcount > 0


def delete_student(roll_no: str, db_path: str = DB_FILE) -> bool:
    roll = roll_no.strip().upper()
    with closing(_open_db(db_path)) as conn:
        with conn:
            cur = conn.execute("DELETE FROM students WHERE roll_no = ?", (roll,))
            return cur.rowcount > 0


def get_stats(db_path: str = DB_FILE) -> dict | None:
    with closing(_open_db(db_path)) as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS total, AVG(marks) AS avg, MAX(marks) AS high, MIN(marks) AS low FROM students"
        ).fetchone()
        if row["total"] == 0:
            return None

        top_rows = conn.execute(
            "SELECT * FROM students WHERE marks = ? ORDER BY roll_no",
            (row["high"],),
        ).fetchall()

        return {
            "total": row["total"],
            "average": round(row["avg"], 2),
            "highest": round(row["high"], 2),
            "lowest": round(row["low"], 2),
            "toppers": [_to_student(r) for r in top_rows],
        }


def export_to_csv(filename: str, db_path: str = DB_FILE) -> int:
    students = get_all_students(sort_by="roll", db_path=db_path)
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Roll No", "Name", "Age", "Course", "Marks", "Grade", "Email"])
        for s in students:
            writer.writerow([s.roll_no, s.name, s.age, s.course, s.marks, s.grade, s.email])
    return len(students)


def add_sample_data(db_path: str = DB_FILE) -> int:
    sample_list = [
        Student("CS101", "Aarav Sharma", 20, "Computer Science", 91.5, "aarav.sharma@college.edu"),
        Student("CS102", "Priya Nair", 21, "Computer Science", 86.0, "priya.nair@college.edu"),
        Student("EC201", "Rohan Verma", 20, "Electronics", 74.5, "rohan.v@college.edu"),
        Student("ME301", "Ananya Iyer", 22, "Mechanical", 88.0, "ananya@college.edu"),
        Student("CS103", "Kabir Patel", 19, "Computer Science", 62.0, "kabir.p@college.edu"),
    ]
    added = 0
    for s in sample_list:
        try:
            add_student(s, db_path)
            added += 1
        except ValueError:
            pass
    return added
