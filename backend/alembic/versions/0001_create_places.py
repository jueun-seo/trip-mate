"""create places

Revision ID: 0001
Revises:
Create Date: 2026-11-30
"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "places",
        sa.Column("contentid", sa.String(20), primary_key=True),
        sa.Column("contenttypeid", sa.String(4), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("addr1", sa.String(200)),
        sa.Column("firstimage", sa.String(300)),
        sa.Column("cpyrhtDivCd", sa.String(10)),
        sa.Column("mapx", sa.String(30), nullable=False),
        sa.Column("mapy", sa.String(30), nullable=False),
        sa.Column("modifiedtime", sa.String(20), nullable=False),
        sa.Column("overview", sa.Text, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("places")
