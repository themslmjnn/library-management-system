"""rename_activation_fields

Revision ID: 8fc766304f45
Revises: e45011fa64fb
Create Date: 2026-10-29 10:57:16.866406

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "8fc766304f45"
down_revision: str | Sequence[str] | None = "e45011fa64fb"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column(
        "user_activations",
        "account_activation_code_hash",
        new_column_name="activation_code_hash",
    )
    op.alter_column(
        "user_activations",
        "account_activation_code_expires_at",
        new_column_name="activation_code_expires_at",
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(
        "user_activations",
        "activation_code_hash",
        new_column_name="account_activation_code_hash",
    )
    op.alter_column(
        "user_activations",
        "activation_code_expires_at",
        new_column_name="account_activation_code_expires_at",
    )
