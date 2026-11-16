from sqlalchemy import Column, String, DateTime, CheckConstraint
from sqlalchemy.sql import func
from app.database import Base
class Organization(Base):
    __tablename__ = "organizations"
    id = Column(String, primary_key=True)
    name = Column(String(150), nullable=False)
    organization_type = Column(String(20), nullable=False)
    status = Column(String(20), nullable=False, default="active", server_default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    __table_args__ = (
        CheckConstraint("organization_type IN ('smb','msp')", name="ck_organizations_type"),
        CheckConstraint("status IN ('active','suspended')", name="ck_organizations_status"),
    )
