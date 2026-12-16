import sqlite3

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

from database import get_connection, initialize_database

app = FastAPI(title="Task API")

initialize_database()


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)

    @field_validator("title", mode="before")
    @classmethod
    def clean_title(cls, value):
        if isinstance(value, str):
            value = value.strip()
            if not value:
                raise ValueError("Title cannot be empty or contain only spaces")
        return value

    @field_validator("description", mode="before")
    @classmethod
    def clean_description(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value


class TaskCompletion(BaseModel):
    completed: bool


class Task(BaseModel):
    id: int
    title: str
    description: str | None = None
    completed: bool = False
    created_at: str


class TaskStatistics(BaseModel):
    total: int
    completed: int
    pending: int


def convert_task(row):
    return Task(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"]),
        created_at=row["created_at"],
    )


@app.get("/")
def home():
    return {"message": "Task API is running!"}


@app.get("/health")
def health_check():
    try:
        with get_connection() as connection:
            connection.execute("SELECT 1").fetchone()
    except sqlite3.Error:
        raise HTTPException(status_code=503, detail="Database unavailable")

    return {"status": "ok", "database": "connected"}


@app.get("/tasks", response_model=list[Task])
def list_tasks(
    completed: bool | None = None,
    search: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    query = "SELECT * FROM tasks"
    conditions = []
    parameters = []

    if completed is not None:
        conditions.append("completed = ?")
        parameters.append(int(completed))

    if search is not None:
        search = search.strip()
        if search:
            conditions.append("title LIKE ?")
            parameters.append(f"%{search}%")

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY id ASC LIMIT ? OFFSET ?"
    parameters.extend([limit, offset])

    with get_connection() as connection:
        rows = connection.execute(query, parameters).fetchall()

    return [convert_task(row) for row in rows]


@app.get("/tasks/stats", response_model=TaskStatistics)
def task_statistics():
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                COUNT(*) AS total,
                SUM(completed = 1) AS completed,
                SUM(completed = 0) AS pending
            FROM tasks
            """
        ).fetchone()

    return {
        "total": row["total"],
        "completed": row["completed"] or 0,
        "pending": row["pending"] or 0,
    }


@app.post("/tasks", response_model=Task)
def create_task(task: TaskCreate):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO tasks (title, description, created_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            """,
            (task.title, task.description),
        )
        row = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

    return convert_task(row)


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return convert_task(row)


@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task_data: TaskCreate):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE tasks
            SET title = ?, description = ?
            WHERE id = ?
            """,
            (task_data.title, task_data.description, task_id),
        )
        row = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")

    return convert_task(row)


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,),
        )

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")


@app.patch("/tasks/{task_id}/completion", response_model=Task)
def update_task_completion(task_id: int, completion: TaskCompletion):
    with get_connection() as connection:
        cursor = connection.execute(
            "UPDATE tasks SET completed = ? WHERE id = ?",
            (int(completion.completed), task_id),
        )
        row = connection.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")

    return convert_task(row)
