---
name: sdd-test-standards
description: Apply behaviour-focused test standards when creating specifications or tickets, implementing changes, or using test-driven development.
---

# SDD test standards

Use this skill alongside the active workflow. Inspect the consuming project's
technology, existing tests, test infrastructure and relevant ADRs before
choosing test levels or commands. Apply the principles to its actual stack;
do not assume Spring, a database or a particular implementation test harness.
The hold-out verification suite uses Cucumber and Java as described below,
regardless of the implementation language. Flag material conflicts with
project requirements rather than silently overriding them.

## Principles

- Treat a test as a contract for a behaviour, not a description of a class or
  its internal wiring. Prefer observable results, state and externally
  meaningful errors over assertions about implementation details.
- Exercise real collaborators within a behaviour and replace dependencies at
  meaningful external boundaries, such as database I/O or external services.
  Verify boundary interactions when their arguments, effects or absence are
  part of the contract, not simply to mirror the implementation.
- Cover meaningful input variations, business branches, validation and
  authorisation, including negative paths. Use parameterised tests where they
  make combinations clearer. Assert exact messages or fields when they are
  contractual; otherwise avoid brittle incidental assertions.
- Choose complementary test levels for the risks: fast behaviour tests for
  logic and edge cases, focused mapping tests where combinations warrant them,
  persistence tests for database-specific behaviour, and full-stack tests for
  the public contract and integration. Avoid duplicating every case at every
  layer or adding isolated tests for validators, authorisation or exception
  handlers already adequately exercised through real behaviour. Use focused
  tests for hard-to-reach cases or public APIs of reusable libraries.
- Test independence and reliable cleanup matter. Use existing shared test data
  builders and harnesses; avoid assumptions that a deployed database is empty.
  Coverage numbers and passing tests are useful signals, not proof that all
  defects are absent.

## Hold-out verification suite

The hold-out suite is a full behavioural test suite using Cucumber and Java.
It exercises all specified happy and unhappy paths through the interface used
by the user: the UI for a project with a UI, or the API for an API project.
Assert observable outcomes through that interface rather than relying on
implementation internals. Cover relevant validation, authorisation and error
paths as well as successful journeys.

Use the `gherkin` skill and trace scenarios to specification requirements and
acceptance criteria. Plan this suite in addition to the implementation's
behaviour and integration tests; it is not just a smoke-test subset. Identify
the verification repository, interface contract or page model, environment,
test data and execution command where known. Flag missing information rather
than inventing it, and follow `sdd-standards` for verification-ticket routing.

## Plan tests in specifications and tickets

In the specification's Testing Decisions, describe the behaviour and risks
to cover, the appropriate test levels and boundaries, and any project-specific
infrastructure or uncertainties. Connect test decisions to requirements and
acceptance scenarios, without prescribing internal class-by-class tests.

In each implementation ticket, include checkable test expectations for its
behaviour, including relevant failure and security cases, and identify the
appropriate levels and existing harness or commands when known. Preserve the
separate routing and purpose of hold-out verification tickets. Do not invent
test infrastructure, commands or contracts.

## Implement and test

For `/implement` and `/tdd`, use the specification and ticket as the starting
contract. Write or update focused tests for changed behaviour and meaningful
edge cases at the chosen levels. In `/tdd`, retain its test-first workflow.
Run the relevant existing tests and required project checks; report failures
and unavailable infrastructure explicitly. Do not rewrite unrelated tests or
change tests merely to accommodate an internal refactor.

## Applying this to a Spring service with the matching harness

Where the project actually uses these conventions:

- Service behaviour tests use the real Spring collaborators with repository
  interfaces mocked. Cover business branches, validation, authorisation and
  request-to-entity mapping, including required and optional fields. Capture
  repository arguments where needed to check the persisted contract; check
  denied actions do not write.
- Focused mapper tests cover mapping directions, optional and null inputs, and
  update semantics when these combinations are clearer separately.
- Repository integration tests use a real database, flush and clear the
  persistence context before retrieval, and check persisted fields, aggregate
  relationships and generated values.
- HTTP integration tests exercise the real stack and database. Cover relevant
  status codes, response fields, security headers, authentication,
  authorisation, validation errors, domain events and service-name headers
  where applicable.

