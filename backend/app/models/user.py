from sqlalchemy import Column, String, DateTime, CheckConstraint, UniqueConstraint
from sqlalchemy.sql import func
from app.database import Base
class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True)
    email = Column(String(320), nullable=False)
    display_name = Column(String(150), nullable=False)
    status = Column(String(20), nullable=False, default="active", server_default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    __table_args__ = (
        UniqueConstraint("email", name="uq_users_email"),
        CheckConstraint("status IN ('active','suspended','disabled')", name="ck_users_status"),
    )
