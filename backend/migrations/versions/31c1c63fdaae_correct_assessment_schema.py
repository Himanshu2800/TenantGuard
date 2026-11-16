"""correct assessment schema

Revision ID: 31c1c63fdaae
Revises: 
Create Date: 2026-11-13 11:01:50.730564

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '31c1c63fdaae'
down_revision: Union[str, Sequence[str], None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:
    with op.batch_alter_table("assessments", recreate="always") as batch_op:

        batch_op.add_column(
            sa.Column(
                "users_assessed",
                sa.Integer(),
                nullable=False,
                server_default=sa.text("0")
            )
        )

        batch_op.add_column(
            sa.Column(
                "findings_created",
                sa.Integer(),
                nullable=False,
                server_default=sa.text("0")
            )
        )

        batch_op.alter_column(
            "tenant_id",
            existing_type=sa.Integer(),
            type_=sa.String(),
            existing_nullable=False
        )

        batch_op.create_index(
            "ix_assessments_tenant_id",
            ["tenant_id"],
            unique=False
        )


def downgrade() -> None:
    with op.batch_alter_table("assessments", recreate="always") as batch_op:

        batch_op.drop_index("ix_assessments_tenant_id")

        batch_op.alter_column(
            "tenant_id",
            existing_type=sa.String(),
            type_=sa.Integer(),
            existing_nullable=False
        )

        batch_op.drop_column("findings_created")
        batch_op.drop_column("users_assessed")

    # ### end Alembic commands ###
