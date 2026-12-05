import sqlite3


students = [
    ("Priya", 21, "BCA", 92),
    ("Rahul", 22, "BBA", 85),
    ("Amit", 20, "BCA", 70),
    ("Sneha", 21, "MCA", 95),
    ("Rohan", 22, "BBA", 78)
]
con=sqlite3.connect("students.db")
cursor=con.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER,
    course TEXT,
    marks INTEGER
)
""")

cursor.executemany("""
INSERT INTO students (name, age, course, marks)
VALUES (?, ?, ?, ?)
""", students)

print("Student records inserted successfully!")
con.commit()

cursor.execute("SELECT * FROM students")

records = cursor.fetchall()

for student in records:
    print(student)
    
con.close()