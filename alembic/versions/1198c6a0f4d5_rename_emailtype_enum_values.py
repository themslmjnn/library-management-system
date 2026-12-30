"""rename_emailtype_enum_values

Revision ID: 1198c6a0f4d5
Revises: e9eb755d3840
Create Date: 2026-12-30 14:06:21.140980

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "1198c6a0f4d5"
down_revision: str | Sequence[str] | None = "e9eb755d3840"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute(
        "ALTER TYPE emailtype RENAME VALUE 'ADMIN_ACCOUNT_DEACTIVATED' TO 'ACCOUNT_DEACTIVATED'"
    )
    op.execute(
        "ALTER TYPE emailtype RENAME VALUE 'ADMIN_ACCOUNT_REACTIVATED' TO 'ACCOUNT_REACTIVATED'"
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute(
        "ALTER TYPE emailtype RENAME VALUE 'ACCOUNT_DEACTIVATED' TO 'ADMIN_ACCOUNT_DEACTIVATED'"
    )
    op.execute(
        "ALTER TYPE emailtype RENAME VALUE 'ACCOUNT_REACTIVATED' TO 'ADMIN_ACCOUNT_REACTIVATED'"
    )
