import sqlite3
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

BASE = Path(__file__).parent
DB_PATH = BASE / "students.db"

app = FastAPI(title="Student Management")


class StudentIn(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    age: int = Field(ge=10, le=80)
    course: Literal["BCA", "BBA", "MCA"]
    marks: int = Field(ge=0, le=100)


def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


@app.get("/")
def index():
    return FileResponse(BASE / "index.html")


@app.get("/api/students")
def list_students():
    con = db()
    try:
        return [dict(r) for r in con.execute("SELECT * FROM students ORDER BY id")]
    finally:
        con.close()


@app.post("/api/students", status_code=201)
def create_student(s: StudentIn):
    name = s.name.strip()
    if not name:
        raise HTTPException(422, "Name cannot be empty")
    con = db()
    try:
        dup = con.execute(
            "SELECT 1 FROM students WHERE LOWER(name)=LOWER(?) AND course=?", (name, s.course)
        ).fetchone()
        if dup:
            raise HTTPException(409, "This student already exists in that course")
        cur = con.execute(
            "INSERT INTO students (name, age, course, marks) VALUES (?,?,?,?)",
            (name, s.age, s.course, s.marks),
        )
        con.commit()
        return {"id": cur.lastrowid, **s.model_dump(), "name": name}
    finally:
        con.close()


@app.put("/api/students/{sid}")
def update_student(sid: int, s: StudentIn):
    con = db()
    try:
        cur = con.execute(
            "UPDATE students SET name=?, age=?, course=?, marks=? WHERE id=?",
            (s.name.strip(), s.age, s.course, s.marks, sid),
        )
        con.commit()
        if cur.rowcount == 0:
            raise HTTPException(404, "Student not found")
        return {"id": sid, **s.model_dump()}
    finally:
        con.close()


@app.delete("/api/students/{sid}")
def delete_student(sid: int):
    con = db()
    try:
        cur = con.execute("DELETE FROM students WHERE id=?", (sid,))
        con.commit()
        if cur.rowcount == 0:
            raise HTTPException(404, "Student not found")
        return {"deleted": sid}
    finally:
        con.close()