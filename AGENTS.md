# Engineering Guidelines

These rules apply to every agent and every change in this repository.

## Code should be natural and maintainable

- Write code as an experienced engineer would write it for a real team: clear, direct, idiomatic, and consistent with the existing project.
- Prefer the simplest design that correctly solves the requirement. Avoid unnecessary abstractions, frameworks, layers, factories, wrappers, and configuration.
- Follow the conventions already established in the project. Do not reformat unrelated files or impose a new style without a reason.
- Use meaningful names that explain intent. Keep functions focused and reasonably small, but do not split every few lines into another method.
- Prefer straightforward control flow over clever or overly generic code.
- Keep comments sparse. Do not narrate obvious statements, repeat the code, or add comments to every line.
- Add comments only when they explain a non-obvious reason, constraint, trade-off, or business rule.
- Use docstrings for public APIs or complex behavior when they add useful information; do not add boilerplate docstrings to every private method.
- Avoid AI-sounding filler, exaggerated claims, repetitive summaries, and decorative comments.
- Do not add emojis, artificial section banners, or redundant TODO comments.
- Do not claim code was tested unless the relevant tests were actually run and passed.

## Correctness and completeness

- Understand the existing code and its conventions before editing.
- Make the smallest complete change that satisfies the request.
- Preserve backward compatibility unless a breaking change is explicitly required.
- Handle realistic failure cases and validate external input at system boundaries.
- Avoid swallowing exceptions. Catch specific exceptions and provide useful context.
- Never hardcode secrets, credentials, personal data, tenant-specific values, or environment-specific paths.
- Do not introduce dependencies when the standard library or existing dependencies are sufficient.
- Add or update tests for changed behavior. Test meaningful edge cases, not implementation details.
- Keep security, performance, observability, and maintainability proportional to the feature.

## Change hygiene

- Do not modify unrelated files.
- Do not generate large boilerplate files without a clear need.
- Do not change formatting across an entire file just to make a small change.
- Do not add comments that merely restate a method or variable name.
- Explain important design choices in the pull request or task summary, not in excessive inline comments.
- Report assumptions, unverified behavior, and tests that could not be run honestly.

## Review standard

A change is ready only when it is correct, understandable, consistent with the project, appropriately tested, and no more complicated than necessary. Human readability matters more than making code look sophisticated.
