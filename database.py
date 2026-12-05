import sqlite3
from pathlib import Path

# Always the same folder as this file, no matter where you run it from
DB_PATH = Path(__file__).parent / "students.db"

SAMPLE_STUDENTS = [
    ("Priya", 21, "BCA", 92),
    ("Rahul", 22, "BBA", 85),
    ("Amit", 20, "BCA", 70),
    ("Sneha", 21, "MCA", 95),
    ("Rohan", 22, "BBA", 78),
]


def init_db() -> None:
    """Create the students table and seed it only if it is empty."""
    con = sqlite3.connect(DB_PATH)
    try:
        cur = con.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER,
                course TEXT,
                marks INTEGER
            )
        """)

        count = cur.execute("SELECT COUNT(*) FROM students").fetchone()[0]

        if count == 0:
            cur.executemany(
                "INSERT INTO students (name, age, course, marks) VALUES (?, ?, ?, ?)",
                SAMPLE_STUDENTS,
            )
            print(f"Inserted {len(SAMPLE_STUDENTS)} sample students.")
        else:
            print(f"Table already has {count} students. Nothing inserted.")

        con.commit()
    finally:
        con.close()


def show_all() -> None:
    con = sqlite3.connect(DB_PATH)
    try:
        for row in con.execute("SELECT * FROM students"):
            print(row)
    finally:
        con.close()


if __name__ == "__main__":
    print(f"Using database: {DB_PATH}")
    init_db()
    show_all()