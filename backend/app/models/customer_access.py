from sqlalchemy import Column, String, DateTime, ForeignKeyConstraint, CheckConstraint, UniqueConstraint, Index
from sqlalchemy.sql import func
from app.database import Base
class CustomerAccess(Base):
    __tablename__ = "customer_access"
    id = Column(String, primary_key=True)
    membership_id = Column(String, nullable=False)
    managed_customer_id = Column(String, nullable=False)
    organization_id = Column(String, nullable=False)
    role = Column(String(30), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    __table_args__ = (
        ForeignKeyConstraint(
            ["membership_id", "organization_id"],
            ["organization_memberships.id", "organization_memberships.organization_id"],
            ondelete="CASCADE",
            name="fk_customer_access_membership_org"
        ),
        ForeignKeyConstraint(
            ["managed_customer_id", "organization_id"],
            ["managed_customers.id", "managed_customers.organization_id"],
            ondelete="CASCADE",
            name="fk_customer_access_customer_org"
        ),
        UniqueConstraint("membership_id", "managed_customer_id", name="uq_customer_access"),
        CheckConstraint("role IN ('analyst','operator','viewer')", name="ck_customer_access_role"),
        Index("ix_customer_access_customer_id", "managed_customer_id"),
    )
