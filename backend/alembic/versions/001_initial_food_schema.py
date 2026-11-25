"""Initial Food Microservice 13-table schema

Revision ID: 001_food_schema
Revises: 
Create Date: 2026-11-24 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

# revision identifiers, used by Alembic.
revision: str = '001_food_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. restaurants
    op.create_table(
        'restaurants',
        sa.Column('restaurant_id', sa.CHAR(36), primary_key=True),
        sa.Column('name', sa.String(150), nullable=False),
        sa.Column('slug', sa.String(160), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('cuisine_type', sa.String(80), nullable=False),
        sa.Column('location', sa.String(255), nullable=False),
        sa.Column('contact_phone', sa.String(30), nullable=True),
        sa.Column('contact_email', sa.String(120), nullable=True),
        sa.Column('rating', sa.Numeric(3, 2), server_default='0.00', nullable=False),
        sa.Column('review_count', sa.Integer(), server_default='0', nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('is_approved', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('logo_url', sa.String(500), nullable=True),
        sa.Column('banner_url', sa.String(500), nullable=True),
        sa.Column('estimated_prep_time_minutes', sa.Integer(), server_default='15', nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_restaurants_name', 'restaurants', ['name'])
    op.create_index('ix_restaurants_slug', 'restaurants', ['slug'], unique=True)
    op.create_index('ix_restaurants_cuisine_type', 'restaurants', ['cuisine_type'])
    op.create_index('ix_restaurants_is_active', 'restaurants', ['is_active'])
    op.create_index('ix_restaurants_is_approved', 'restaurants', ['is_approved'])

    # 2. restaurant_operating_hours
    op.create_table(
        'restaurant_operating_hours',
        sa.Column('id', sa.CHAR(36), primary_key=True),
        sa.Column('restaurant_id', sa.CHAR(36), sa.ForeignKey('restaurants.restaurant_id', ondelete='CASCADE'), nullable=False),
        sa.Column('day_of_week', sa.Integer(), nullable=False),
        sa.Column('open_time', sa.Time(), nullable=False),
        sa.Column('close_time', sa.Time(), nullable=False),
        sa.Column('is_closed', sa.Boolean(), server_default='false', nullable=False),
        sa.UniqueConstraint('restaurant_id', 'day_of_week', name='uq_restaurant_day')
    )
    op.create_index('ix_restaurant_operating_hours_restaurant_id', 'restaurant_operating_hours', ['restaurant_id'])

    # 3. vendor_memberships
    op.create_table(
        'vendor_memberships',
        sa.Column('membership_id', sa.CHAR(36), primary_key=True),
        sa.Column('user_id', sa.CHAR(36), nullable=False),
        sa.Column('restaurant_id', sa.CHAR(36), sa.ForeignKey('restaurants.restaurant_id', ondelete='CASCADE'), nullable=False),
        sa.Column('role', sa.String(30), server_default='OWNER', nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint('user_id', 'restaurant_id', name='uq_user_restaurant_membership')
    )
    op.create_index('ix_vendor_memberships_user_id', 'vendor_memberships', ['user_id'])
    op.create_index('ix_vendor_memberships_restaurant_id', 'vendor_memberships', ['restaurant_id'])

    # 4. restaurant_applications
    op.create_table(
        'restaurant_applications',
        sa.Column('application_id', sa.CHAR(36), primary_key=True),
        sa.Column('applicant_user_id', sa.CHAR(36), nullable=False),
        sa.Column('applicant_name', sa.String(120), nullable=False),
        sa.Column('applicant_email', sa.String(120), nullable=False),
        sa.Column('restaurant_name', sa.String(150), nullable=False),
        sa.Column('cuisine_type', sa.String(80), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('location', sa.String(255), nullable=False),
        sa.Column('contact_phone', sa.String(30), nullable=False),
        sa.Column('status', sa.String(30), server_default='PENDING', nullable=False),
        sa.Column('admin_notes', sa.Text(), nullable=True),
        sa.Column('reviewed_by', sa.CHAR(36), nullable=True),
        sa.Column('reviewed_at', sa.DateTime(), nullable=True),
        sa.Column('created_restaurant_id', sa.CHAR(36), sa.ForeignKey('restaurants.restaurant_id', ondelete='SET NULL'), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_restaurant_applications_applicant_user_id', 'restaurant_applications', ['applicant_user_id'])
    op.create_index('ix_restaurant_applications_status', 'restaurant_applications', ['status'])

    # 5. restaurant_bus_stop_associations
    op.create_table(
        'restaurant_bus_stop_associations',
        sa.Column('id', sa.CHAR(36), primary_key=True),
        sa.Column('restaurant_id', sa.CHAR(36), sa.ForeignKey('restaurants.restaurant_id', ondelete='CASCADE'), nullable=False),
        sa.Column('stop_id', sa.CHAR(36), nullable=False),
        sa.Column('stop_name', sa.String(150), nullable=False),
        sa.Column('stop_code', sa.String(30), nullable=False),
        sa.Column('walking_time_minutes', sa.Integer(), server_default='3', nullable=False),
        sa.Column('distance_meters', sa.Integer(), server_default='200', nullable=False),
        sa.Column('is_primary', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint('restaurant_id', 'stop_id', name='uq_restaurant_stop_association')
    )
    op.create_index('ix_restaurant_bus_stop_associations_restaurant_id', 'restaurant_bus_stop_associations', ['restaurant_id'])
    op.create_index('ix_restaurant_bus_stop_associations_stop_id', 'restaurant_bus_stop_associations', ['stop_id'])

    # 6. menu_categories
    op.create_table(
        'menu_categories',
        sa.Column('category_id', sa.CHAR(36), primary_key=True),
        sa.Column('restaurant_id', sa.CHAR(36), sa.ForeignKey('restaurants.restaurant_id', ondelete='CASCADE'), nullable=False),
        sa.Column('name', sa.String(80), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('display_order', sa.Integer(), server_default='0', nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_menu_categories_restaurant_id', 'menu_categories', ['restaurant_id'])

    # 7. menu_items
    op.create_table(
        'menu_items',
        sa.Column('item_id', sa.CHAR(36), primary_key=True),
        sa.Column('restaurant_id', sa.CHAR(36), sa.ForeignKey('restaurants.restaurant_id', ondelete='CASCADE'), nullable=False),
        sa.Column('category_id', sa.CHAR(36), sa.ForeignKey('menu_categories.category_id', ondelete='CASCADE'), nullable=False),
        sa.Column('name', sa.String(120), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('price', sa.Numeric(10, 2), nullable=False),
        sa.Column('dietary_type', sa.String(30), server_default='VEG', nullable=False),
        sa.Column('is_available', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('inventory_count', sa.Integer(), nullable=True),
        sa.Column('preparation_time_minutes', sa.Integer(), server_default='10', nullable=False),
        sa.Column('image_url', sa.String(500), nullable=True),
        sa.Column('calories', sa.Integer(), nullable=True),
        sa.Column('spice_level', sa.String(20), server_default='MEDIUM', nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_menu_items_restaurant_id', 'menu_items', ['restaurant_id'])
    op.create_index('ix_menu_items_category_id', 'menu_items', ['category_id'])
    op.create_index('ix_menu_items_name', 'menu_items', ['name'])
    op.create_index('ix_menu_items_is_available', 'menu_items', ['is_available'])

    # 8. carts
    op.create_table(
        'carts',
        sa.Column('cart_id', sa.CHAR(36), primary_key=True),
        sa.Column('user_id', sa.CHAR(36), nullable=False),
        sa.Column('restaurant_id', sa.CHAR(36), sa.ForeignKey('restaurants.restaurant_id', ondelete='SET NULL'), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_carts_user_id', 'carts', ['user_id'], unique=True)

    # 9. cart_items
    op.create_table(
        'cart_items',
        sa.Column('cart_item_id', sa.CHAR(36), primary_key=True),
        sa.Column('cart_id', sa.CHAR(36), sa.ForeignKey('carts.cart_id', ondelete='CASCADE'), nullable=False),
        sa.Column('item_id', sa.CHAR(36), sa.ForeignKey('menu_items.item_id', ondelete='CASCADE'), nullable=False),
        sa.Column('quantity', sa.Integer(), server_default='1', nullable=False),
        sa.Column('special_instructions', sa.String(255), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint('cart_id', 'item_id', name='uq_cart_item')
    )
    op.create_index('ix_cart_items_cart_id', 'cart_items', ['cart_id'])
    op.create_index('ix_cart_items_item_id', 'cart_items', ['item_id'])

    # 10. food_orders
    op.create_table(
        'food_orders',
        sa.Column('order_id', sa.CHAR(36), primary_key=True),
        sa.Column('order_number', sa.String(30), nullable=False),
        sa.Column('user_id', sa.CHAR(36), nullable=False),
        sa.Column('restaurant_id', sa.CHAR(36), sa.ForeignKey('restaurants.restaurant_id', ondelete='RESTRICT'), nullable=False),
        sa.Column('status', sa.String(30), server_default='PLACED', nullable=False),
        sa.Column('subtotal_amount', sa.Numeric(10, 2), nullable=False),
        sa.Column('tax_amount', sa.Numeric(10, 2), server_default='0.00', nullable=False),
        sa.Column('fee_amount', sa.Numeric(10, 2), server_default='0.00', nullable=False),
        sa.Column('total_amount', sa.Numeric(10, 2), nullable=False),
        sa.Column('payment_method', sa.String(40), server_default='PAY_ON_PICKUP', nullable=False),
        sa.Column('payment_status', sa.String(30), server_default='PENDING', nullable=False),
        sa.Column('pickup_code', sa.String(10), nullable=False),
        sa.Column('pickup_verification_hash', sa.String(128), nullable=False),
        sa.Column('pickup_verified_at', sa.DateTime(), nullable=True),
        sa.Column('idempotency_key', sa.String(100), nullable=True),
        sa.Column('special_instructions', sa.Text(), nullable=True),
        sa.Column('estimated_prep_minutes', sa.Integer(), server_default='15', nullable=False),
        sa.Column('estimated_pickup_time', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_food_orders_order_number', 'food_orders', ['order_number'], unique=True)
    op.create_index('ix_food_orders_user_id', 'food_orders', ['user_id'])
    op.create_index('ix_food_orders_restaurant_id', 'food_orders', ['restaurant_id'])
    op.create_index('ix_food_orders_status', 'food_orders', ['status'])
    op.create_index('ix_food_orders_pickup_code', 'food_orders', ['pickup_code'])
    op.create_index('ix_food_orders_idempotency_key', 'food_orders', ['idempotency_key'], unique=True)
    op.create_index('ix_food_orders_created_at', 'food_orders', ['created_at'])

    # 11. food_order_items
    op.create_table(
        'food_order_items',
        sa.Column('order_item_id', sa.CHAR(36), primary_key=True),
        sa.Column('order_id', sa.CHAR(36), sa.ForeignKey('food_orders.order_id', ondelete='CASCADE'), nullable=False),
        sa.Column('item_id', sa.CHAR(36), sa.ForeignKey('menu_items.item_id', ondelete='SET NULL'), nullable=True),
        sa.Column('item_name_snapshot', sa.String(120), nullable=False),
        sa.Column('unit_price_snapshot', sa.Numeric(10, 2), nullable=False),
        sa.Column('quantity', sa.Integer(), server_default='1', nullable=False),
        sa.Column('total_price_snapshot', sa.Numeric(10, 2), nullable=False),
        sa.Column('special_instructions', sa.String(255), nullable=True),
    )
    op.create_index('ix_food_order_items_order_id', 'food_order_items', ['order_id'])

    # 12. order_status_history
    op.create_table(
        'order_status_history',
        sa.Column('history_id', sa.CHAR(36), primary_key=True),
        sa.Column('order_id', sa.CHAR(36), sa.ForeignKey('food_orders.order_id', ondelete='CASCADE'), nullable=False),
        sa.Column('from_status', sa.String(30), nullable=False),
        sa.Column('to_status', sa.String(30), nullable=False),
        sa.Column('changed_by_user_id', sa.CHAR(36), nullable=True),
        sa.Column('note', sa.String(255), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_order_status_history_order_id', 'order_status_history', ['order_id'])

    # 13. restaurant_reviews
    op.create_table(
        'restaurant_reviews',
        sa.Column('review_id', sa.CHAR(36), primary_key=True),
        sa.Column('restaurant_id', sa.CHAR(36), sa.ForeignKey('restaurants.restaurant_id', ondelete='CASCADE'), nullable=False),
        sa.Column('order_id', sa.CHAR(36), sa.ForeignKey('food_orders.order_id', ondelete='CASCADE'), nullable=False),
        sa.Column('user_id', sa.CHAR(36), nullable=False),
        sa.Column('rating', sa.Integer(), nullable=False),
        sa.Column('comment', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_restaurant_reviews_restaurant_id', 'restaurant_reviews', ['restaurant_id'])
    op.create_index('ix_restaurant_reviews_order_id', 'restaurant_reviews', ['order_id'], unique=True)
    op.create_index('ix_restaurant_reviews_user_id', 'restaurant_reviews', ['user_id'])


def downgrade() -> None:
    op.drop_table('restaurant_reviews')
    op.drop_table('order_status_history')
    op.drop_table('food_order_items')
    op.drop_table('food_orders')
    op.drop_table('cart_items')
    op.drop_table('carts')
    op.drop_table('menu_items')
    op.drop_table('menu_categories')
    op.drop_table('restaurant_bus_stop_associations')
    op.drop_table('restaurant_applications')
    op.drop_table('vendor_memberships')
    op.drop_table('restaurant_operating_hours')
    op.drop_table('restaurants')
