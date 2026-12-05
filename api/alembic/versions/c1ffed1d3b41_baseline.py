"""baseline

Revision ID: c1ffed1d3b41
Revises: 
Create Date: 2026-12-05 11:29:45.987936

"""
from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = 'c1ffed1d3b41'
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""


def downgrade() -> None:
    """Downgrade schema."""
