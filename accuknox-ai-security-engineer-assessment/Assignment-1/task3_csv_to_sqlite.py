"""Validate a CSV file and import users into SQLite."""
from __future__ import annotations

import csv
import sqlite3
import sys
from pathlib import Path

CSV_PATH = Path(__file__).parent / "data" / "users.csv"
DB_PATH = Path(__file__).parent / "users.db"


def initialize_database(connection: sqlite3.Connection) -> None:
    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE
        )
    """)


def read_users(csv_path: Path) -> list[dict[str, str]]:
    users = []
    with csv_path.open("r", newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        required = {"name", "email"}
        if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
            raise ValueError("CSV must contain 'name' and 'email' columns")

        for line_number, row in enumerate(reader, start=2):
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip().lower()
            if not name or not email or "@" not in email:
                raise ValueError(f"Invalid name/email on CSV line {line_number}")
            users.append({"name": name, "email": email})
    return users


def import_users(csv_path: Path = CSV_PATH, db_path: Path = DB_PATH) -> int:
    users = read_users(csv_path)
    with sqlite3.connect(db_path) as connection:
        initialize_database(connection)
        connection.executemany("""
            INSERT INTO users (name, email)
            VALUES (:name, :email)
            ON CONFLICT(email) DO UPDATE SET name = excluded.name
        """, users)
        count = connection.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    return count


def main() -> int:
    try:
        count = import_users()
        print(f"CSV import complete. {count} unique users are stored in {DB_PATH}.")
        return 0
    except (OSError, csv.Error, ValueError, sqlite3.Error) as exc:
        print(f"CSV import failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
