from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import APIKeyHeader
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session
 
from app.database import get_tenant_session
from app.models import Category, Task
from app.tenant_context import get_current_tenant
 
# Only documents the header in /docs; the middleware does the real check
tenant_header = APIKeyHeader(name="X-Tenant-ID", auto_error=False)
router = APIRouter(prefix="/tasks", dependencies=[Depends(tenant_header)])
 
 
class TaskIn(BaseModel):
    title: str
    category: str
 
 
def to_dict(t: Task) -> dict:
    return {"id": t.id, "title": t.title, "category": t.category, "done": t.done}
 
 
@router.post("", status_code=201)
def create_task(body: TaskIn, db: Session = Depends(get_tenant_session)):
    if db.get(Category, body.category) is None:  # global table, not filtered
        raise HTTPException(422, f"Unknown category '{body.category}'")
    task = Task(title=body.title, category=body.category)  # no tenant_id here!
    db.add(task)
    db.commit()
    return to_dict(task)
 
 
@router.get("")
def list_tasks(
    db: Session = Depends(get_tenant_session),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    stmt = select(Task).order_by(Task.id).limit(limit).offset(offset)  # no WHERE tenant_id here!
    tasks = db.scalars(stmt)
    return {"tenant": get_current_tenant(), "tasks": [to_dict(t) for t in tasks]}
 
 
@router.get("/{task_id}")
def get_task(task_id: int, db: Session = Depends(get_tenant_session)):
    task = db.scalars(select(Task).where(Task.id == task_id)).first()
    if task is None:
        raise HTTPException(404, "Task not found")
    return to_dict(task)
 
 
@router.patch("/{task_id}/done")
def complete_task(task_id: int, db: Session = Depends(get_tenant_session)):
    task = db.scalars(select(Task).where(Task.id == task_id)).first()
    if task is None:
        raise HTTPException(404, "Task not found")
    task.done = True
    db.commit()
    return to_dict(task)