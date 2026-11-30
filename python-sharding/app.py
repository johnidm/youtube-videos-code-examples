# app.py
import os, uuid
from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel
from shards import ShardRouter

app = FastAPI(title="Sharded To-Do API")
# Don't change NUM_SHARDS once data exists: there is no migration (see Step 6).
router = ShardRouter(os.getenv("SHARD_DIR", "data"), int(os.getenv("NUM_SHARDS", "4")))


class TodoIn(BaseModel):
    title: str
    done: bool = False


class TodoPatch(BaseModel):
    title: str | None = None
    done: bool | None = None


class CurrentUser(BaseModel):
    id: str
    shard: int


def current_user(x_user: Annotated[str | None, Header()] = None) -> CurrentUser:
    # In a real app this comes from a validated token; here it's the X-User header.
    if not x_user:
        raise HTTPException(401, "Missing X-User header")
    return CurrentUser(id=x_user, shard=router.shard_for(x_user))


User = Annotated[CurrentUser, Depends(current_user)]


def to_dict(row, shard: int) -> dict:
    return {**dict(row), "done": bool(row["done"]), "shard": shard}


def fetch(user: CurrentUser, todo_id: str) -> dict:
    with router.connect(user.shard) as conn:
        row = conn.execute(
            "SELECT * FROM todos WHERE id = ? AND user_id = ?", (todo_id, user.id)
        ).fetchone()
    if row is None:
        raise HTTPException(404, "To-do not found")
    return to_dict(row, user.shard)


@app.post("/todos", status_code=201)
def create_todo(todo: TodoIn, user: User):
    todo_id = str(uuid.uuid4())
    with router.connect(user.shard) as conn:
        conn.execute(
            "INSERT INTO todos (id, user_id, title, done) VALUES (?, ?, ?, ?)",
            (todo_id, user.id, todo.title, int(todo.done)),
        )
    return fetch(user, todo_id)


@app.get("/todos")
def list_todos(user: User, done: bool | None = None):
    sql, params = "SELECT * FROM todos WHERE user_id = ?", [user.id]
    if done is not None:
        sql += " AND done = ?"
        params.append(int(done))
    with router.connect(user.shard) as conn:
        rows = conn.execute(sql + " ORDER BY rowid", params).fetchall()
    return [to_dict(r, user.shard) for r in rows]


@app.get("/todos/{todo_id}")
def get_todo(todo_id: str, user: User):
    return fetch(user, todo_id)


@app.put("/todos/{todo_id}")
def replace_todo(todo_id: str, todo: TodoIn, user: User):
    with router.connect(user.shard) as conn:
        conn.execute(
            "UPDATE todos SET title = ?, done = ? WHERE id = ? AND user_id = ?",
            (todo.title, int(todo.done), todo_id, user.id),
        )
    return fetch(user, todo_id)


@app.patch("/todos/{todo_id}")
def update_todo(todo_id: str, patch: TodoPatch, user: User):
    # exclude_none: an explicit null means "leave this field unchanged",
    # instead of writing NULL into a NOT NULL column (which would be a 500).
    changes = patch.model_dump(exclude_unset=True, exclude_none=True)
    if changes:
        cols = ", ".join(
            f"{c} = ?" for c in changes
        )  # keys come from the Pydantic model
        with router.connect(user.shard) as conn:
            conn.execute(
                f"UPDATE todos SET {cols} WHERE id = ? AND user_id = ?",
                (*changes.values(), todo_id, user.id),
            )
    return fetch(user, todo_id)


@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: str, user: User):
    with router.connect(user.shard) as conn:
        conn.execute(
            "DELETE FROM todos WHERE id = ? AND user_id = ?", (todo_id, user.id)
        )


@app.get("/admin/stats")
def stats():
    # Scatter-gather: no shard key, so ask every shard and merge.
    result = {}
    for i in range(len(router.paths)):
        with router.connect(i) as conn:
            users, todos = conn.execute(
                "SELECT COUNT(DISTINCT user_id), COUNT(*) FROM todos"
            ).fetchone()
        result[f"shard_{i}"] = {"users": users, "todos": todos}
    return result
