from sqlalchemy import Column, String, DateTime, ForeignKey, CheckConstraint, UniqueConstraint, Index
from sqlalchemy.sql import func
from app.database import Base
class CloudTenant(Base):
    __tablename__ = "cloud_tenants"
    id = Column(String, primary_key=True)
    managed_customer_id = Column(String, ForeignKey("managed_customers.id", ondelete="RESTRICT"), nullable=False)
    external_tenant_id = Column(String(100), nullable=False)
    display_name = Column(String(150), nullable=False)
    status = Column(String(20), nullable=False, default="pending", server_default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    __table_args__ = (
        UniqueConstraint("managed_customer_id", "external_tenant_id", name="uq_cloud_tenant_customer_external_id"),
        UniqueConstraint("id", "managed_customer_id", name="uq_cloud_tenant_customer"),
        CheckConstraint("status IN ('pending','connected','disconnected','error')", name="ck_cloud_tenants_status"),
        Index("ix_cloud_tenants_customer_id", "managed_customer_id"),
    )
