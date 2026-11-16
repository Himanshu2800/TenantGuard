from sqlalchemy import Column, String, DateTime, ForeignKey, CheckConstraint, UniqueConstraint, Index
from sqlalchemy.sql import func
from app.database import Base
class OrganizationMembership(Base):
    __tablename__ = "organization_memberships"
    id = Column(String, primary_key=True)
    organization_id = Column(String, ForeignKey("organizations.id", ondelete="RESTRICT"), nullable=False)
    user_id = Column(String, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    role = Column(String(30), nullable=False)
    status = Column(String(20), nullable=False, default="active", server_default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    __table_args__ = (
    UniqueConstraint("organization_id", "user_id", name="uq_organization_membership"),
    UniqueConstraint("id", "organization_id", name="uq_membership_org"),
    CheckConstraint("role IN ('owner','admin','member')", name="ck_organization_membership_role"),
    CheckConstraint("status IN ('active','suspended','invited')", name="ck_organization_membership_status"),
    Index("ix_organization_memberships_user_id", "user_id"),
)
