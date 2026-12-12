import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app.db import create_session_factory


def test_connectivity(engine):
    factory = create_session_factory(engine)
    with factory() as session:
        assert session.scalar(text("SELECT current_database()")) == "ledgerflow_test"
        assert session.scalar(text("SELECT 1")) == 1
    assert engine.pool.checkedout() == 0


def test_failed_transaction_rolls_back_and_releases_connection(engine):
    factory = create_session_factory(engine)
    with factory() as session:
        with pytest.raises(DBAPIError), session.begin():
            session.execute(text("CREATE TEMP TABLE rollback_probe (value integer)"))
            session.execute(text("SELECT 1 / 0"))
        assert (
            session.scalar(text("SELECT to_regclass('pg_temp.rollback_probe')")) is None
        )
        assert session.scalar(text("SELECT 1")) == 1
    assert engine.pool.checkedout() == 0


def test_session_close_rolls_back_uncommitted_work(engine):
    factory = create_session_factory(engine)
    with factory() as session:
        session.execute(text("CREATE TEMP TABLE close_probe (value integer)"))
    assert engine.pool.checkedout() == 0
    with factory() as session:
        assert session.scalar(text("SELECT to_regclass('pg_temp.close_probe')")) is None
