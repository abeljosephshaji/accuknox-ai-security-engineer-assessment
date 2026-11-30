"""Small local REST API serving synthetic student test scores."""
from fastapi import FastAPI

app = FastAPI(
    title="Student Scores API",
    description="Assessment demo API serving synthetic student score data.",
    version="1.0.0",
)

STUDENTS = [
    {"student_id": 1, "name": "Asha", "score": 88},
    {"student_id": 2, "name": "Rahul", "score": 76},
    {"student_id": 3, "name": "Meera", "score": 93},
    {"student_id": 4, "name": "Arjun", "score": 81},
    {"student_id": 5, "name": "Diya", "score": 69},
]


@app.get("/api/students")
def get_students():
    return {"count": len(STUDENTS), "students": STUDENTS}


@app.get("/health")
def health():
    return {"status": "ok"}
