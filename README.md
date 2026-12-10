# LedgerFlow

LedgerFlow is a planned backend API for simulated payments between accounts. It is a software engineering portfolio project focused on correctness, maintainability, and a professional development workflow relevant to junior backend roles in banking and fintech.

**Status:** Python tooling is configured. An initial CI workflow is prepared locally, pending verification on GitHub. The API, database schema, application tests, and containers have not been implemented.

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
uv run --locked pytest
```

There are **no application tests yet**. pytest collects zero tests and exits with code **5**, not a passing test result. Because `tests/` does not exist yet, pytest also warns that `testpaths` contains no files and searches the current directory. Do not hide this exit code or add placeholder tests. Ruff checks currently validate tooling configuration; no application Python code exists to lint.

Future tests belong in `tests/unit/` for isolated business logic and `tests/integration/` for PostgreSQL and API behavior. Introduce those directories with real tests. Strict pytest configuration and marker validation are enabled.

Coverage is configured for the future `app/` directory, including branch coverage and missing-line reporting. Once application code and tests exist, run:

```powershell
uv run --locked pytest --cov --cov-report=term-missing
```

Running coverage now also exits with code 5 and warns that `app` was not imported and no coverage data/report is available. There is no coverage percentage target.

### GitHub Actions checks

The workflow in [quality.yml](.github/workflows/quality.yml) runs on pull requests and pushes to `main`. It uses an Ubuntu runner, uv 0.13.13, Python from `.python-version`, and `uv sync --locked`. It requires no application secrets and only read access to repository contents.

To reproduce its checks locally after setup, run the two Ruff commands above, then this PowerShell block:

```powershell
uv run --locked pytest --collect-only -q
$collectionExit = $LASTEXITCODE
if ($collectionExit -eq 5) {
    Write-Output "No tests collected; test execution and coverage skipped during initial setup."
} elseif ($collectionExit -ne 0) {
    throw "Test collection failed (exit $collectionExit)."
} else {
    uv run --locked pytest --cov --cov-report=term-missing
    if ($LASTEXITCODE -ne 0) { throw "Tests failed (exit $LASTEXITCODE)." }
}
```

Only pytest's collection exit code 5 (no tests collected) is accepted as an explicit skip. Collection and configuration errors fail CI. Once tests are collected, the coverage run must exit successfully; even exit code 5 fails at that stage. Coverage appears in the job log. No placeholder tests or external coverage service are used.

A successful GitHub Actions run and a temporary lint violation that fails CI still need to be verified on an authorized pull request before issue #2 is complete.

### Updating dependencies

Use `uv add <package>` for runtime dependencies and `uv add --dev <package>` for development dependencies. To intentionally update an existing dependency within its constraints, use `uv lock --upgrade-package <package>`, then `uv sync --locked` and the verification commands. Review changes to both `pyproject.toml` and `uv.lock`. Update `.python-version` explicitly when adopting a new Python patch release.

### Verified environment

On 2026-12-09, setup was verified in a fresh Windows x64 virtual environment using uv 0.13.13 and Python 3.14.10. Locked installation, runtime dependency imports, Ruff linting and formatting checks succeeded. Both pytest commands collected zero tests (exit 5), with the warnings described above. Linux and macOS have not been verified.

## Architecture

Use one application and one database. The intended structure will be introduced incrementally; these directories do not exist yet.

```text
app/
  main.py          # Application construction
  config.py        # Configuration
  db.py            # Engine and session lifecycle
  models/          # SQLAlchemy persistence models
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

The initial CI workflow runs Ruff lint and format checks plus pytest with coverage reporting when tests are present. Coverage helps identify gaps; meaningful assertions and financial invariants matter more than an arbitrary percentage target. Local setup and verification commands are documented above.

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
