from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from database import get_connection, initialize_database

app = FastAPI(title="Task API")

initialize_database()


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)


class TaskCompletion(BaseModel):
    completed: bool


class Task(BaseModel):
    id: int
    title: str
    description: str | None = None
    completed: bool = False


def convert_task(row):
    return Task(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"]),
    )


@app.get("/")
def home():
    return {"message": "Task API is running!"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/tasks", response_model=list[Task])
def list_tasks(completed: bool | None = None, search: str | None = None):
    with get_connection() as connection:
        if completed is None and search is None:
            rows = connection.execute(
                "SELECT * FROM tasks ORDER BY id ASC"
            ).fetchall()
        elif completed is None:
            rows = connection.execute(
                "SELECT * FROM tasks WHERE title LIKE ? ORDER BY id ASC",
                (f"%{search}%",),
            ).fetchall()
        elif search is None:
            rows = connection.execute(
                "SELECT * FROM tasks WHERE completed = ? ORDER BY id ASC",
                (int(completed),),
            ).fetchall()
        else:
            rows = connection.execute(
                """
                SELECT * FROM tasks
                WHERE completed = ? AND title LIKE ?
                ORDER BY id ASC
                """,
                (int(completed), f"%{search}%"),
            ).fetchall()

    return [convert_task(row) for row in rows]


@app.post("/tasks", response_model=Task)
def create_task(task: TaskCreate):
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO tasks (title, description) VALUES (?, ?)",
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
