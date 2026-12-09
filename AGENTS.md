# Development guidelines

## Purpose and current scope

LedgerFlow is a learning and portfolio project for a small simulated payment API. Read README.md and ROADMAP.md before making changes. Prioritize understanding, maintainability, and correctness over speed or feature count.

The current approved work is documentation and planning only. Do not generate application code, scaffolding, configuration, or additional files until the owner requests an implementation issue. The roadmap is a plan, not authorization to execute it.

## One issue at a time

- Work on one small issue with explicit acceptance criteria.
- Confirm the requested scope from the conversation and issue. Ask only when a material ambiguity prevents safe progress.
- Do not implement adjacent features or unrelated cleanup. Suggest follow-up issues instead.
- Keep changes small enough for the owner to understand and review.
- Explain important choices, alternatives, and practical tradeoffs in plain language.
- Do not introduce abstractions unless the current issue demonstrates a concrete need.

## Git and review

- Inspect the working tree and existing instructions before editing. Preserve unrelated changes.
- Use a short-lived branch for each implementation issue; default to `codex/<issue-number>-<short-description>`.
- Never commit or merge without explicit owner approval. Approval for a commit does not imply approval to merge.
- Do not push, publish a pull request, or create GitHub Issues unless authorized. Preparing a local change does not require a separate approval.
- Use pull requests throughout implementation. Default new pull requests to draft and link the relevant issue.
- A pull request should describe the problem, resulting behavior, important decisions, tests run, and any limitations.
- Review for correctness, scope, readability, failure handling, and meaningful tests. AI review supplements owner review.
- Do not reset, discard, or overwrite owner changes. Do not amend or rewrite history without permission.

## Architecture and business rules

- Use one FastAPI application and one PostgreSQL database.
- Keep routes focused on HTTP concerns, schemas on input/output, and services on business rules and transaction boundaries.
- Use synchronous SQLAlchemy sessions and Alembic migrations.
- Use SQLAlchemy directly in services when appropriate. Avoid generic repositories, microservices, queues, and speculative frameworks.
- Support SEK only. Store money as integer öre and validate integer inputs strictly.
- Accounts created through the API start at zero. Only development seed tooling supplies initial simulated funds.
- Enforce positive transfers, distinct existing accounts, and nonnegative balances.
- Commit debit, credit, and transfer record atomically.
- Lock accounts in a consistent order and test prevention of concurrent overspending.
- Require idempotency keys and enforce uniqueness in PostgreSQL. Repeated successful requests return the original result; different details under the same key conflict.
- Failed transfers do not reserve keys in the MVP. Concurrent duplicate requests must never produce duplicate transfers.
- Successful transfer records are immutable through application behavior. Do not claim a full double-entry ledger or production payment readiness.

## Testing and verification

- Write tests for important business logic and failure paths in the same issue as the behavior.
- Make each feature independently testable with isolated fixtures. Do not depend on seed data, test order, or shared mutable state.
- Use PostgreSQL integration tests for database-specific behavior; do not use SQLite to validate locks or transaction guarantees.
- Test rollback, conservation of funds for transfers, insufficient funds, idempotency, and concurrent requests as those behaviors are introduced.
- Prefer observable behavior and invariants over tests that mirror implementation details.
- Run checks relevant to the change. Once configured, use the repository's documented Ruff and pytest commands.
- Report checks actually run and their outcomes. Clearly distinguish unrun checks and blockers from passing checks.
- Use coverage reports to find meaningful gaps rather than adding shallow tests solely to increase a number.
- For documentation-only changes, check consistency, links, and scope; application tests are not required.

## Documentation and completion

- Keep README setup instructions accurate and verified. Do not present planned behavior as implemented.
- Update the roadmap when an approved milestone is actually completed.
- Document non-obvious decisions in the relevant issue, pull request, or existing documentation; do not create extra design documents by default.
- Never include secrets or real customer/payment data in code, fixtures, logs, or documentation.
- At handoff, summarize what changed, why, how it was verified, and any remaining limitations. Identify the owner review needed without committing or merging automatically.

## Obsidian Documentation

We use Obsidian to document development progress and personal learning.

Obsidian vault:

`C:\Users\02hug\Programmering\DevNotes`

AI documentation directory:

`LedgerFlow/Codex Logs/`

After completing a GitHub Issue:

1. Create or update a Markdown note for the issue.
2. Summarize the implemented changes.
3. Explain important technical decisions.
4. Document which tests were executed and their results.
5. Record any unresolved issues.
6. Include the GitHub Issue and PR references when available.

Important rules:

- Never invent completed work or test results.
- Never edit files in `My Learning`.
- Only write to the designated Codex Logs directory.
- Keep documentation short and useful.
- Ask for permission if access to the Obsidian vault is restricted.
