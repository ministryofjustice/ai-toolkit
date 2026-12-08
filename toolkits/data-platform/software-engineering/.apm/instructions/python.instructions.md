---
description: Baseline conventions for Python code quality, structure, testing, and security.
source: https://github.com/ministryofjustice/ai-toolkit/blob/main/toolkits/data-platform/software-engineering/.apm/instructions/python.instructions.md
applyTo: "**/*.py"
---

# Python Instructions

## Scope and Principles

- Treat this file as the default guidance for day-to-day Python development across this repository.
- Prefer simple, readable implementations that meet the current requirements. Additional complexity must provide a concrete, identifiable benefit.
- Avoid overengineering: solve the problem in front of you, not speculative future ones.
- Keep core business logic immediately apparent; avoid obscuring it with unnecessary validation, bookkeeping or abstractions.
- Remove duplication once a pattern is clear; avoid premature abstraction.
- Isolate side effects where practical, without introducing unnecessary layers or abstractions.
- Prefer the standard library over third-party packages when it meets requirements.
- Use strict rules for security and test correctness; use pragmatic defaults for design choices.
- Target organisation-supported Python versions and respect the repository's declared version range.
- Follow existing repository conventions and tooling configuration.

## Tooling and Code Quality

- Use uv for environment management, dependency resolution and packaging. Manage dependencies in `pyproject.toml` and commit `uv.lock`.
- Pin dependencies with `==` in `pyproject.toml`; let Dependabot manage updates. Keep dependencies minimal and well maintained.
- Format and lint with ruff; keep local and CI commands aligned.
- Keep functions focused; extract helpers when they meaningfully improve readability or reuse. Prefer early returns over deep nesting.
- Use clear names and minimal comments; explain non-obvious intent rather than restating code.
- Annotate public interfaces with precise type hints; avoid `Any` except at genuinely untyped boundaries. Use static type checking as a quality gate.
- Write docstrings for public modules, classes and functions where intent is not obvious. Update them when behaviour, signatures or side effects change.
- Enforce quality gates automatically, including a deployment-safety check.

## Contracts and Validation

- Respect documented API contracts. Do not duplicate schema-defined type, format or required-field validation without a specific justification.
- Use direct access for required response fields and handle optional or nullable fields according to their documented contracts.
- Do not introduce fallbacks for required data simply to protect against hypothetical contract violations.
- Rely on established application and infrastructure invariants. Do not repeatedly validate stored data if its integrity is enforced when it is written.
- Prefer failing fast when an established contract or invariant is violated, unless recovery provides a clear, justified benefit.
- Where explicit response validation is necessary, perform it at the integration boundary rather than duplicating it across consumers.

## Error Handling and Logging

- Explicitly handle expected operational failures and business-level errors; avoid speculative defensive checks, fallbacks and error-handling branches.
- Catch specific exceptions only when there is meaningful recovery, error translation or additional context to provide. Do not catch broad `Exception` except at explicit process or entry-point boundaries.
- Allow unexpected exceptions to propagate. Do not catch exceptions solely to log and re-raise them when existing error reporting captures them.
- Raise clear, actionable exceptions. Introduce custom exceptions only when callers need to distinguish domain-specific failures; reuse existing classes where appropriate.
- Preserve root-cause context when re-raising exceptions (`raise ... from ...`).
- Use structured logs with consistent fields, written to stdout rather than application-managed log files.
- Never log secrets or sensitive payloads.

## Security

- Validate untrusted input at security boundaries and sanitise or escape data appropriately for its output context. Contract trust does not override security requirements.
- Never pass untrusted input to `eval`, `exec`, `pickle`, or `subprocess` with `shell=True`.
- Use `secrets`, not `random`, for security-sensitive tokens and keys.
- Load secrets from the environment or a secrets manager; never hardcode or commit them.
- Keep dependencies patched and act on known-vulnerability alerts promptly.

## Testing

- Use pytest; organise tests under `tests/`, mirroring source layout.
- Practise test-driven development for non-trivial logic; tests and code should land together. Never alter tests to hide real regressions.
- Test core business behaviour, documented contract variations and realistic failures, rather than implementation details.
- Do not test speculative contract violations or invalid internal states unless there is a specific justification for handling them.
- Keep tests deterministic; prefer real in-process collaborators and mock external boundaries such as network services and clocks.
- Prefer small, focused tests with clear names and direct assertions. Avoid loops, conditionals and unnecessary abstractions where explicit assertions are clearer.
- Use parametrisation where it improves readability; add fixtures only when they provide clear reuse value.
- Use lightweight test classes as grouping namespaces, not unittest inheritance with setup/teardown lifecycles.
- Maintain meaningful coverage for new and changed behaviour; treat coverage as a guardrail, not a target.
- Document one test entry point (`make test` or `pytest`) and keep local and CI runs equivalent.

## Implementation Review

Before completing an implementation:

- Remove unnecessary complexity, speculative defensive checks, fallbacks and abstractions.
- Check that the code respects documented contracts, established invariants and security boundaries.
- Check that changes follow repository conventions and remain within the requirements.
- Check that tests cover meaningful behaviour without embedding unnecessary defensive logic.

## Exceptions

- Document significant deviations where the rationale would otherwise be unclear.
- Choose the simplest deviation that solves the requirement without weakening security or test reliability.
