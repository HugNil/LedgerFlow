# LedgerFlow

LedgerFlow is a planned backend API for simulated payments between accounts. It is a software engineering portfolio project focused on correctness, maintainability, and a professional development workflow relevant to junior backend roles in banking and fintech.

**Status:** planning only. The API, database schema, tests, containers, and CI pipeline have not been implemented. There are no runnable setup commands yet.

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

Dependency versions and supported Python version will be selected and documented during the tooling issue.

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

CI will run Ruff lint and format checks plus pytest with coverage reporting. Coverage helps identify gaps; meaningful assertions and financial invariants matter more than an arbitrary percentage target. Setup and verification commands will be documented when they exist and have been verified.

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
