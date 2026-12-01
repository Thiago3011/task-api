from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Task API")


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


tasks: list[Task] = []
next_task_id = 1


@app.get("/")
def home():
    return {"message": "Task API is running!"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/tasks", response_model=list[Task])
def list_tasks(completed: bool | None = None):
    if completed is None:
        return tasks

    return [task for task in tasks if task.completed == completed]


@app.post("/tasks", response_model=Task)
def create_task(task: TaskCreate):
    global next_task_id

    new_task = Task(id=next_task_id, **task.model_dump())
    tasks.append(new_task)
    next_task_id += 1

    return new_task


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    for task in tasks:
        if task.id == task_id:
            return task

    raise HTTPException(status_code=404, detail="Task not found")


@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task_data: TaskCreate):
    for index, task in enumerate(tasks):
        if task.id == task_id:
            updated_task = Task(id=task_id, **task_data.model_dump(), completed=task.completed)
            tasks[index] = updated_task
            return updated_task

    raise HTTPException(status_code=404, detail="Task not found")


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    for index, task in enumerate(tasks):
        if task.id == task_id:
            tasks.pop(index)
            return

    raise HTTPException(status_code=404, detail="Task not found")


@app.patch("/tasks/{task_id}/completion", response_model=Task)
def update_task_completion(task_id: int, completion: TaskCompletion):
    for index, task in enumerate(tasks):
        if task.id == task_id:
            updated_task = task.model_copy(update={"completed": completion.completed})
            tasks[index] = updated_task
            return updated_task

    raise HTTPException(status_code=404, detail="Task not found")
