---
description: Apply spec-driven development formats alongside existing skills
applyTo: "**"
---

Agents must never create or amend Git commits, including through other tools or
delegated agents. The developer performs all commits.

When designing, implementing or testing a Forge UI journey, load the
`forge-development` skill alongside the active workflow, including `/tdd`.
Use project context and repository evidence to establish whether Forge is in
use; do not assume it is present because this package is installed.

When designing or implementing UI views, components or journeys, including
Forge, or creating specifications or tickets for UI implementation, load the
`gds` skill alongside the active workflow and check for relevant GOV.UK Design
System patterns and components.

Do not consider a ticket complete until the project's applicable linting and
testing tools have passed. Fix failures caused by or directly related to the
ticket. Report unrelated pre-existing failures as blockers rather than marking
the ticket complete.

When using `/to-spec`, `/to-tickets`, or creating an architecture decision record,
load the `sdd-standards` skill and apply its relevant format and project context
guidance. Continue to follow the invoked skill's workflow; do not replace it.

When creating specifications or tickets, or using `/implement` or `/tdd`,
load the `sdd-test-standards` skill alongside the active workflow and apply its
testing guidance to the consuming project's context.

When using `/to-spec`, also load the `gherkin` skill to express acceptance
criteria as scenarios. When using `/to-tickets`, read the consuming project's
root `TECHNOLOGY.md` and follow the repository routing guidance in
`sdd-standards`. Load the `gherkin` skill for hold-out verification tickets
if that file identifies a hold-out verification project.
