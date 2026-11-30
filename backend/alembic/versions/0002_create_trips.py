"""create trips and trip_places

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-30
"""
from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "trips",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("title", sa.String(50), nullable=False),
        sa.Column("start_date", sa.Date, nullable=False),
        sa.Column("end_date", sa.Date, nullable=False),
    )
    op.create_table(
        "trip_places",
        sa.Column("id", sa.Integer, primary_key=True),
        # 일정이 지워지면 담긴 장소도 DB에서 같이 지운다
        sa.Column(
            "trip_id",
            sa.Integer,
            sa.ForeignKey("trips.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "contentid",
            sa.String(20),
            sa.ForeignKey("places.contentid"),
            nullable=False,
        ),
        sa.Column("day", sa.Integer, nullable=False),
        # 같은 날 같은 장소는 한 번만
        sa.UniqueConstraint("trip_id", "day", "contentid", name="uq_trip_places_trip_day_contentid"),
    )


def downgrade() -> None:
    op.drop_table("trip_places")
    op.drop_table("trips")
