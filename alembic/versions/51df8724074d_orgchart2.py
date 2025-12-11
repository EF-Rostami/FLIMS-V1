"""orgchart2

Revision ID: 51df8724074d
Revises: db58378c39ec
Create Date: 2025-12-10 11:43:10.102605

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '51df8724074d'
down_revision: Union[str, None] = 'db58378c39ec'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
