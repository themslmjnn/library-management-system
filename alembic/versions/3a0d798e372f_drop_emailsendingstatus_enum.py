"""drop emailsendingstatus enum

Revision ID: 3a0d798e372f
Revises: f1873d669f76
Create Date: 2026-12-25 20:45:51.496845

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "3a0d798e372f"
down_revision: str | Sequence[str] | None = "f1873d669f76"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("DROP TYPE emailsendingstatus")


def downgrade() -> None:
    """Downgrade schema."""
    pass
