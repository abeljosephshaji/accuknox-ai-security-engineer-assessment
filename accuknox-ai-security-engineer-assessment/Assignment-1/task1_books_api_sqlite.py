"""Fetch book records from Open Library, persist them in SQLite, and display them."""
from __future__ import annotations

import sqlite3
import sys
from typing import Any

import requests

API_URL = "https://openlibrary.org/subjects/science_fiction.json"
DB_PATH = "books.db"
TIMEOUT_SECONDS = 20


def fetch_books(limit: int = 20) -> list[dict[str, Any]]:
    """Fetch and normalize book records from Open Library."""
    response = requests.get(
        API_URL,
        params={"limit": limit},
        timeout=TIMEOUT_SECONDS,
        headers={"User-Agent": "AccuKnoxAssessmentDemo/1.0"},
    )
    response.raise_for_status()
    payload = response.json()

    works = payload.get("works")
    if not isinstance(works, list):
        raise ValueError("Unexpected API response: 'works' is not a list")

    books = []
    for work in works:
        if not isinstance(work, dict):
            continue
        key = work.get("key")
        title = work.get("title")
        if not key or not title:
            continue
        authors = work.get("authors") or []
        author_names = ", ".join(
            author.get("name", "Unknown") for author in authors
            if isinstance(author, dict)
        ) or "Unknown"
        books.append({
            "work_key": str(key),
            "title": str(title).strip(),
            "author": author_names,
            "publication_year": work.get("first_publish_year"),
        })
    return books


def initialize_database(connection: sqlite3.Connection) -> None:
    connection.execute("""
        CREATE TABLE IF NOT EXISTS books (
            work_key TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            publication_year INTEGER
        )
    """)
    connection.commit()


def save_books(books: list[dict[str, Any]], db_path: str = DB_PATH) -> int:
    """Insert or update records; return the number of records processed."""
    with sqlite3.connect(db_path) as connection:
        initialize_database(connection)
        connection.executemany("""
            INSERT INTO books (work_key, title, author, publication_year)
            VALUES (:work_key, :title, :author, :publication_year)
            ON CONFLICT(work_key) DO UPDATE SET
                title = excluded.title,
                author = excluded.author,
                publication_year = excluded.publication_year
        """, books)
    return len(books)


def display_books(db_path: str = DB_PATH) -> list[tuple]:
    with sqlite3.connect(db_path) as connection:
        rows = connection.execute("""
            SELECT title, author, publication_year
            FROM books
            ORDER BY title
        """).fetchall()

    print(f"\nStored books: {len(rows)}")
    for title, author, year in rows:
        print(f"- {title} | {author} | {year if year is not None else 'Unknown year'}")
    return rows


def main() -> int:
    try:
        books = fetch_books()
        if not books:
            print("The API returned no usable book records.")
            return 0
        count = save_books(books)
        print(f"Fetched and saved {count} book records to {DB_PATH}.")
        display_books()
        return 0
    except (requests.RequestException, ValueError, sqlite3.Error) as exc:
        print(f"Task 1 failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
