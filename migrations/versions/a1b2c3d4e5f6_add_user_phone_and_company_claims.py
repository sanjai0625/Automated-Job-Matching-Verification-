"""Add user phone verification and company claim/ownership fields

Revision ID: a1b2c3d4e5f6
Revises: 5dcfa2e90f23
Create Date: 2025-12-02 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a1b2c3d4e5f6'
down_revision = '5dcfa2e90f23'
branch_labels = None
depends_on = None


def upgrade():
    # Alter users table
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('phone_number', sa.String(length=30), nullable=True))
        batch_op.add_column(sa.Column('phone_verified', sa.Boolean(), nullable=False, server_default=sa.text('0')))
        batch_op.add_column(sa.Column('phone_verified_at', sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column('phone_otp', sa.String(length=10), nullable=True))
        batch_op.add_column(sa.Column('phone_otp_expires_at', sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column('aadhaar_phone_verified', sa.Boolean(), nullable=False, server_default=sa.text('0')))
        batch_op.add_column(sa.Column('aadhaar_phone_verified_at', sa.DateTime(), nullable=True))

    # Alter companies table
    with op.batch_alter_table('companies', schema=None) as batch_op:
        batch_op.add_column(sa.Column('owner_id', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('is_verified', sa.Boolean(), nullable=False, server_default=sa.text('0')))
        batch_op.add_column(sa.Column('claim_token', sa.String(length=128), nullable=True))
        batch_op.add_column(sa.Column('claim_token_expires_at', sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column('claim_requested_by_id', sa.Integer(), nullable=True))
        # Create foreign keys for owner_id and claim_requested_by_id
        batch_op.create_foreign_key('fk_companies_owner_id_users', 'users', ['owner_id'], ['id'])
        batch_op.create_foreign_key('fk_companies_claim_requested_by_users', 'users', ['claim_requested_by_id'], ['id'])


def downgrade():
    # Reverse operations
    with op.batch_alter_table('companies', schema=None) as batch_op:
        batch_op.drop_constraint('fk_companies_claim_requested_by_users', type_='foreignkey')
        batch_op.drop_constraint('fk_companies_owner_id_users', type_='foreignkey')
        batch_op.drop_column('claim_requested_by_id')
        batch_op.drop_column('claim_token_expires_at')
        batch_op.drop_column('claim_token')
        batch_op.drop_column('is_verified')
        batch_op.drop_column('owner_id')

    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('aadhaar_phone_verified_at')
        batch_op.drop_column('aadhaar_phone_verified')
        batch_op.drop_column('phone_otp_expires_at')
        batch_op.drop_column('phone_otp')
        batch_op.drop_column('phone_verified_at')
        batch_op.drop_column('phone_verified')
        batch_op.drop_column('phone_number')
