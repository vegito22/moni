"""add asset_value_history table

Revision ID: 10a65020bc62
Revises: 34509a11fe08
Create Date: 2026-01-30 08:11:22.262079

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '10a65020bc62'
down_revision: Union[str, Sequence[str], None] = '34509a11fe08'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('assetvaluehistory',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.VARCHAR(), nullable=False),
    sa.Column('total_value', sa.Float(), nullable=False),
    sa.Column('captured_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('assetvaluehistory')
