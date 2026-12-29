"""add_value_to_emailtype_enum

Revision ID: e9eb755d3840
Revises: 1facff326a10
Create Date: 2026-12-29 22:37:26.248432

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e9eb755d3840"
down_revision: str | Sequence[str] | None = "1facff326a10"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("ALTER TYPE emailtype ADD VALUE 'ADMIN_IDENTITY_OVERRIDE'")
    op.execute("ALTER TYPE emailtype ADD VALUE 'ADMIN_CREDENTIALS_OVERRIDE'")
    op.execute("ALTER TYPE emailtype ADD VALUE 'ADMIN_ACCOUNT_DEACTIVATED'")
    op.execute("ALTER TYPE emailtype ADD VALUE 'ADMIN_ACCOUNT_REACTIVATED'")


def downgrade() -> None:
    """Downgrade schema."""
    pass
