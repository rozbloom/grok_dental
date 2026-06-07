"""Add SaaS tenant metadata and platform role support.

Revision ID: 0006
Revises: 0005
Create Date: 2026-06-01
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0006"
down_revision: str | Sequence[str] | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "clinics",
        sa.Column("subdomain", sa.String(length=100), nullable=True),
    )
    op.add_column(
        "clinics",
        sa.Column("custom_domain", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "clinics",
        sa.Column("status", sa.String(length=20), nullable=False, server_default="active"),
    )
    op.add_column(
        "clinics",
        sa.Column("plan_type", sa.String(length=20), nullable=False, server_default="basic"),
    )
    op.add_column(
        "clinics",
        sa.Column("signup_date", sa.DateTime(timezone=True), nullable=True, server_default=sa.text("now()")),
    )
    op.add_column(
        "clinics",
        sa.Column("expiry_date", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "clinics",
        sa.Column(
            "usage_limits",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
    )
    op.add_column(
        "clinics",
        sa.Column(
            "billing_info",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
    )
    op.create_index(op.f("ix_clinics_subdomain"), "clinics", ["subdomain"], unique=True)
    op.create_index(op.f("ix_clinics_custom_domain"), "clinics", ["custom_domain"], unique=True)

    op.add_column(
        "users",
        sa.Column("global_role", sa.String(length=20), nullable=True),
    )
    op.create_index(op.f("ix_users_global_role"), "users", ["global_role"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_users_global_role"), table_name="users")
    op.drop_column("users", "global_role")
    op.drop_index(op.f("ix_clinics_custom_domain"), table_name="clinics")
    op.drop_index(op.f("ix_clinics_subdomain"), table_name="clinics")
    op.drop_column("clinics", "billing_info")
    op.drop_column("clinics", "usage_limits")
    op.drop_column("clinics", "expiry_date")
    op.drop_column("clinics", "signup_date")
    op.drop_column("clinics", "plan_type")
    op.drop_column("clinics", "status")
    op.drop_column("clinics", "custom_domain")
    op.drop_column("clinics", "subdomain")
