import re
 
from starlette.concurrency import run_in_threadpool
from starlette.responses import JSONResponse
 
from app.database import GlobalSession
from app.models import Tenant
from app.tenant_context import reset_current_tenant, set_current_tenant
 
TENANT_ID_RE = re.compile(r"^[a-z]{2,30}$")
 
# Routes that work on global data and don't need a tenant
PUBLIC_PREFIXES = ("/tenants", "/catalog", "/docs", "/openapi.json", "/health")
 
 
def is_public(path: str) -> bool:
    # Whole path segments only, so "/tenants-export" is not public by accident
    return any(path == p or path.startswith(p + "/") for p in PUBLIC_PREFIXES)
 
 
class TenantMiddleware:
    """Pure ASGI middleware: resolve the tenant once, before any route runs."""
 
    def __init__(self, app, header_name: str = "x-tenant-id"):
        self.app = app
        self.header_name = header_name.encode()
 
    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or is_public(scope["path"]):
            await self.app(scope, receive, send)
            return
 
        values = [v for k, v in scope["headers"] if k == self.header_name]
        if not values:
            return await self._reject(scope, receive, send, 400, "Missing X-Tenant-ID header")
        if len(values) > 1:
            return await self._reject(scope, receive, send, 400, "Invalid tenant id")
 
        slug = values[0].decode("latin-1").strip().lower()
        if not TENANT_ID_RE.fullmatch(slug):
            return await self._reject(scope, receive, send, 400, "Invalid tenant id")
 
        def lookup():
            with GlobalSession() as s:
                return s.get(Tenant, slug)
 
        # Blocking database code: keep it off the event loop
        tenant = await run_in_threadpool(lookup)
 
        if tenant is None:
            return await self._reject(scope, receive, send, 404, f"Unknown tenant '{slug}'")
 
        token = set_current_tenant(tenant.slug)
        try:
            await self.app(scope, receive, send)
        finally:
            reset_current_tenant(token)
 
    @staticmethod
    async def _reject(scope, receive, send, status, detail):
        await JSONResponse({"detail": detail}, status_code=status)(scope, receive, send)