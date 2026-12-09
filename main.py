
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(title="Task Manager API")


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    priority: Literal["low", "medium", "high"] = "medium"
    status: Literal["todo", "in_progress", "done"] = "todo"


class TaskUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    priority: Literal["low", "medium", "high"]
    status: Literal["todo", "in_progress", "done"]


DATABASE = Path(__file__).parent / "tasks.db"


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL UNIQUE,
            priority TEXT NOT NULL DEFAULT 'medium',
            status TEXT NOT NULL DEFAULT 'todo',
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


init_db()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):
    connection = get_db()
    created_at = datetime.now(timezone.utc).isoformat()

    try:
        cursor = connection.execute(
            """
            INSERT INTO tasks (title, priority, status, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (task.title, task.priority, task.status, created_at)
        )

        connection.commit()
        task_id = cursor.lastrowid

        new_task = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

        return dict(new_task)

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="A task with this title already exists"
        )

    finally:
        connection.close()


@app.get("/tasks")
def get_tasks(
    status: str | None = None,
    priority: str | None = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100)
):
    if status is not None and status not in ["todo", "in_progress", "done"]:
        raise HTTPException(status_code=400, detail="Invalid status")

    if priority is not None and priority not in ["low", "medium", "high"]:
        raise HTTPException(status_code=400, detail="Invalid priority")

    connection = get_db()

    try:
        conditions = []
        parameters = []

        if status:
            conditions.append("status = ?")
            parameters.append(status)

        if priority:
            conditions.append("priority = ?")
            parameters.append(priority)

        where_clause = ""

        if conditions:
            where_clause = " WHERE " + " AND ".join(conditions)

        total = connection.execute(
            "SELECT COUNT(*) FROM tasks" + where_clause,
            parameters
        ).fetchone()[0]

        offset = (page - 1) * limit

        tasks = connection.execute(
            "SELECT * FROM tasks" + where_clause
            + " ORDER BY id LIMIT ? OFFSET ?",
            parameters + [limit, offset]
        ).fetchall()

        return {
            "items": [dict(task) for task in tasks],
            "total": total,
            "page": page,
            "limit": limit
        }

    finally:
        connection.close()


@app.get("/tasks/stats")
def get_task_stats():
    connection = get_db()

    try:
        total = connection.execute(
            "SELECT COUNT(*) FROM tasks"
        ).fetchone()[0]

        completed = connection.execute(
            "SELECT COUNT(*) FROM tasks WHERE status = 'done'"
        ).fetchone()[0]

        pending = connection.execute(
            "SELECT COUNT(*) FROM tasks WHERE status = 'todo'"
        ).fetchone()[0]

        in_progress = connection.execute(
            "SELECT COUNT(*) FROM tasks WHERE status = 'in_progress'"
        ).fetchone()[0]

        return {
            "total_tasks": total,
            "completed_tasks": completed,
            "pending_tasks": pending,
            "in_progress_tasks": in_progress
        }

    finally:
        connection.close()


@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: TaskUpdate):
    connection = get_db()

    try:
        existing_task = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

        if existing_task is None:
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        connection.execute(
            """
            UPDATE tasks
            SET title = ?, priority = ?, status = ?
            WHERE id = ?
            """,
            (task.title, task.priority, task.status, task_id)
        )

        connection.commit()

        updated_task = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

        return dict(updated_task)

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="A task with this title already exists"
        )

    finally:
        connection.close()


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    connection = get_db()

    try:
        existing_task = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

        if existing_task is None:
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        connection.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )

        connection.commit()

        return {
            "message": "Task deleted successfully",
            "task_id": task_id
        }

    finally:
        connection.close()


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    connection = get_db()

    try:
        task = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

        if task is None:
            raise HTTPException(
                status_code=404,
                detail="Task not found"
            )

        return dict(task)

    finally:
        connection.close()
