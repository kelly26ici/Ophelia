from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

from ophelia.config import Settings


def create_pool(settings: Settings) -> AsyncConnectionPool:
    return AsyncConnectionPool(
        conninfo=str(settings.database.url),
        min_size=settings.database.pool_min_size,
        max_size=settings.database.pool_max_size,
        open=False,
        kwargs={
            "autocommit": True,
            "prepare_threshold": 0,
            "row_factory": dict_row,
        },
    )
