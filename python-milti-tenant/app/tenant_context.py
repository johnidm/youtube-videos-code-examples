from contextvars import ContextVar
 
_current_tenant: ContextVar[str | None] = ContextVar("current_tenant", default=None)
 
 
def set_current_tenant(slug: str):
    return _current_tenant.set(slug)
 
 
def reset_current_tenant(token) -> None:
    _current_tenant.reset(token)
 
 
def get_current_tenant() -> str:
    slug = _current_tenant.get()
    if slug is None:
        # Fail closed: no tenant means no tenant data, ever.
        raise RuntimeError("No tenant in context")
    return slug