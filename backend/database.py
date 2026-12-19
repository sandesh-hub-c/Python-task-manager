"""SQLite connection and schema management."""

import os
import sqlite3
from pathlib import Path


DEFAULT_DATABASE = Path(__file__).with_name("tasks.db")


def get_connection(database_path=None):
    """Open a row-aware SQLite connection for the configured database."""
    path = database_path or os.environ.get("TASK_MANAGER_DB", DEFAULT_DATABASE)
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(path))
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db(database_path=None):
    """Create the tasks table when it does not already exist."""
    with get_connection(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending', 'in_progress', 'completed')),
                created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%S', 'now'))
            )
            """
        )
