"""Explicit database configuration; importing this module opens no connections."""

import os

from sqlalchemy.engine import URL, make_url


def database_url(variable: str = "DATABASE_URL") -> URL:
    value = os.environ.get(variable)
    if not value:
        raise ValueError(f"Set {variable} to a PostgreSQL connection URL")
    url = make_url(value)
    if url.drivername != "postgresql+psycopg" or not url.database:
        raise ValueError(f"{variable} must use postgresql+psycopg and name a database")
    return url
