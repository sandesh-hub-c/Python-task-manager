"""Task data model and persistence operations."""

from dataclasses import asdict, dataclass

from .database import get_connection

VALID_STATUSES = {"pending", "in_progress", "completed"}


@dataclass(frozen=True)
class Task:
    id: int
    title: str
    description: str
    status: str
    created_at: str

    @classmethod
    def from_row(cls, row):
        return cls(**dict(row))

    def to_dict(self):
        return asdict(self)


def list_tasks(database_path=None):
    with get_connection(database_path) as connection:
        rows = connection.execute(
            "SELECT id, title, description, status, created_at FROM tasks ORDER BY id DESC"
        ).fetchall()
    return [Task.from_row(row) for row in rows]


def get_task(task_id, database_path=None):
    with get_connection(database_path) as connection:
        row = connection.execute(
            "SELECT id, title, description, status, created_at FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()
    return Task.from_row(row) if row else None


def create_task(title, description="", status="pending", database_path=None):
    with get_connection(database_path) as connection:
        cursor = connection.execute(
            "INSERT INTO tasks (title, description, status) VALUES (?, ?, ?)",
            (title, description, status),
        )
        task_id = cursor.lastrowid
    return get_task(task_id, database_path)


def update_task(task_id, changes, database_path=None):
    if not changes:
        return get_task(task_id, database_path)
    assignments = ", ".join(f"{field} = ?" for field in changes)
    values = [*changes.values(), task_id]
    with get_connection(database_path) as connection:
        cursor = connection.execute(
            f"UPDATE tasks SET {assignments} WHERE id = ?", values
        )
        if cursor.rowcount == 0:
            return None
    return get_task(task_id, database_path)


def delete_task(task_id, database_path=None):
    with get_connection(database_path) as connection:
        cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    return cursor.rowcount > 0
