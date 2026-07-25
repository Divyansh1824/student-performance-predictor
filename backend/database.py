"""
database.py
-----------
Handles all SQLite database setup and access for the app.
Two tables:
    users        - stores registered users (id, username, password_hash)
    predictions  - stores every prediction made, linked to a user
"""

import sqlite3
import os
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(__file__), "students.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def db_cursor():
    conn = get_connection()
    try:
        cur = conn.cursor()
        yield cur
        conn.commit()
    finally:
        conn.close()


def init_db():
    """Create tables if they don't already exist."""
    with db_cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                study_hours REAL NOT NULL,
                attendance_pct REAL NOT NULL,
                previous_score REAL NOT NULL,
                predicted_score REAL NOT NULL,
                performance_label TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)


# ---------- User helpers ----------

def create_user(username: str, password_hash: str):
    with db_cursor() as cur:
        cur.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash),
        )
        return cur.lastrowid


def get_user_by_username(username: str):
    with db_cursor() as cur:
        cur.execute("SELECT * FROM users WHERE username = ?", (username,))
        return cur.fetchone()


def get_user_by_id(user_id: int):
    with db_cursor() as cur:
        cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        return cur.fetchone()


# ---------- Prediction helpers ----------

def save_prediction(user_id, study_hours, attendance_pct, previous_score,
                     predicted_score, performance_label):
    with db_cursor() as cur:
        cur.execute("""
            INSERT INTO predictions
                (user_id, study_hours, attendance_pct, previous_score,
                 predicted_score, performance_label)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, study_hours, attendance_pct, previous_score,
              predicted_score, performance_label))
        return cur.lastrowid


def get_predictions_for_user(user_id: int):
    with db_cursor() as cur:
        cur.execute("""
            SELECT id, study_hours, attendance_pct, previous_score,
                   predicted_score, performance_label, created_at
            FROM predictions
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (user_id,))
        return [dict(row) for row in cur.fetchall()]
