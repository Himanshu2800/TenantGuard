
"""add organization and cloud tenant foundation

Revision ID: 060ff8e554da
Revises: 15e050527ec4
"""
from typing import Sequence, Union
from uuid import uuid5, NAMESPACE_URL
from alembic import op
import sqlalchemy as sa
revision: str = "060ff8e554da"
down_revision: Union[str, Sequence[str], None] = "15e050527ec4"
branch_labels = None
depends_on = None
def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing = set(inspector.get_table_names())
    if "organizations" not in existing:
        op.create_table(
            "organizations",
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("name", sa.String(150), nullable=False),
            sa.Column("organization_type", sa.String(20), nullable=False),
            sa.Column("status", sa.String(20), nullable=False, server_default="active"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.CheckConstraint("organization_type IN ('smb','msp')", name="ck_organizations_type"),
            sa.CheckConstraint("status IN ('active','suspended')", name="ck_organizations_status")
        )
    if "managed_customers" not in existing:
        op.create_table(
            "managed_customers",
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("organization_id", sa.String(), nullable=False),
            sa.Column("legacy_tenant_id", sa.String(), nullable=True),
            sa.Column("name", sa.String(150), nullable=False),
            sa.Column("status", sa.String(20), nullable=False, server_default="active"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="RESTRICT"),
            sa.ForeignKeyConstraint(["legacy_tenant_id"], ["tenants.id"], ondelete="RESTRICT", name="fk_managed_customers_legacy_tenant"),
            sa.CheckConstraint("status IN ('active','suspended')", name="ck_managed_customers_status"),
            sa.UniqueConstraint("legacy_tenant_id", name="uq_managed_customers_legacy_tenant"),
            sa.UniqueConstraint("id", "organization_id", name="uq_managed_customer_org")
        )
        op.create_index("ix_managed_customers_organization_id", "managed_customers", ["organization_id"])

    else:
        columns = {column["name"] for column in inspector.get_columns("managed_customers")}
        if "legacy_tenant_id" not in columns:
            if bind.dialect.name == "sqlite":
                with op.batch_alter_table("managed_customers", recreate="always") as batch_op:
                    batch_op.add_column(sa.Column("legacy_tenant_id", sa.String(), nullable=True))
                    batch_op.create_unique_constraint("uq_managed_customers_legacy_tenant", ["legacy_tenant_id"])
                    batch_op.create_foreign_key(
                        "fk_managed_customers_legacy_tenant",
                        "tenants",
                        ["legacy_tenant_id"],
                        ["id"],
                        ondelete="RESTRICT"
                    )
            else:
                op.add_column("managed_customers", sa.Column("legacy_tenant_id", sa.String(), nullable=True))
                op.create_unique_constraint("uq_managed_customers_legacy_tenant", "managed_customers", ["legacy_tenant_id"])
                op.create_foreign_key(
                    "fk_managed_customers_legacy_tenant",
                    "managed_customers",
                    "tenants",
                    ["legacy_tenant_id"],
                    ["id"],
                    ondelete="RESTRICT"
                )
    if "users" not in existing:
        op.create_table(
            "users",
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("email", sa.String(320), nullable=False),
            sa.Column("display_name", sa.String(150), nullable=False),
            sa.Column("status", sa.String(20), nullable=False, server_default="active"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.UniqueConstraint("email", name="uq_users_email"),
            sa.CheckConstraint("status IN ('active','suspended','disabled')", name="ck_users_status")
        )
    if "organization_memberships" not in existing:
        op.create_table(
            "organization_memberships",
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("organization_id", sa.String(), nullable=False),
            sa.Column("user_id", sa.String(), nullable=False),
            sa.Column("role", sa.String(30), nullable=False),
            sa.Column("status", sa.String(20), nullable=False, server_default="active"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="RESTRICT"),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="RESTRICT"),
            sa.UniqueConstraint("organization_id", "user_id", name="uq_organization_membership"),
            sa.UniqueConstraint("id", "organization_id", name="uq_membership_org"),
            sa.CheckConstraint("role IN ('owner','admin','member')", name="ck_organization_membership_role"),
            sa.CheckConstraint("status IN ('active','suspended','invited')", name="ck_organization_membership_status")
        )
        op.create_index("ix_organization_memberships_user_id", "organization_memberships", ["user_id"])
    if "customer_access" not in existing:
        op.create_table(
            "customer_access",
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("membership_id", sa.String(), nullable=False),
            sa.Column("managed_customer_id", sa.String(), nullable=False),
            sa.Column("organization_id", sa.String(), nullable=False),
            sa.Column("role", sa.String(30), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.ForeignKeyConstraint(
                ["membership_id", "organization_id"],
                ["organization_memberships.id", "organization_memberships.organization_id"],
                ondelete="CASCADE",
                name="fk_customer_access_membership_org"
            ),
            sa.ForeignKeyConstraint(
                ["managed_customer_id", "organization_id"],
                ["managed_customers.id", "managed_customers.organization_id"],
                ondelete="CASCADE",
                name="fk_customer_access_customer_org"
            ),
            sa.UniqueConstraint("membership_id", "managed_customer_id", name="uq_customer_access"),
            sa.CheckConstraint("role IN ('analyst','operator','viewer')", name="ck_customer_access_role")
        )
        op.create_index("ix_customer_access_customer_id", "customer_access", ["managed_customer_id"])
    if "cloud_tenants" not in existing:
        op.create_table(
            "cloud_tenants",
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("managed_customer_id", sa.String(), nullable=False),
            sa.Column("external_tenant_id", sa.String(100), nullable=False),
            sa.Column("display_name", sa.String(150), nullable=False),
            sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.ForeignKeyConstraint(["managed_customer_id"], ["managed_customers.id"], ondelete="RESTRICT"),
            sa.UniqueConstraint("managed_customer_id", "external_tenant_id", name="uq_cloud_tenant_customer_external_id"),
            sa.UniqueConstraint("id", "managed_customer_id", name="uq_cloud_tenant_customer"),
            sa.CheckConstraint("status IN ('pending','connected','disconnected','error')", name="ck_cloud_tenants_status")
        )
        op.create_index("ix_cloud_tenants_customer_id", "cloud_tenants", ["managed_customer_id"])
    if "azure_subscriptions" not in existing:
        op.create_table(
            "azure_subscriptions",
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("cloud_tenant_id", sa.String(), nullable=False),
            sa.Column("managed_customer_id", sa.String(), nullable=False),
            sa.Column("external_subscription_id", sa.String(100), nullable=False),
            sa.Column("display_name", sa.String(150), nullable=False),
            sa.Column("status", sa.String(20), nullable=False, server_default="available"),
            sa.Column("is_selected", sa.Boolean(), nullable=False, server_default=sa.text("false")),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.ForeignKeyConstraint(
                ["cloud_tenant_id", "managed_customer_id"],
                ["cloud_tenants.id", "cloud_tenants.managed_customer_id"],
                ondelete="RESTRICT",
                name="fk_azure_subscription_cloud_tenant_customer"
            ),
            sa.UniqueConstraint("cloud_tenant_id", "external_subscription_id", name="uq_azure_subscription_external_id"),
            sa.CheckConstraint("status IN ('available','disabled','error')", name="ck_azure_subscriptions_status"),
            sa.CheckConstraint("is_selected IN ('true','false')", name="ck_azure_subscriptions_selected")
        )
        op.create_index("ix_azure_subscriptions_customer_id", "azure_subscriptions", ["managed_customer_id"])
    if "cloud_connections" not in existing:
        op.create_table(
            "cloud_connections",
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("managed_customer_id", sa.String(), nullable=False),
            sa.Column("cloud_tenant_id", sa.String(), nullable=False),
            sa.Column("integration_type", sa.String(30), nullable=False),
            sa.Column("auth_method", sa.String(30), nullable=False),
            sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
            sa.Column("secret_reference", sa.String(500)),
            sa.Column("connected_at", sa.DateTime(timezone=True)),
            sa.Column("last_verified_at", sa.DateTime(timezone=True)),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.ForeignKeyConstraint(
                ["cloud_tenant_id", "managed_customer_id"],
                ["cloud_tenants.id", "cloud_tenants.managed_customer_id"],
                ondelete="RESTRICT",
                name="fk_cloud_connection_tenant_customer"
            ),
            sa.UniqueConstraint("id", "managed_customer_id", name="uq_cloud_connection_customer"),
            sa.CheckConstraint("integration_type IN ('microsoft_graph','azure_arm')", name="ck_cloud_connections_integration"),
            sa.CheckConstraint("auth_method IN ('client_secret','certificate','managed_identity')", name="ck_cloud_connections_auth"),
            sa.CheckConstraint("status IN ('pending','connected','disconnected','error','revoked')", name="ck_cloud_connections_status")
        )
        op.create_index("ix_cloud_connections_customer_id", "cloud_connections", ["managed_customer_id"])
    if "uq_cloud_connections_active" not in {index["name"] for index in sa.inspect(bind).get_indexes("cloud_connections")}:
        op.create_index(
            "uq_cloud_connections_active",
            "cloud_connections",
            ["managed_customer_id", "cloud_tenant_id", "integration_type"],
            unique=True,
            sqlite_where=sa.text("status = 'connected'"),
            postgresql_where=sa.text("status = 'connected'")
        )
    tenants = bind.execute(sa.text("SELECT id, name FROM tenants")).fetchall()

    for tenant in tenants:
        tenant_id = tenant.id
        organization_id = str(uuid5(NAMESPACE_URL, f"tenantguard:legacy-organization:{tenant_id}"))
        customer_id = str(uuid5(NAMESPACE_URL, f"tenantguard:legacy-customer:{tenant_id}"))
        bind.execute(
            sa.text("""
                INSERT INTO organizations (id, name, organization_type, status)
                VALUES (:id, :name, 'smb', 'active')
                ON CONFLICT(id) DO NOTHING
            """),
            {"id": organization_id, "name": tenant.name}
        )
        bind.execute(
            sa.text("""
                INSERT INTO managed_customers (id, organization_id, legacy_tenant_id, name, status)
                VALUES (:id, :organization_id, :legacy_tenant_id, :name, 'active')
                ON CONFLICT(legacy_tenant_id) DO NOTHING
            """),
            {
                "id": customer_id,
                "organization_id": organization_id,
                "legacy_tenant_id": tenant_id,
                "name": tenant.name
            }
        )
def downgrade() -> None:
    raise RuntimeError(
        "This migration includes a legacy tenant backfill. "
        "Use a deliberate data-reversal migration instead of automatically deleting customer data."
    )
