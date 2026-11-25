"""Add Vidyashilp University campus location and classification fields

Revision ID: 002_vidyashilp_locations
Revises: 001_food_schema
Create Date: 2026-11-24 10:45:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '002_vidyashilp_locations'
down_revision: Union[str, None] = '001_food_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add Vidyashilp University location attributes to restaurants table
    op.add_column('restaurants', sa.Column('category', sa.String(30), server_default='INSIDE_CAMPUS', nullable=False))
    op.add_column('restaurants', sa.Column('address', sa.String(255), nullable=True))
    op.add_column('restaurants', sa.Column('latitude', sa.Numeric(9, 6), nullable=True))
    op.add_column('restaurants', sa.Column('longitude', sa.Numeric(9, 6), nullable=True))
    op.add_column('restaurants', sa.Column('distance_km', sa.Numeric(4, 2), server_default='0.00', nullable=False))
    op.add_column('restaurants', sa.Column('price_range', sa.String(20), server_default='₹₹', nullable=True))
    op.add_column('restaurants', sa.Column('dietary_categories', sa.String(100), server_default='VEG, NON_VEG', nullable=True))
    op.add_column('restaurants', sa.Column('pickup_instructions', sa.Text(), nullable=True))

    op.create_index('ix_restaurants_category', 'restaurants', ['category'])


def downgrade() -> None:
    op.drop_index('ix_restaurants_category', table_name='restaurants')
    op.drop_column('restaurants', 'pickup_instructions')
    op.drop_column('restaurants', 'dietary_categories')
    op.drop_column('restaurants', 'price_range')
    op.drop_column('restaurants', 'distance_km')
    op.drop_column('restaurants', 'longitude')
    op.drop_column('restaurants', 'latitude')
    op.drop_column('restaurants', 'address')
    op.drop_column('restaurants', 'category')
