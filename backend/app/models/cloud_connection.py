from sqlalchemy import Column, String, DateTime, ForeignKeyConstraint, CheckConstraint, UniqueConstraint, Index, text
from sqlalchemy.sql import func
from app.database import Base
class CloudConnection(Base):
    __tablename__ = "cloud_connections"

    id = Column(String, primary_key=True)
    managed_customer_id = Column(String, nullable=False)
    cloud_tenant_id = Column(String, nullable=False)
    integration_type = Column(String(30), nullable=False)
    auth_method = Column(String(30), nullable=False)
    status = Column(String(20), nullable=False, default="pending", server_default="pending")
    secret_reference = Column(String(500), nullable=True)
    connected_at = Column(DateTime(timezone=True))
    last_verified_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    __table_args__ = (
        ForeignKeyConstraint(
            ["cloud_tenant_id", "managed_customer_id"],
            ["cloud_tenants.id", "cloud_tenants.managed_customer_id"],
            ondelete="RESTRICT",
            name="fk_cloud_connection_tenant_customer"
        ),
        UniqueConstraint("id", "managed_customer_id", name="uq_cloud_connection_customer"),
        CheckConstraint("integration_type IN ('microsoft_graph','azure_arm')", name="ck_cloud_connections_integration"),
        CheckConstraint("auth_method IN ('client_secret','certificate','managed_identity')", name="ck_cloud_connections_auth"),
        CheckConstraint("status IN ('pending','connected','disconnected','error','revoked')", name="ck_cloud_connections_status"),
        Index("ix_cloud_connections_customer_id", "managed_customer_id"),
        Index(
            "uq_cloud_connections_active",
            "managed_customer_id",
            "cloud_tenant_id",
            "integration_type",
            unique=True,
            sqlite_where=text("status = 'connected'"),
            postgresql_where=text("status = 'connected'")
        )
    )
