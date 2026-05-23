"""Move wind data

Revision ID: 76c5ccbbbd07
Revises: 8eaa5b4661ea
Create Date: 2026-05-23 16:52:02.379033

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '76c5ccbbbd07'
down_revision: Union[str, Sequence[str], None] = '8eaa5b4661ea'
branch_labels = None
depends_on = None


from alembic import op

def upgrade() -> None:
    op.execute("""
        INSERT INTO wind_data (weather_id, wind_degree, wind_kph, wind_direction)
        SELECT id, wind_degree, wind_kph, wind_direction
        FROM weather
    """)


def downgrade() -> None:
    op.execute("DELETE FROM wind_data")