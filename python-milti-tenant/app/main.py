from contextlib import asynccontextmanager
 
from fastapi import FastAPI
 
from app.database import init_db
from app.middleware import TenantMiddleware
from app.routers import tasks, tenants
 
 
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield
 
 
app = FastAPI(title="Multi-tenant Tasks API", lifespan=lifespan)
app.add_middleware(TenantMiddleware)
app.include_router(tenants.router)
app.include_router(tasks.router)
 
 
@app.get("/health")
def health():
    return {"status": "ok"}