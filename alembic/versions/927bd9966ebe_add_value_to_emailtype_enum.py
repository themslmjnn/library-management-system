"""add_value_to_emailtype_enum

Revision ID: 927bd9966ebe
Revises: 423bfcac705e
Create Date: 2026-12-29 21:07:58.763593

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "927bd9966ebe"
down_revision: str | Sequence[str] | None = "423bfcac705e"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("ALTER TYPE emailtype ADD VALUE 'ACCOUNT_CREATED'")


def downgrade() -> None:
    """Downgrade schema."""
    pass
