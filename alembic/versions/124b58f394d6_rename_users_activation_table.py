"""rename_users_activation_table

Revision ID: 124b58f394d6
Revises: 88aed09cd6b8
Create Date: 2026-10-29 10:51:58.093664

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "124b58f394d6"
down_revision: str | Sequence[str] | None = "88aed09cd6b8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.rename_table("users_activation", "user_activations")


def downgrade() -> None:
    """Downgrade schema."""
    op.rename_table("user_activations", "users_activation")
