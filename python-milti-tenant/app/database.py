import os
from pathlib import Path
 
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker, with_loader_criteria
 
from app.models import Base, Category, TenantScoped
from app.tenant_context import get_current_tenant
 
DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
 
# One database for everyone: global tables and tenant-owned rows side by side
engine = create_engine(f"sqlite:///{DATA_DIR / 'app.db'}")
GlobalSession = sessionmaker(engine)
 
 
def init_db() -> None:
    Base.metadata.create_all(engine)
    with GlobalSession() as s:
        if s.get(Category, "bug") is None:
            s.add_all([
                Category(code="bug", label="Bug"),
                Category(code="feature", label="Feature"),
                Category(code="chore", label="Chore"),
            ])
            s.commit()
 
 
# ---- The safety net: automatic tenant scoping on every tenant session ----
class TenantSession(Session):
    """A Session that belongs to exactly one tenant."""
 
    def __init__(self, tenant_id: str, **kw):
        super().__init__(**kw)
        self.info["tenant_id"] = tenant_id
 
 
@event.listens_for(TenantSession, "do_orm_execute")
def _add_tenant_filter(execute_state):
    if execute_state.is_insert:
        mapper = execute_state.bind_arguments.get("mapper")
        if mapper is not None and issubclass(mapper.class_, TenantScoped):
            raise PermissionError("Use session.add() for tenant-owned tables")
    is_query = execute_state.is_select or execute_state.is_update or execute_state.is_delete
    if is_query and not execute_state.is_column_load and not execute_state.is_relationship_load:
        tenant_id = execute_state.session.info["tenant_id"]
        execute_state.statement = execute_state.statement.options(
            with_loader_criteria(
                TenantScoped,
                lambda cls: cls.tenant_id == tenant_id,
                include_aliases=True,
            )
        )
 
 
@event.listens_for(TenantSession, "before_flush")
def _stamp_tenant_id(session, flush_context, instances):
    tenant_id = session.info["tenant_id"]
    for obj in session.new:
        if isinstance(obj, TenantScoped):
            obj.tenant_id = tenant_id
    for obj in session.dirty:
        if isinstance(obj, TenantScoped) and obj.tenant_id != tenant_id:
            raise PermissionError("Cross-tenant write blocked")
 
 
def get_tenant_session():
    """FastAPI dependency: a session scoped to the current tenant."""
    with TenantSession(get_current_tenant(), bind=engine) as session:
        yield session
 
 
def get_global_session():
    """FastAPI dependency: for global tables only (registry, catalog)."""
    with GlobalSession() as session:
        yield session