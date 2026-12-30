"""rename_pending_emails_table

Revision ID: 7747bd72e822
Revises: 200dcf589ed7
Create Date: 2026-10-29 14:15:15.705990

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "7747bd72e822"
down_revision: str | Sequence[str] | None = "200dcf589ed7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.rename_table("pending_emails", "emails")


def downgrade() -> None:
    """Downgrade schema."""
    op.rename_table("emails", "pending_emails")
