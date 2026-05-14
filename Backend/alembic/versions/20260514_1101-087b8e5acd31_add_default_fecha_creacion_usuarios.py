"""add default fecha_creacion usuarios

Revision ID: 087b8e5acd31
Revises: 1290d48dd891
Create Date: 2026-05-14 11:01:27.812601

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '087b8e5acd31'
down_revision: Union[str, Sequence[str], None] = '1290d48dd891'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute("""
        UPDATE usuarios
        SET fecha_creacion = NOW()
        WHERE fecha_creacion IS NULL
    """)

    op.alter_column(
        'usuarios',
        'fecha_creacion',
        existing_type=sa.DateTime(timezone=True),
        nullable=False,
        server_default=sa.text('NOW()')
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column(
        'usuarios',
        'fecha_creacion',
        existing_type=sa.DateTime(timezone=True),
        nullable=True,
        server_default=None
    )
