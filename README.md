# LedgerFlow

LedgerFlow is a planned backend API for simulated payments between accounts. It is a software engineering portfolio project focused on correctness, maintainability, and a professional development workflow relevant to junior backend roles in banking and fintech.

**Status:** PostgreSQL, account persistence and Alembic migrations are implemented. HTTP endpoints are still planned.

## Project goals

- Learn to deliver small changes through GitHub Issues, branches, pull requests, and code review.
- Test important business rules and database guarantees.
- Explain design decisions and tradeoffs in documentation and pull requests.
- Use Codex as a development assistant while the project owner understands, reviews, and approves changes.

This project uses simulated funds. It is not a production payment service or suitable for real financial transactions.

## Approved MVP

| Operation | Planned endpoint | Behavior |
| --- | --- | --- |
| Create an account | `POST /accounts` | Create an account with a zero balance |
| Retrieve an account | `GET /accounts/{account_id}` | Return account details and current balance |
| Transfer funds | `POST /transfers` | Atomically transfer funds between two accounts |

A development-only seed script will create accounts with simulated funds. The public account-creation endpoint will not accept an opening balance. Exact request and response schemas will be agreed in the relevant issues before implementation.

### Business rules

- SEK is the only supported currency. Amounts and balances use integer öre: `100` means SEK 1.00. Floating-point money is not accepted.
- A transfer amount must be a positive integer; fractional values and booleans must be rejected rather than coerced.
- Both accounts must exist and must be different.
- Account balances cannot become negative.
- Debit, credit, and creation of the successful transfer record must commit together or roll back together.
- Concurrent transfers cannot spend the same available funds twice.
- Every transfer request requires an idempotency key. Retrying a successful request with the same key and transfer details returns the original result without moving funds again. Reusing the key with different details returns a conflict.
- Only successful transfers reserve a key in the MVP. A failed transfer leaves no balance changes or successful transfer record; a later retry is evaluated again.

Each successful transfer has an immutable record containing its identifier, source account, destination account, amount, idempotency key, and timestamp. There will be no API to edit or delete transfer records.

### Out of scope

Authentication, real payment providers, multiple currencies, fees, refunds, scheduled payments, transaction-history endpoints, a frontend, and deployment infrastructure are excluded. Do not expose the unauthenticated MVP publicly.

A full double-entry ledger is also excluded. The initial model stores account balances and successful transfer records. Seeded opening funds are development fixtures, not a complete accounting history. This keeps the learning scope manageable without claiming production accounting capabilities.

## Technology choices

| Technology | Purpose |
| --- | --- |
| Python and FastAPI | Application and HTTP API |
| PostgreSQL | Persistent data, constraints, transactions, and row locking |
| SQLAlchemy | Database models and synchronous database sessions |
| Alembic | Versioned database migrations |
| pytest and pytest-cov | Automated tests and coverage reporting |
| Ruff | Linting and formatting |
| Docker and Compose | Reproducible local application and database environment |
| GitHub Actions | Automated pull request checks |

Python 3.14 is the supported minor version; `.python-version` pins the verified patch release, 3.14.10. Python 3.14 is in the [supported bugfix phase](https://devguide.python.org/versions/).

## Development setup

Install **uv 0.13.13** using the [official installation instructions](https://docs.astral.sh/uv/getting-started/installation/). The Windows x64 release archive is also available on the [versioned release page](https://github.com/astral-sh/uv/releases/tag/0.13.13); extract it and add the directory containing `uv.exe` to PATH. No separate Python installation is required.

From the repository root (the directory containing `pyproject.toml`), run:

```powershell
uv --version
uv python install
uv sync --locked
uv run --locked python --version
```

`uv sync --locked` creates `.venv` and installs runtime and development dependencies from `uv.lock`. Activation is unnecessary when using `uv run`. The lockfile records exact direct and transitive dependency versions and artifact hashes; `--locked` rejects an outdated lockfile instead of silently changing it. Keep `uv.lock` in version control. See [uv locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/).

`pyproject.toml` separates runtime dependencies (FastAPI, Uvicorn, SQLAlchemy, Psycopg and Alembic) from the `dev` group (Ruff, pytest and pytest-cov). Psycopg's binary distribution avoids a local compiler/libpq setup. This is an unpackaged application project: dependencies are installed, but no application package or build backend is needed yet.

For a runtime-only environment, use `uv sync --locked --no-dev`. Run `uv sync --locked` again to restore development tools.

### Verification commands

```powershell
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --env-file .env --locked pytest
```

The test suite includes configuration unit tests and PostgreSQL integration tests for connectivity, rollback and account persistence. Create `.env` and start the test database as described below before running the full suite. Missing test configuration fails the integration tests; it is never silently skipped.

```powershell
uv run --env-file .env --locked pytest --cov --cov-report=term-missing
```

Coverage reports branches and missing lines for `app/`; no percentage threshold is imposed. Run configuration tests alone without a database or `.env` using `uv run --locked pytest tests/unit`.

### Local PostgreSQL

Install Docker Desktop with the Linux container engine and Compose v2. Both services use the explicitly versioned official `postgres:17.9-bookworm` image. Only loopback ports are published.

From the repository root, create your local configuration once (skip copying if `.env` already exists):

```powershell
Copy-Item .env.example .env
```

Generate a password with `[guid]::NewGuid().ToString('N')` and replace all three `CHANGE_ME` placeholders in `.env` with that same value. `.env.example` contains placeholders only and can be committed; `.env` contains your local password and is ignored by Git. Then start the development database:

```powershell
docker compose up -d --wait db
docker compose exec db psql -U ledgerflow -d ledgerflow -c "SELECT current_database();"
```

Docker Compose reads `.env` automatically. Python reads the variables supplied by `uv run --env-file .env`; the application does not load files itself. Existing shell environment variables take precedence, so remove stale overrides if connection settings differ. PostgreSQL initializes credentials only on first startup of an empty volume: keep the same password in `.env` when reusing the development volume. Editing `.env` alone does not change an existing database password.

The development database is `ledgerflow`; its named Compose volume is `ledgerflow_development-data`. To stop without deleting it, run `docker compose stop db`. Restart with `docker compose up -d --wait db`. `docker compose down` removes containers and networks but retains the development volume.

Start the separate disposable test service and run the integration test independently:

```powershell
docker compose --profile test up -d --wait test-db
uv run --env-file .env --locked pytest tests/integration/test_database.py -q
uv run --env-file .env --locked pytest --cov --cov-report=term-missing
```

`test-db` uses its own container, credentials, port, and database named `ledgerflow_test`. Its data lives in temporary memory-backed storage and is discarded when the container stops. Tests require that database name and never fall back to `DATABASE_URL`. The integration fixture applies migrations before testing. Each account test runs inside an outer transaction that rolls back after the test, even when the session commits a savepoint. Stop both services with `docker compose --profile test down`.

Edit `POSTGRES_PORT` (default 5432) or `TEST_POSTGRES_PORT` (default 5433) in `.env` before starting Compose if needed, and update the corresponding connection URL in that file. The Python settings accept only `postgresql+psycopg` URLs with a database name. Percent-encode special characters in manually chosen URL passwords; the generated hexadecimal password needs no encoding.

**Intentional development reset:** `docker compose --profile test down --volumes` permanently deletes the entire `ledgerflow_development-data` volume, including all development database contents. It also stops the disposable test database and discards its data. Run it only when you intend that deletion, then recreate the services with the start commands above. It does not target external PostgreSQL databases.

### Accounts and migrations

PostgreSQL generates each account's UUID primary key with `gen_random_uuid()`. UUIDs take more space than sequential integers but can be generated without a shared sequence. All three columns are required.

- `balance` is a signed `BIGINT` in integer öre. SEK 10 is stored as `1000`. The database defaults to zero and enforces `balance >= 0`, giving a range of 0 through 9,223,372,036,854,775,807 öre.
- `created_at` is a `TIMESTAMPTZ` set by PostgreSQL's `now()` at transaction start. PostgreSQL stores the instant in UTC and displays it in the session time zone. Python receives a timezone-aware datetime.

Apply pending revisions to the running development database (`DATABASE_URL`) from the project root.

```powershell
uv run --env-file .env --locked alembic upgrade head
```

**Data loss warning** — Downgrading to base drops the accounts table and permanently deletes every account and balance. Upgrading again recreates an empty table. Run this sequence only on the disposable test service. Keep `-n test` on every command to select `TEST_DATABASE_URL` and enforce the database name `ledgerflow_test`.

```powershell
docker compose --profile test up -d --wait test-db
uv run --env-file .env --locked alembic -n test upgrade head
uv run --env-file .env --locked alembic -n test downgrade base
uv run --env-file .env --locked alembic -n test upgrade head
uv run --env-file .env --locked alembic -n test check
```

### Database lifecycle

`app/config.py` reads `DATABASE_URL` explicitly; importing modules opens no connections. `app/db.py` creates a synchronous engine and session factory. The caller disposes the engine at application shutdown. Use `with factory() as session` to close each session reliably and roll back unfinished work. Services own transaction boundaries using `with session.begin()` to commit on success or roll back on exceptions. The session factory never commits implicitly. This follows the [SQLAlchemy session lifecycle](https://docs.sqlalchemy.org/en/20/orm/session_basics.html).

### GitHub Actions checks

[quality.yml](.github/workflows/quality.yml) provisions PostgreSQL 17.9 on an Ubuntu runner, installs locked dependencies, runs both Ruff checks, exercises the migration sequence above, and executes pytest with coverage. It uses a fresh `ledgerflow_test` database with trust authentication only inside the disposable CI environment, requiring no stored application secrets. Local Compose requires a password. Test failures and zero-test runs now fail CI; the previous initial-setup skip is removed.

### Updating dependencies

Use `uv add <package>` for runtime dependencies and `uv add --dev <package>` for development dependencies. To intentionally update an existing dependency within its constraints, use `uv lock --upgrade-package <package>`, then `uv sync --locked` and the verification commands. Review changes to both `pyproject.toml` and `uv.lock`. Update `.python-version` explicitly when adopting a new Python patch release.

### Verified environment

On 2026-12-09, setup was verified in a fresh Windows x64 virtual environment using uv 0.13.13 and Python 3.14.10. Locked installation, runtime dependency imports, Ruff linting and formatting checks succeeded. Both pytest commands collected zero tests (exit 5), with the warnings described above. Linux and macOS have not been verified.

On 2026-12-11, issue #3 was verified on Windows with Docker Desktop Linux containers: Compose configuration validation, the standalone PostgreSQL integration file (3 passed), the full suite (7 passed, 100% coverage of the small current `app` modules), and both Ruff checks passed. Development startup, SQL connectivity, stop/restart, and volume reset were exercised using a separate temporary Compose project and port. That temporary volume was removed; the test service was stopped. GitHub CI has not yet been run for this change. A temporary `UV_CACHE_DIR` override was needed for this agent sandbox's cache permissions.

## Architecture

Use one application and one database. The structure is introduced incrementally. `app/config.py`, `app/db.py`, `app/models.py`, migrations and tests exist. API and service modules remain planned.

```text
app/
  main.py          # Application construction
  config.py        # Configuration
  db.py            # Engine and session lifecycle
  models.py        # SQLAlchemy persistence models
  schemas/         # Request and response schemas
  api/             # HTTP routes and error mapping
  services/        # Business rules and transaction boundaries
migrations/       # Alembic revisions
scripts/          # Development seed tooling
tests/
  unit/
  integration/
.github/workflows/
```

Routes validate HTTP input and translate outcomes into responses. Services implement business rules and explicitly own transaction boundaries. SQLAlchemy models and database constraints protect persisted data. Services may use SQLAlchemy directly; no repository layer, generic service framework, or dependency-injection framework is needed.

Synchronous sessions keep database behavior easier to follow. Transfer processing will lock both accounts in a consistent identifier order to reduce deadlocks, then check funds and update both balances inside one transaction. Database constraints provide an additional safeguard against invalid balances and duplicate idempotency keys.

A unique key constraint alone does not define retry behavior. The transfer implementation must also handle concurrent requests with the same key and return the committed result or a conflict without duplicate balance changes.

## Testing and quality

Use focused unit tests for business logic where useful and PostgreSQL integration tests for persistence, constraints, transaction rollback, locking, and idempotency. SQLite is not a substitute for testing PostgreSQL concurrency behavior.

Tests must create their own data and run independently of the seed script, execution order, and other tests. Cover successful operations as well as insufficient funds, invalid amounts, missing accounts, self-transfers, repeated requests, and concurrent requests.

The CI workflow runs Ruff lint and format checks plus pytest with coverage against PostgreSQL. Coverage helps identify gaps; meaningful assertions and financial invariants matter more than an arbitrary percentage target. Local setup and verification commands are documented above.

## Development workflow

1. Select one small issue and agree on its acceptance criteria.
2. Create a short-lived branch such as `codex/12-create-account`.
3. Implement only that issue, including relevant tests and documentation.
4. Run the applicable checks and inspect the diff.
5. With owner approval, commit and push changes and open a draft pull request linked to the issue.
6. Review behavior, tests, and important decisions. The owner approves merging separately.

Codex must never commit or merge without explicit owner approval, and must not add unrequested features. Understanding and code quality take priority over speed.

See [AGENTS.md](AGENTS.md) for development instructions and [ROADMAP.md](ROADMAP.md) for milestones and the first five issue drafts.

## License

See [LICENSE](LICENSE).
