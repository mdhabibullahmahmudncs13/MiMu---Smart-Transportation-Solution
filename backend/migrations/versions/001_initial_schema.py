"""initial_schema_12_tables

Revision ID: 001_initial_schema
Revises:
Create Date: 2026-11-20 21:18:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. users
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=120), nullable=False),
        sa.Column('phone', sa.String(length=20), nullable=False),
        sa.Column('email', sa.String(length=120), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('role', sa.Enum('rider', 'driver', 'owner', 'business', 'admin', name='userrole'), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, default=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
        sa.UniqueConstraint('phone')
    )

    # 2. driver_profiles
    op.create_table(
        'driver_profiles',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('license_no', sa.String(length=60), nullable=False),
        sa.Column('status', sa.Enum('pending', 'approved', 'rejected', name='verificationstatus'), nullable=False, server_default='pending'),
        sa.Column('is_online', sa.Boolean(), nullable=False, default=False),
        sa.Column('last_lat', sa.DECIMAL(precision=9, scale=6), nullable=True),
        sa.Column('last_lng', sa.DECIMAL(precision=9, scale=6), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id')
    )
    op.create_index('idx_driver_online_status', 'driver_profiles', ['is_online', 'status'])

    # 3. vehicles
    op.create_table(
        'vehicles',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('owner_id', sa.Integer(), nullable=False),
        sa.Column('type', sa.Enum('bike', 'car', 'bus', 'truck', 'industrial', name='vehicletype'), nullable=False),
        sa.Column('plate_no', sa.String(length=30), nullable=False),
        sa.Column('capacity', sa.SmallInteger(), nullable=True),
        sa.Column('status', sa.Enum('pending', 'approved', 'rejected', 'inactive', name='vehiclestatus'), nullable=False, server_default='pending'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['owner_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('plate_no')
    )

    # 4. documents
    op.create_table(
        'documents',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('vehicle_id', sa.Integer(), nullable=True),
        sa.Column('doc_type', sa.String(length=60), nullable=False),
        sa.Column('file_url', sa.String(length=500), nullable=False),
        sa.Column('status', sa.Enum('pending', 'approved', 'rejected', name='doc_verificationstatus'), nullable=False, server_default='pending'),
        sa.Column('reject_reason', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['vehicle_id'], ['vehicles.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )

    # 5. rides
    op.create_table(
        'rides',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('rider_id', sa.Integer(), nullable=False),
        sa.Column('driver_id', sa.Integer(), nullable=True),
        sa.Column('vehicle_id', sa.Integer(), nullable=True),
        sa.Column('pickup_lat', sa.DECIMAL(precision=9, scale=6), nullable=False),
        sa.Column('pickup_lng', sa.DECIMAL(precision=9, scale=6), nullable=False),
        sa.Column('pickup_label', sa.String(length=255), nullable=True),
        sa.Column('dest_lat', sa.DECIMAL(precision=9, scale=6), nullable=False),
        sa.Column('dest_lng', sa.DECIMAL(precision=9, scale=6), nullable=False),
        sa.Column('dest_label', sa.String(length=255), nullable=True),
        sa.Column('vehicle_type', sa.Enum('bike', 'car', 'bus', 'truck', 'industrial', name='ride_vehicletype'), nullable=False),
        sa.Column('fare', sa.DECIMAL(precision=12, scale=2), nullable=True),
        sa.Column('status', sa.Enum('requested', 'accepted', 'in_progress', 'completed', 'cancelled', name='ridestatus'), nullable=False, server_default='requested'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['driver_id'], ['users.id']),
        sa.ForeignKeyConstraint(['rider_id'], ['users.id']),
        sa.ForeignKeyConstraint(['vehicle_id'], ['vehicles.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_ride_rider_status', 'rides', ['rider_id', 'status'])
    op.create_index('idx_ride_driver_status', 'rides', ['driver_id', 'status'])

    # 6. ride_locations
    op.create_table(
        'ride_locations',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('ride_id', sa.Integer(), nullable=False),
        sa.Column('lat', sa.DECIMAL(precision=9, scale=6), nullable=False),
        sa.Column('lng', sa.DECIMAL(precision=9, scale=6), nullable=False),
        sa.Column('recorded_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['ride_id'], ['rides.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_rloc_ride_time', 'ride_locations', ['ride_id', 'recorded_at'])

    # 7. rental_jobs
    op.create_table(
        'rental_jobs',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('business_id', sa.Integer(), nullable=False),
        sa.Column('vehicle_type', sa.Enum('bus', 'truck', 'industrial', name='rental_vehicletype'), nullable=False),
        sa.Column('route_or_site', sa.String(length=255), nullable=False),
        sa.Column('start_date', sa.Date(), nullable=False),
        sa.Column('details', sa.Text(), nullable=True),
        sa.Column('status', sa.Enum('open', 'quoted', 'confirmed', 'in_progress', 'completed', 'cancelled', name='jobstatus'), nullable=False, server_default='open'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['business_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_job_type_status', 'rental_jobs', ['vehicle_type', 'status'])

    # 8. quotes
    op.create_table(
        'quotes',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('job_id', sa.Integer(), nullable=False),
        sa.Column('owner_id', sa.Integer(), nullable=False),
        sa.Column('vehicle_id', sa.Integer(), nullable=False),
        sa.Column('price', sa.DECIMAL(precision=12, scale=2), nullable=False),
        sa.Column('status', sa.Enum('pending', 'accepted', 'declined', name='quotestatus'), nullable=False, server_default='pending'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['job_id'], ['rental_jobs.id']),
        sa.ForeignKeyConstraint(['owner_id'], ['users.id']),
        sa.ForeignKeyConstraint(['vehicle_id'], ['vehicles.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_quote_job_status', 'quotes', ['job_id', 'status'])

    # 9. bookings
    op.create_table(
        'bookings',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('job_id', sa.Integer(), nullable=False),
        sa.Column('quote_id', sa.Integer(), nullable=False),
        sa.Column('status', sa.Enum('pending', 'confirmed', 'in_progress', 'completed', 'cancelled', name='bookingstatus'), nullable=False, server_default='pending'),
        sa.Column('started_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('delivery_proof', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['job_id'], ['rental_jobs.id']),
        sa.ForeignKeyConstraint(['quote_id'], ['quotes.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('job_id'),
        sa.UniqueConstraint('quote_id')
    )

    # 10. payments
    op.create_table(
        'payments',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('booking_id', sa.Integer(), nullable=True),
        sa.Column('ride_id', sa.Integer(), nullable=True),
        sa.Column('amount', sa.DECIMAL(precision=12, scale=2), nullable=False),
        sa.Column('type', sa.Enum('ride_fare', 'rental_advance', 'rental_balance', name='paymenttype'), nullable=False),
        sa.Column('method', sa.String(length=30), nullable=False, server_default='simulated'),
        sa.Column('status', sa.Enum('pending', 'held', 'released', 'refunded', 'failed', name='paymentstatus'), nullable=False, server_default='pending'),
        sa.Column('platform_fee', sa.DECIMAL(precision=12, scale=2), nullable=False, server_default='0.00'),
        sa.Column('payout_amount', sa.DECIMAL(precision=12, scale=2), nullable=False, server_default='0.00'),
        sa.Column('checkout_token', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP')),
        sa.CheckConstraint('booking_id IS NOT NULL OR ride_id IS NOT NULL', name='chk_pay_ref'),
        sa.ForeignKeyConstraint(['booking_id'], ['bookings.id']),
        sa.ForeignKeyConstraint(['ride_id'], ['rides.id']),
        sa.PrimaryKeyConstraint('id')
    )

    # 11. ratings
    op.create_table(
        'ratings',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('from_user', sa.Integer(), nullable=False),
        sa.Column('to_user', sa.Integer(), nullable=False),
        sa.Column('ride_id', sa.Integer(), nullable=True),
        sa.Column('booking_id', sa.Integer(), nullable=True),
        sa.Column('score', sa.SmallInteger(), nullable=False),
        sa.Column('comment', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.CheckConstraint('booking_id IS NOT NULL OR ride_id IS NOT NULL', name='chk_rating_ref'),
        sa.CheckConstraint('score BETWEEN 1 AND 5', name='chk_rating_score'),
        sa.ForeignKeyConstraint(['booking_id'], ['bookings.id']),
        sa.ForeignKeyConstraint(['from_user'], ['users.id']),
        sa.ForeignKeyConstraint(['ride_id'], ['rides.id']),
        sa.ForeignKeyConstraint(['to_user'], ['users.id']),
        sa.PrimaryKeyConstraint('id')
    )

    # 12. notifications
    op.create_table(
        'notifications',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=120), nullable=False),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('is_read', sa.Boolean(), nullable=False, default=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_notif_user_unread', 'notifications', ['user_id', 'is_read'])


def downgrade() -> None:
    op.drop_table('notifications')
    op.drop_table('ratings')
    op.drop_table('payments')
    op.drop_table('bookings')
    op.drop_table('quotes')
    op.drop_table('rental_jobs')
    op.drop_table('ride_locations')
    op.drop_table('rides')
    op.drop_table('documents')
    op.drop_table('vehicles')
    op.drop_table('driver_profiles')
    op.drop_table('users')
