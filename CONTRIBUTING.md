# Contributing

## Before changing code

1. Read the relevant implementation and nearby tests.
2. Read [AGENTS.md](AGENTS.md) and follow the repository's engineering guidelines.
3. Identify the smallest change that satisfies the requirement.
4. Keep existing naming, formatting, and architectural conventions unless there is a concrete reason to change them.

## Code quality expectations

Code should be clear and idiomatic, not artificially verbose or over-engineered. Avoid comments that explain obvious code. A comment should explain why something exists or capture a non-obvious constraint. Prefer readable names and simple control flow.

## Tests and review

Add or update tests for behavior changes. Run the relevant checks when an execution environment is available. In summaries, distinguish tests that passed from tests that were not run. Review the final diff for unrelated changes, accidental secrets, and unnecessary complexity.
