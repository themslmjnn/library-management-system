"""rename_user_sessions_table

Revision ID: 443f73c01721
Revises: d38c66708da3
Create Date: 2026-10-29 10:47:40.466444

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "443f73c01721"
down_revision: str | Sequence[str] | None = "d38c66708da3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.rename_table("users_sessions", "user_auth")


def downgrade() -> None:
    """Downgrade schema."""
    op.rename_table("user_auth", "users_sessions")
