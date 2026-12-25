"""drop emailtype enum

Revision ID: f1873d669f76
Revises: f44fcd16e5f2
Create Date: 2026-12-25 20:42:00.893100

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f1873d669f76"
down_revision: str | Sequence[str] | None = "f44fcd16e5f2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("DROP TYPE emailtype")


def downgrade() -> None:
    """Downgrade schema."""
    pass
