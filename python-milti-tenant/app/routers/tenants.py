from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
 
from app.database import get_global_session
from app.models import Category, Tenant
 
router = APIRouter()
 
 
class TenantIn(BaseModel):
    slug: str = Field(pattern=r"^[a-z]{2,30}$")
    name: str
 
 
@router.post("/tenants", status_code=201)
def create_tenant(body: TenantIn, db: Session = Depends(get_global_session)):
    if db.get(Tenant, body.slug):
        raise HTTPException(409, f"Tenant '{body.slug}' already exists")
    db.add(Tenant(**body.model_dump()))
    try:
        db.commit()
    except IntegrityError:  # two requests raced for the same slug
        db.rollback()
        raise HTTPException(409, f"Tenant '{body.slug}' already exists")
    return body
 
 
@router.get("/catalog/categories")
def list_categories(db: Session = Depends(get_global_session)):
    return [{"code": c.code, "label": c.label} for c in db.scalars(select(Category))]