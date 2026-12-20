"""SQLite database helpers for Spendly."""

import os
import sqlite3
from datetime import date

from werkzeug.security import generate_password_hash

# Project root, so the path does not depend on the current working directory.
# The filename matches the entry already listed in .gitignore.
DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "expense_tracker.db",
)


def get_db():
    """Return a SQLite connection with Row access and foreign keys enabled."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    """Create the users and expenses tables if they do not exist."""
    connection = get_db()
    try:
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    name          TEXT NOT NULL,
                    email         TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at    TEXT DEFAULT (datetime('now'))
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS expenses (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id     INTEGER NOT NULL,
                    amount      REAL NOT NULL,
                    category    TEXT NOT NULL,
                    date        TEXT NOT NULL,
                    description TEXT,
                    created_at  TEXT DEFAULT (datetime('now')),
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
                """
            )
    finally:
        connection.close()


def seed_db():
    """Insert a demo user and 8 sample expenses, unless users already exist."""
    connection = get_db()
    try:
        if connection.execute("SELECT 1 FROM users LIMIT 1").fetchone():
            return

        # (amount, category, description); one expense per category plus an
        # extra Food entry makes 8 across all seven categories.
        samples = [
            (320.50, "Food", "Weekly groceries"),
            (85.00, "Transport", "Metro card recharge"),
            (1450.00, "Bills", "Electricity bill"),
            (600.00, "Health", "Pharmacy"),
            (499.00, "Entertainment", "Movie night"),
            (1899.00, "Shopping", "New headphones"),
            (150.00, "Other", "Gift wrapping and cards"),
            (240.75, "Food", "Dinner with friends"),
        ]

        # Spread dates from the 1st up to today, never into the future.
        today = date.today()
        last = len(samples) - 1

        # The connection context manager commits on success and rolls back
        # if any statement raises; the exception is not suppressed.
        with connection:
            cursor = connection.execute(
                "INSERT INTO users (name, email, password_hash) "
                "VALUES (?, ?, ?)",
                (
                    "Demo User",
                    "demo@spendly.com",
                    generate_password_hash("demo123"),
                ),
            )
            user_id = cursor.lastrowid

            for index, (amount, category, description) in enumerate(samples):
                day = 1 + (today.day - 1) * index // last
                expense_date = today.replace(day=day).isoformat()
                connection.execute(
                    "INSERT INTO expenses "
                    "(user_id, amount, category, date, description) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (user_id, amount, category, expense_date, description),
                )
    finally:
        connection.close()
