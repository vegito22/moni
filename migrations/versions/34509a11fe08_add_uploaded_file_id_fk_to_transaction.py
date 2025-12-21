"""add uploaded_file_id fk to transaction

Revision ID: 34509a11fe08
Revises: aff7dc3894f3
Create Date: 2026-01-30 07:52:58.395167

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '34509a11fe08'
down_revision: Union[str, Sequence[str], None] = 'aff7dc3894f3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table('transaction') as batch_op:
        batch_op.add_column(sa.Column('uploaded_file_id', sa.Integer(), nullable=True))
        batch_op.create_foreign_key('fk_transaction_uploaded_file', 'uploadedfile', ['uploaded_file_id'], ['id'])


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('transaction') as batch_op:
        batch_op.drop_constraint('fk_transaction_uploaded_file', type_='foreignkey')
        batch_op.drop_column('uploaded_file_id')
