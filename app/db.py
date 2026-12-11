"""Synchronous database resources. Callers explicitly own transactions."""

from sqlalchemy import Engine, create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session, sessionmaker


def create_database_engine(url: URL) -> Engine:
    return create_engine(url, pool_pre_ping=True)


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    # Use `with factory() as session` to release connections and roll back any
    # unfinished transaction. Services use `with session.begin()` to commit.
    return sessionmaker(engine, expire_on_commit=False)
