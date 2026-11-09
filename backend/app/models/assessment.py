from sqlalchemy import Column, Integer, String, ForeignKey,DateTime
from sqlalchemy.sql import func

from app.database import Base
class Assessment(Base):
    __tablename__ = "assessments"
    id = Column(String, primary_key=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    status = Column(String, nullable=False,default="pending")
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=False))

    created_at = Column(
        DateTime(timezone=True),server_default=func.now()
    )