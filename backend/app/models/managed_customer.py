from sqlalchemy import Column, String, DateTime, ForeignKey, CheckConstraint, Index, UniqueConstraint
from sqlalchemy.sql import func
from app.database import Base
class ManagedCustomer(Base):
    __tablename__ = "managed_customers"
    id = Column(String, primary_key=True)
    organization_id = Column(String, ForeignKey("organizations.id", ondelete="RESTRICT"), nullable=False)
    legacy_tenant_id = Column(String, ForeignKey("tenants.id", ondelete="RESTRICT", name="fk_managed_customers_legacy_tenant"), nullable=True)
    name = Column(String(150), nullable=False)
    status = Column(String(20), nullable=False, default="active", server_default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    __table_args__ = (
        CheckConstraint("status IN ('active','suspended')", name="ck_managed_customers_status"),
        UniqueConstraint("legacy_tenant_id", name="uq_managed_customers_legacy_tenant"),
        UniqueConstraint("id", "organization_id", name="uq_managed_customer_org"),
        Index("ix_managed_customers_organization_id", "organization_id"),
    )
