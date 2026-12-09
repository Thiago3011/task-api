import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent / "tasks.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_tasks_completed ON tasks(completed)"
        )

        columns = connection.execute("PRAGMA table_info(tasks)").fetchall()
        column_names = [column["name"] for column in columns]

        if "created_at" not in column_names:
            connection.execute(
                "ALTER TABLE tasks ADD COLUMN created_at TEXT"
            )
            connection.execute(
                "UPDATE tasks SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL"
            )
