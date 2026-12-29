"""drop_set_updated_at_trigger

Revision ID: 1facff326a10
Revises: 927bd9966ebe
Create Date: 2026-12-29 22:27:20.004423

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "1facff326a10"
down_revision: str | Sequence[str] | None = "927bd9966ebe"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("DROP TRIGGER IF EXISTS set_updated_at_users ON users")
    op.execute("DROP TRIGGER IF EXISTS set_updated_at_books ON books")
    op.execute("DROP TRIGGER IF EXISTS set_updated_at_inventories ON inventories")
    op.execute("DROP TRIGGER IF EXISTS set_updated_at_loans ON loans")

    op.execute("DROP FUNCTION IF EXISTS set_updated_at()")


def downgrade() -> None:
    """Downgrade schema."""
    pass
