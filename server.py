import sqlite3
from mcp.server import MCPServer

mcp=MCPServer("Student Database Assistance")# mcp server created

#tools

@mcp.tool()
def get_all_students()->str:
    con=sqlite3.connect("students.db")
    cursor=con.cursor()
    cursor.execute("SELECT * FROM students")

    students = cursor.fetchall()

    con.close()

    return str(students)

@mcp.tool()
def search_student(name:str)->str:
    con=sqlite3.connect("students.db")
    cursor=con.cursor()
    cursor.execute(
        "SELECT * FROM students WHERE name = ?",
        (name,)
    )

    student = cursor.fetchone()

    con.close()

    if student:
        return str(student)
    else:
        return "Student not found"

@mcp.tool()
def get_top_student()->str:
    con=sqlite3.connect("student.db")
    cursor=con.cursor()
    cursor.execute("""
        SELECT * FROM students
        ORDER BY marks DESC
        LIMIT 1
    """)

    student = cursor.fetchone()

    con.close()

    return str(student)

@mcp.tool()
def add_student(name: str, age: int, course: str, marks: int) -> str:
    """Add a new student to the database."""

    if age <= 0:
        return "Age must be greater than zero"

    if marks < 0 or marks > 100:
        return "Marks must be between 0 and 100"

    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO students (name, age, course, marks)
        VALUES (?, ?, ?, ?)
    """, (name, age, course, marks))

    conn.commit()
    conn.close()

    return f"Student {name} added successfully!"


if __name__ == "__main__":
    mcp.run()