from sqlalchemy import Boolean, ForeignKey, Index, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
 
 
class Base(DeclarativeBase):
    pass
 
 
# ---- Global data: shared by every tenant, owned by none ----
class Tenant(Base):
    __tablename__ = "tenants"
 
    slug: Mapped[str] = mapped_column(String(30), primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
 
 
class Category(Base):
    """A catalog every tenant reads but no tenant owns."""
 
    __tablename__ = "categories"
 
    code: Mapped[str] = mapped_column(String(20), primary_key=True)
    label: Mapped[str] = mapped_column(String(50))
 
 
# ---- Tenant-owned data ----
class TenantScoped:
    """Mixin: every table that uses it gets a tenant_id column."""
 
    tenant_id: Mapped[str] = mapped_column(String(30), ForeignKey("tenants.slug"))
 
 
class Task(TenantScoped, Base):
    __tablename__ = "tasks"
    __table_args__ = (Index("ix_tasks_tenant_id_id", "tenant_id", "id"),)
 
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(20))
    done: Mapped[bool] = mapped_column(Boolean, default=False)