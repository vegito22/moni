"""Rename MISC category to OTHER

Revision ID: aff7dc3894f3
Revises: bca01c4350aa
Create Date: 2026-01-30 07:17:48.127158

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'aff7dc3894f3'
down_revision: Union[str, Sequence[str], None] = 'bca01c4350aa'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Rename legacy category values that no longer exist in CategoryEnum."""
    conn = op.get_bind()
    # SQLAlchemy stores enum NAMES (uppercase) in SQLite.
    # Only remap values that have no corresponding CategoryEnum member.
    renames = {
        "MISC": "OTHER",
        "Misc": "OTHER",
        "ENTERTAINMENT": "OTHER",
        "HEALTH": "OTHER",
        # Fix any title-case values back to uppercase enum names.
        "Coffee": "COFFEE",
        "Restaurants": "RESTAURANTS",
        "Groceries": "GROCERIES",
        "Utilities": "UTILITIES",
        "Transit": "TRANSIT",
        "Subscriptions": "SUBSCRIPTIONS",
        "Shopping": "SHOPPING",
        "Travel": "TRAVEL",
        "Fees": "FEES",
        "Other": "OTHER",
        "Insurance": "INSURANCE",
    }
    for old, new in renames.items():
        conn.execute(
            sa.text("UPDATE 'transaction' SET category = :new WHERE category = :old"),
            {"old": old, "new": new},
        )


def downgrade() -> None:
    """No-op: cannot reliably reverse many-to-one renames."""
    pass
