import sqlite3
from pathlib import Path

from mcp.server import MCPServer

DB_PATH = Path(__file__).parent / "students.db"
VALID_COURSES = {"BCA", "BBA", "MCA"}

mcp = MCPServer("Student Database Assistance")


# ---------- helpers (not exposed as tools) ----------
def _rows(sql: str, params: tuple = ()) -> list[dict]:
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute(sql, params).fetchall()]
    finally:
        con.close()


def _grade(marks: int) -> str:
    if marks >= 90:
        return "A+"
    if marks >= 80:
        return "A"
    if marks >= 70:
        return "B"
    if marks >= 60:
        return "C"
    return "D"


# ---------- read tools ----------
@mcp.tool()
def get_all_students() -> list[dict]:
    """Return all students with id, name, age, course and marks."""
    return _rows("SELECT * FROM students ORDER BY id")


@mcp.tool()
def search_student(name: str) -> list[dict]:
    """Find students whose name contains the given text (case-insensitive)."""
    return _rows("SELECT * FROM students WHERE name LIKE ?", (f"%{name.strip()}%",))


@mcp.tool()
def get_students_by_course(course: str) -> list[dict] | str:
    """List all students in a course, best marks first. Valid courses: BCA, BBA, MCA."""
    course = course.strip().upper()
    if course not in VALID_COURSES:
        return f"Invalid course. Choose from: {', '.join(sorted(VALID_COURSES))}"
    return _rows("SELECT * FROM students WHERE course = ? ORDER BY marks DESC", (course,))


@mcp.tool()
def get_top_student() -> dict | str:
    """Return the single student with the highest marks."""
    rows = _rows("SELECT * FROM students ORDER BY marks DESC LIMIT 1")
    return rows[0] if rows else "No students in the database"


@mcp.tool()
def get_top_students(limit: int = 3) -> list[dict]:
    """Return the top N students by marks (default 3, maximum 20)."""
    limit = max(1, min(limit, 20))
    return _rows("SELECT * FROM students ORDER BY marks DESC LIMIT ?", (limit,))


@mcp.tool()
def get_class_statistics() -> dict:
    """Overall and per-course statistics: student count, average, highest and lowest marks."""
    overall = _rows(
        "SELECT COUNT(*) AS students, ROUND(AVG(marks), 1) AS average, "
        "MAX(marks) AS highest, MIN(marks) AS lowest FROM students"
    )[0]
    by_course = _rows(
        "SELECT course, COUNT(*) AS students, ROUND(AVG(marks), 1) AS average, "
        "MAX(marks) AS highest, MIN(marks) AS lowest "
        "FROM students GROUP BY course ORDER BY average DESC"
    )
    return {"overall": overall, "by_course": by_course}


@mcp.tool()
def get_grade_distribution() -> dict:
    """Count of students per grade (A+ is 90+, A 80-89, B 70-79, C 60-69, D below 60)."""
    dist = {"A+": 0, "A": 0, "B": 0, "C": 0, "D": 0}
    for r in _rows("SELECT marks FROM students"):
        dist[_grade(r["marks"])] += 1
    return dist


# ---------- write tools ----------
@mcp.tool()
def add_student(name: str, age: int, course: str, marks: int) -> str:
    """Add a new student. Course must be BCA, BBA or MCA; marks 0-100; age 10-80."""
    name, course = name.strip(), course.strip().upper()
    if not name:
        return "Name cannot be empty"
    if course not in VALID_COURSES:
        return f"Invalid course. Choose from: {', '.join(sorted(VALID_COURSES))}"
    if age < 10 or age > 80:
        return "Age must be between 10 and 80"
    if marks < 0 or marks > 100:
        return "Marks must be between 0 and 100"

    con = sqlite3.connect(DB_PATH)
    try:
        exists = con.execute(
            "SELECT 1 FROM students WHERE LOWER(name) = LOWER(?) AND course = ?",
            (name, course),
        ).fetchone()
        if exists:
            return f"{name} already exists in {course}"
        con.execute(
            "INSERT INTO students (name, age, course, marks) VALUES (?, ?, ?, ?)",
            (name, age, course, marks),
        )
        con.commit()
        return f"Student {name} added successfully!"
    finally:
        con.close()


@mcp.tool()
def update_marks(student_id: int, marks: int) -> str:
    """Update a student's marks (0-100) using their ID."""
    if marks < 0 or marks > 100:
        return "Marks must be between 0 and 100"
    con = sqlite3.connect(DB_PATH)
    try:
        cur = con.execute("UPDATE students SET marks = ? WHERE id = ?", (marks, student_id))
        con.commit()
        if cur.rowcount == 0:
            return f"No student found with ID {student_id}"
        return f"Updated marks for student {student_id} to {marks}"
    finally:
        con.close()


@mcp.tool()
def delete_student(student_id: int) -> str:
    """Permanently delete a student by ID. Always confirm with the user first."""
    con = sqlite3.connect(DB_PATH)
    try:
        row = con.execute(
            "SELECT name, course FROM students WHERE id = ?", (student_id,)
        ).fetchone()
        if not row:
            return f"No student found with ID {student_id}"
        con.execute("DELETE FROM students WHERE id = ?", (student_id,))
        con.commit()
        return f"Deleted {row[0]} ({row[1]}), ID {student_id}"
    finally:
        con.close()


if __name__ == "__main__":
    mcp.run()