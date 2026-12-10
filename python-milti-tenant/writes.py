from sqlalchemy import insert, select, update
 
from app.database import TenantSession, engine
from app.models import Task
 
# A bulk UPDATE with no WHERE: scoped to acme's rows only
with TenantSession("acme", bind=engine) as db:
    result = db.execute(update(Task).values(done=True))
    print("acme bulk update touched", result.rowcount, "rows")
    db.rollback()
 
# Trying to move a row to another tenant
with TenantSession("acme", bind=engine) as db:
    task = db.scalars(select(Task)).first()
    task.tenant_id = "globex"
    try:
        db.commit()
    except PermissionError as exc:
        print("blocked:", exc)
 
# ORM bulk insert with an explicit tenant_id is rejected
with TenantSession("acme", bind=engine) as db:
    try:
        db.execute(insert(Task).values(title="planted", category="bug", tenant_id="globex"))
    except PermissionError as exc:
        print("blocked insert:", exc)