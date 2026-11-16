from sqlalchemy import Column, ForeignKey, String, DateTime, Text, JSON, Index
from sqlalchemy.sql import func
from app.database import Base
class Finding(Base):
    __tablename__ = "findings"
    id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    assessment_id = Column(String, ForeignKey("assessments.id"), nullable=False)
    check_id = Column(String, nullable=False)
    resource = Column(String, nullable=False)
    status = Column(String, nullable=False, default="open")
    title = Column(String, nullable=False)
    severity = Column(String, nullable=False)
    evidence = Column(JSON, nullable=False)
    recommendation = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    __table_args__ = (
    Index("uq_findings_scope", "tenant_id", "assessment_id", "check_id", "resource", unique=True),
)
