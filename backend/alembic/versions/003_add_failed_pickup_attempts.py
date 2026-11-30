"""Add failed_pickup_attempts to food_orders for brute-force PIN protection

Revision ID: 003_pickup_lockout
Revises: 002_vidyashilp_locations
Create Date: 2026-11-30 17:30:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "003_pickup_lockout"
down_revision: Union[str, None] = "002_vidyashilp_locations"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("food_orders", sa.Column("failed_pickup_attempts", sa.Integer(), server_default="0", nullable=False))


def downgrade() -> None:
    op.drop_column("food_orders", "failed_pickup_attempts")
