"""Retrieve student scores from the REST API, calculate mean, and plot a bar chart."""
from __future__ import annotations

import sys

import matplotlib
matplotlib.use("Agg")  # Works in terminals and headless environments.
import matplotlib.pyplot as plt
import requests

API_URL = "http://127.0.0.1:8000/api/students"
OUTPUT_CHART = "student_scores.png"


def retrieve_students() -> list[dict]:
    response = requests.get(API_URL, timeout=10)
    response.raise_for_status()
    payload = response.json()

    students = payload.get("students")
    if not isinstance(students, list) or not students:
        raise ValueError("API response must contain a non-empty 'students' list")

    for student in students:
        if not isinstance(student, dict) or "name" not in student or "score" not in student:
            raise ValueError("Each student must contain 'name' and 'score'")
        score = student["score"]
        if not isinstance(score, (int, float)) or not 0 <= score <= 100:
            raise ValueError(f"Invalid score for {student['name']}: {score}")
    return students


def analyze_and_plot(students: list[dict]) -> float:
    names = [student["name"] for student in students]
    scores = [float(student["score"]) for student in students]
    average = sum(scores) / len(scores)

    plt.figure(figsize=(9, 5))
    bars = plt.bar(names, scores)
    plt.axhline(average, linestyle="--", label=f"Average: {average:.2f}")
    plt.ylim(0, 100)
    plt.xlabel("Student")
    plt.ylabel("Test score")
    plt.title("Student Test Scores")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_CHART, dpi=160)
    plt.close()

    print(f"Number of students: {len(students)}")
    print(f"Average score: {average:.2f}")
    print(f"Chart saved to: {OUTPUT_CHART}")
    return average


def main() -> int:
    try:
        students = retrieve_students()
        analyze_and_plot(students)
        return 0
    except (requests.RequestException, ValueError) as exc:
        print(f"Task 2 failed: {exc}", file=sys.stderr)
        print("Start the API first: uvicorn task2_students_api:app --reload")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
