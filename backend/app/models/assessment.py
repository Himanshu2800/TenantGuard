import sqlalchemy as sa
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base
class Assessment(Base):
    __tablename__ = "assessments"
    id = Column(String, primary_key=True)
    tenant_id = Column(
        String,
        ForeignKey("tenants.id"),
        nullable=False,
        index=True
    )
    status = Column(String, nullable=False, default="pending")
    users_assessed = Column(Integer, nullable=False, default=0,server_default=sa.text("0"))
    findings_created = Column(Integer, nullable=False, default=0,server_default=sa.text("0"))
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
