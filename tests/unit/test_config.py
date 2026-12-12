import pytest

from app import config
from app.config import database_url


def test_missing_configuration(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(ValueError, match="Set DATABASE_URL"):
        database_url()


@pytest.mark.parametrize(
    "value", ["sqlite:///test.db", "postgresql+psycopg://localhost"]
)
def test_rejects_wrong_driver_or_missing_database(monkeypatch, value):
    monkeypatch.setenv("DATABASE_URL", value)
    with pytest.raises(ValueError, match="must use postgresql"):
        database_url()


def test_reads_configured_url(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://localhost/ledgerflow")
    assert database_url().database == "ledgerflow"


def test_rejects_development_database_for_tests(monkeypatch):
    monkeypatch.setenv("TEST_DATABASE_URL", "postgresql+psycopg://localhost/ledgerflow")
    with pytest.raises(ValueError, match="must target ledgerflow_test"):
        config.test_database_url()
