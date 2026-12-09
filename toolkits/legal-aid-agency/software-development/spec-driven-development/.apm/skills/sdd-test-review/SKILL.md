---
name: sdd-test-review
description: Review existing tests against the SDD test standards and propose a prioritised, behaviour-preserving refactoring plan.
---

# SDD test review

Use the `sdd-test-standards` skill as the review criteria. This is a review and
planning workflow: do not modify tests or production code unless the user
subsequently asks for implementation.

1. Establish the requested scope. If none is given, inspect the project's test
   layout and focus on representative tests and the highest-risk behaviours;
   state the scope and limits rather than implying an exhaustive review.
2. Read relevant specifications, tickets, ADRs, project technology and test
   configuration where available. Inspect the actual tests, their production
   behaviour and existing harnesses. Do not infer missing coverage solely from
   filenames or coverage percentages.
3. Identify evidence-backed gaps and maintenance risks against the standards:
   missing behavioural or negative cases, excessive internal mocks or
   interaction assertions, duplicated layer tests, missing integration or
   persistence checks, fragile test data and cleanup, and unsuitable smoke
   tests. Distinguish a missing test from a test you have not inspected.
4. Propose a prioritised, incremental plan. For each item cite the relevant
   files and behaviour, explain the risk and intended test level, and give
   concrete replacement or additional cases. Add behavioural protection before
   removing or consolidating tests; retain unique coverage and contractual
   assertions. Include dependencies, applicable test commands if verified,
   and how to confirm behaviour is preserved.
5. Report findings, the plan, and any uncertainty or unavailable evidence.
   Do not claim tests were run or coverage verified unless they were.
