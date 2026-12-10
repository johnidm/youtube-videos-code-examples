from sqlalchemy import select, text
from sqlalchemy.orm import Session
 
from app.database import TenantSession, engine
from app.models import Task
 
# Bug 1: a plain Session, the "I'll just write a quick report" mistake
with Session(engine) as db:
    rows = db.scalars(select(Task)).all()
    print("plain Session  ->", [(t.tenant_id, t.title) for t in rows])
 
# Bug 2: raw SQL bypasses ORM events, even inside a TenantSession
with TenantSession("acme", bind=engine) as db:
    rows = db.execute(text("SELECT tenant_id, title FROM tasks")).all()
    print("raw SQL        ->", [tuple(r) for r in rows])
 
# Bug 3: a Core statement on the table skips ORM criteria
with TenantSession("acme", bind=engine) as db:
    rows = db.execute(select(Task.__table__)).all()
    print("Core select    ->", [(r.tenant_id, r.title) for r in rows])
 
# The safe path: ORM query inside a TenantSession
with TenantSession("acme", bind=engine) as db:
    rows = db.scalars(select(Task)).all()
    print("TenantSession  ->", [(t.tenant_id, t.title) for t in rows])
 
# Even an explicit filter for another tenant can't escape the scope
with TenantSession("acme", bind=engine) as db:
    rows = db.scalars(select(Task).where(Task.tenant_id == "globex")).all()
    print("acme asks for globex ->", rows)