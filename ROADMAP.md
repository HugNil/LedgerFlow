# LedgerFlow roadmap

The goal is a small, well-tested API built through understandable changes. This roadmap does not authorize implementation. Work on one issue at a time, using an issue branch and a reviewed pull request. Never commit or merge without explicit owner approval.

## Milestones

| Milestone | Small increments | Completion evidence |
| --- | --- | --- |
| 0. Planning | README, development guidelines, roadmap, issue drafts | Owner reviews the planning documents |
| 1. Project foundation | Tooling; CI; local PostgreSQL; migrations and account model | Reproducible checks and database setup |
| 2. Accounts | Create account; retrieve account; development seed script | Each operation tested independently; seeded funds available locally |
| 3. Transfer correctness | Atomic transfer service; idempotency and concurrent retry handling; transfer HTTP endpoint | PostgreSQL tests prove rollback, no overspending, and no duplicate transfers |
| 4. MVP handoff | Application container; full CI integration; verified walkthrough and review | Clean local setup and reviewed end-to-end demonstration |

These are milestones, not single implementation issues. Split each increment further if it cannot be reviewed comfortably. Python tooling for issue #1 is implemented locally and awaiting owner review; the remaining implementation items are pending. Milestone 1 is not complete.

For milestone 3, implement and test the internal transfer service before exposing its HTTP endpoint. The atomic-transfer issue must include account locking and concurrent-overspending tests. The following idempotency issue adds the key constraint and duplicate-request handling. Expose `POST /transfers` only once both guarantees are tested. This sequencing keeps intermediate work independently testable without publishing an incomplete payment API.

CI starts with tooling checks and expands to PostgreSQL integration tests as database behavior is introduced. Test reliability and isolation are part of each issue, not deferred cleanup work.

## First five issue plans

The numbers below indicate proposed order. The first plan is tracked in [GitHub issue #1](https://github.com/HugNil/LedgerFlow/issues/1); subsequent entries remain planning references rather than assertions about GitHub issue numbers.

### 1. Establish Python tooling and verification commands

**Goal:** make the development environment reproducible before adding application behavior.

**Scope:** select and document a supported Python version; configure project dependencies, pytest, pytest-cov, and Ruff; choose a simple reproducible dependency workflow. Include the approved stack's Python packages without creating API endpoints or database models.

**Acceptance criteria**

- [ ] The supported Python version and dependency installation process are documented.
- [ ] Runtime and development dependencies are clearly distinguished and reproducibly installable.
- [ ] Ruff linting and formatting configuration is present, with documented commands that run successfully.
- [ ] pytest and coverage configuration is ready, with the intended unit/integration test layout documented.
- [ ] The absence of application tests is stated explicitly; do not add meaningless tests to force a green result. Document pytest's no-tests behavior at this stage.
- [ ] A fresh environment can follow the documented installation and tooling checks.
- [ ] No application features, endpoints, or database schema are introduced.

**Verification:** follow the setup instructions in a clean virtual environment and record command outcomes in the pull request.

**Dependencies:** approved planning documents.

### 2. Add the initial GitHub Actions quality pipeline

**Goal:** make review checks repeatable for every pull request.

**Scope:** configure CI using the Python version and dependency workflow from issue 1.

**Acceptance criteria**

- [ ] The workflow runs on pull requests and pushes to the repository's default branch.
- [ ] CI installs dependencies and runs Ruff lint and format checks.
- [ ] CI runs pytest with coverage when tests are present.
- [ ] During the temporary no-tests stage, any skipped test execution is explicit in the job output. Do not mask actual test failures or broadly ignore pytest exit codes.
- [ ] CI documents how to reproduce its checks locally and needs no application secrets.
- [ ] An authorized pull request run demonstrates successful execution; a temporary lint violation demonstrates failure and is removed before completion.

**Verification:** inspect GitHub Actions results and record the passing and intentional-failure checks in the pull request.

**Dependencies:** issue 1. Publishing the branch and pull request requires owner authorization.

### 3. Add a local PostgreSQL development environment

**Goal:** provide a repeatable database environment without adding account behavior.

**Scope:** Docker Compose for PostgreSQL, development configuration, synchronous SQLAlchemy engine/session lifecycle, and a connection integration test. Defer the application image until milestone 4.

**Acceptance criteria**

- [ ] The PostgreSQL image uses an explicit supported version, a health check, and a named development-data volume.
- [ ] Start, stop, connection, and intentional data-reset instructions are documented; the reset instructions clearly identify data deletion.
- [ ] Connection settings are configurable, with no committed secrets or production credentials.
- [ ] Database sessions close reliably, and failed transactions are not left open.
- [ ] A PostgreSQL integration test verifies connectivity using a separate test database and can run independently.
- [ ] GitHub Actions provisions PostgreSQL and runs the integration test with coverage; normal test failures fail CI.
- [ ] No account tables, seed data, or API endpoints are added.

**Verification:** start the database from the documented instructions and run the connection test locally and in CI.

**Dependencies:** issues 1 and 2.

### 4. Add Alembic migrations and the account model

**Goal:** define account persistence and database safeguards before exposing the API.

**Scope:** Alembic configuration, the initial account model, and a migration. Agree on concrete identifier and timestamp types in this issue; keep the account fields minimal.

**Acceptance criteria**

- [ ] The account schema contains a generated identifier, integer öre balance defaulting to zero, and a creation timestamp.
- [ ] The selected balance storage type and supported range are documented; a database constraint prevents negative balances.
- [ ] Alembic can upgrade an empty test database to the latest revision.
- [ ] The initial revision can be downgraded and reapplied on a disposable test database, with destructive behavior documented.
- [ ] Integration tests verify persistence, the zero default, and rejection of negative balances.
- [ ] Test fixtures isolate data; the migration and integration tests run in CI.
- [ ] No account HTTP endpoints or transfer schema are introduced.

**Verification:** run migration round-trip checks only against a disposable database, then execute the PostgreSQL tests.

**Dependencies:** issue 3.

### 5. Implement zero-balance account creation

**Goal:** deliver the first independently testable API feature.

**Scope:** minimal FastAPI application construction, account-creation schema and route, and a small service using the existing database setup. Do not add a retrieval endpoint or seed script in this issue.

**Acceptance criteria**

- [ ] `POST /accounts` returns HTTP 201 with the new account identifier, zero balance in öre, and creation timestamp.
- [ ] The request contract is documented; caller-supplied opening balances and unsupported fields are rejected with a validation error.
- [ ] Successful creation persists exactly one account; repeated independent creation requests generate distinct identifiers.
- [ ] A persistence failure does not leave a partially created account or expose internal database details in the response.
- [ ] PostgreSQL API integration tests verify successful creation, invalid input, and persistence-failure behavior with isolated fixtures.
- [ ] The endpoint is documented in generated OpenAPI and the README contains a verified local run and request example.
- [ ] Ruff and the complete current test suite pass locally and in CI, with coverage reported.
- [ ] No retrieval, funding, or transfer functionality is included.

**Verification:** run the API integration tests and manually follow the documented account-creation example against the local development database.

**Dependencies:** issue 4.

## Subsequent issue candidates

Draft detailed acceptance criteria only when approaching these increments:

1. Retrieve one account, including a clear not-found response.
2. Add development-only seeded accounts with simulated funds and documented repeat-run behavior.
3. Implement the internal atomic transfer service, including rollback, conservation of funds, consistent lock ordering, and concurrent-overspending tests.
4. Add persisted idempotency keys, exact successful retries, conflicting-payload behavior, and concurrent duplicate-request tests.
5. Expose the tested transfer service through `POST /transfers`, with strict amount validation and documented error responses.
6. Containerize the application and verify the full local setup.
7. Review the completed MVP and verify the README walkthrough, tests, and stated limitations.

Do not add out-of-scope features automatically after completing these items. Review the learning outcomes with the owner before proposing another development phase.
