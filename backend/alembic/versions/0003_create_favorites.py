"""create favorites

Revision ID: 0003
Revises: 0002
Create Date: 2026-11-30
"""
from alembic import op
import sqlalchemy as sa

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 찜 행이 있으면 찜, 없으면 찜 아님. contentid가 기본키라 같은 장소는 한 번만 찜된다.
    op.create_table(
        "favorites",
        sa.Column(
            "contentid",
            sa.String(20),
            sa.ForeignKey("places.contentid"),
            primary_key=True,
        ),
    )


def downgrade() -> None:
    op.drop_table("favorites")
