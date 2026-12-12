import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy.orm import Session

from app.config import test_database_url
from app.db import create_database_engine


@pytest.fixture(scope="session")
def engine():
    url = test_database_url()
    command.upgrade(Config("alembic.ini", ini_section="test"), "head")
    engine = create_database_engine(url)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def session(engine):
    # Keep even session.commit() inside a rollback-only outer transaction.
    with engine.connect() as connection:
        transaction = connection.begin()
        try:
            with Session(
                connection, join_transaction_mode="create_savepoint"
            ) as session:
                yield session
        finally:
            transaction.rollback()
