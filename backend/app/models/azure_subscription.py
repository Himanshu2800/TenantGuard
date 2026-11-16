from sqlalchemy import Column, String, DateTime, ForeignKey, ForeignKeyConstraint, CheckConstraint, UniqueConstraint, Index
from sqlalchemy.sql import func
from app.database import Base
from sqlalchemy import Boolean
class AzureSubscription(Base):
    __tablename__ = "azure_subscriptions"
    id = Column(String, primary_key=True)
    cloud_tenant_id = Column(String, nullable=False)
    managed_customer_id = Column(String, nullable=False)
    external_subscription_id = Column(String(100), nullable=False)
    display_name = Column(String(150), nullable=False)
    status = Column(String(20), nullable=False, default="available", server_default="available")
    is_selected = Column(Boolean, nullable=False, default=False, server_default="false")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    __table_args__ = (
        ForeignKeyConstraint(
            ["cloud_tenant_id", "managed_customer_id"],
            ["cloud_tenants.id", "cloud_tenants.managed_customer_id"],
            ondelete="RESTRICT",
            name="fk_azure_subscription_cloud_tenant_customer"
        ),
        UniqueConstraint("cloud_tenant_id", "external_subscription_id", name="uq_azure_subscription_external_id"),
        CheckConstraint("status IN ('available','disabled','error')", name="ck_azure_subscriptions_status"),
        CheckConstraint("is_selected IN ('true','false')", name="ck_azure_subscriptions_selected"),
        Index("ix_azure_subscriptions_customer_id", "managed_customer_id"),
    )
