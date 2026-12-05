import sqlite3

con=sqlite3.connect("students.db")
curson=con.cursor()
print("Database connected successfully!")