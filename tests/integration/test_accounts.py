from uuid import UUID

import pytest
from psycopg.errors import CheckViolation
from sqlalchemy.exc import IntegrityError

from app.models import Account


def test_account_defaults(session):
    account = Account()
    session.add(account)
    session.flush()

    assert isinstance(account.id, UUID)
    assert account.balance == 0
    assert account.created_at.utcoffset() is not None


@pytest.mark.parametrize("balance", [1000, 2**63 - 1])
def test_account_persists_integer_ore(session, balance):
    account = Account(balance=balance)
    session.add(account)
    session.flush()
    account_id, created_at = account.id, account.created_at
    session.commit()
    session.expunge_all()

    stored = session.get(Account, account_id)
    assert stored.balance == balance
    assert stored.created_at == created_at


def test_database_rejects_negative_balance(session):
    session.add(Account(balance=-1))
    with pytest.raises(IntegrityError) as error:
        session.flush()
    assert isinstance(error.value.orig, CheckViolation)
    assert error.value.orig.diag.constraint_name == "ck_accounts_balance_nonnegative"
