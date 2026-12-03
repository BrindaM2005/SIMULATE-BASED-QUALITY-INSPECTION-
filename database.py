
import sqlite3

DATABASE_NAME = "cobot_inspections.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS inspections (
            id INTEGER PRIMARY KEY,
            sample TEXT,
            shape TEXT,
            size TEXT,
            defect TEXT,
            severity TEXT,
            result TEXT,
            action TEXT,
            destination TEXT,
            time TEXT
        )
    """)

    connection.commit()
    connection.close()


def save_inspection(record):
    connection = get_connection()

    connection.execute("""
        INSERT OR REPLACE INTO inspections (
            id, sample, shape, size, defect,
            severity, result, action, destination, time
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        record.get("id"),
        record.get("sample"),
        record.get("shape"),
        record.get("size"),
        record.get("defect"),
        record.get("severity"),
        record.get("result"),
        record.get("action"),
        record.get("destination"),
        record.get("time")
    ))

    connection.commit()
    connection.close()


def get_all_inspections():
    connection = get_connection()

    rows = connection.execute("""
        SELECT * FROM inspections ORDER BY id
    """).fetchall()

    connection.close()

    return [dict(row) for row in rows]


def clear_inspections():
    connection = get_connection()

    connection.execute("DELETE FROM inspections")
    connection.commit()
    connection.close()
