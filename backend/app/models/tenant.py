from sqlalchemy import Column, String, DateTime
from sqlalchemy.sql import func
from app.database import Base
class Tenant(Base):
    __tablename__ = "tenants"
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    microsoft_tenant_id = Column(
        String,
        unique=True,
        nullable=True
    )
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
