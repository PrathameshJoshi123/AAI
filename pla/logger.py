import sqlite3
from datetime import datetime


DATABASE_NAME = "database.db"


def initialize_database():
    connection = sqlite3.connect(DATABASE_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            question TEXT,
            detected_intent TEXT,
            response_time REAL,
            response TEXT
        )
    """)

    connection.commit()
    connection.close()


def log_interaction(
    question,
    detected_intent,
    response_time,
    response
):
    connection = sqlite3.connect(DATABASE_NAME)

    cursor = connection.cursor()

    timestamp = datetime.now().isoformat()

    cursor.execute("""
        INSERT INTO interactions
        (
            timestamp,
            question,
            detected_intent,
            response_time,
            response
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        timestamp,
        question,
        detected_intent,
        response_time,
        response
    ))

    connection.commit()
    connection.close()


def get_interactions():
    connection = sqlite3.connect(DATABASE_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            timestamp,
            question,
            detected_intent,
            response_time,
            response
        FROM interactions
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    connection.close()

    return rows