# AccuKnox — AI Security Engineer New-Grad Assessment

**Candidate:** Abel Joseph Shaji  
**GitHub profile:** https://github.com/abeljosephshaji

This repository contains the three requested assignments. The Python examples are deliberately small, reproducible, and documented so that each design decision can be explained in a technical interview.

## Repository layout

```text
Assignment-1/
  task1_books_api_sqlite.py
  task2_students_api.py
  task2_student_analysis.py
  task3_csv_to_sqlite.py
  data/users.csv
  requirements.txt
  README.md
Assignment-2/
  answers.md
Assignment-3/
  project.md
```

## Run Assignment 1

Use Python 3.10+.

```bash
cd Assignment-1
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

### Task 1 — books API to SQLite

```bash
python task1_books_api_sqlite.py
```

The script requests book data from Open Library's public Subjects API, maps the response into a stable schema, creates `books.db`, inserts/updates records using the Open Library work key, and prints stored rows. Internet access is required.

### Task 2 — student scores API, average, and chart

Terminal 1:

```bash
uvicorn task2_students_api:app --reload
```

Terminal 2, from the same directory:

```bash
python task2_student_analysis.py
```

The FastAPI service exposes a small JSON REST endpoint containing a sample student-score dataset. The client retrieves it over HTTP, validates the response shape, calculates the arithmetic mean, and saves `student_scores.png`. This keeps the exercise reproducible without depending on an undocumented third-party student-data endpoint.

### Task 3 — CSV to SQLite

```bash
python task3_csv_to_sqlite.py
```

The script imports `data/users.csv` into `users.db`, validates required fields, normalizes email addresses, and uses a unique email constraint to avoid duplicate users.

## Assignment 2 and 3

Read `Assignment-2/answers.md` and `Assignment-3/project.md`.

## Notes

- Do not commit passwords, API keys, `.env` files, personal datasets, or production database files.
- The books API is an external dependency and can change; the script handles HTTP and schema errors.
- The student API is included as a local FastAPI service so the API retrieval and analysis can be reproduced.
- The student scores and CSV user records are synthetic sample data.
- Review and personalize the self-assessment ratings in Assignment 2 so they accurately reflect your independent coding ability before submission.
