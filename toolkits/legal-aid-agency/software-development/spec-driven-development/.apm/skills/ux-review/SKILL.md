---
name: ux-review
description: Evaluate front-end pages, journeys, or prototypes against Nielsen's 10 usability heuristics, multi-persona walkthroughs, GOV.UK Design System / Forge patterns, and WCAG 2.2 AA, writing a prioritised report for SDD triage.
disable-model-invocation: true
---

# UX review

Evaluate a front-end UI for usability, accessibility, and GOV.UK service quality, then write a prioritised report for human triage and SDD handoff (`/to-tickets` or `/to-spec`).

This is a **read-only review workflow** on application code and tests: keep every production file, template, stylesheet, and test file untouched. Only write the UX review report (and, if the user approves, a new `PERSONAS.md`).

## Process

### 1. Pin scope and load context

Resolve the review target from the user's invocation:

- **Default (no argument):** the project's primary end-to-end user journeys.
- **Targeted:** a named journey, route/page, running URL, `/prototype` variant set, or git diff (`since <ref>`).

Load project context before inspecting UI code:

1. Read `TECHNOLOGY.md` and `GLOSSARY.md` (or `GLOSSARY-MAP.md`) when present; use the project's canonical domain terms throughout the report.
1. Read `DESIGN.md` when present for service-specific visual decisions or approved pattern exceptions.
1. Load the `gds` skill whenever the project uses GOV.UK Frontend, MOJ Frontend, or GOV.UK service patterns.
1. Load the `forge-development` skill when repository evidence confirms HMPPS Forge is in use.

**Done when:** the exact list of in-scope journeys/routes (and any out-of-scope routes) is recorded, domain terminology is loaded, and applicable design skills (`gds`, `forge-development`) are active.

### 2. Resolve personas

Follow [`PERSONAS-FORMAT.md`](PERSONAS-FORMAT.md) to load project personas from `PERSONAS.md` (or `docs/ux/personas.md`).

If no persona file exists, infer candidate personas from the repo's journeys, specs, and glossary, confirm them with the user, and offer to save `PERSONAS.md`. Always pair project personas with the cross-cutting accessibility and digital-inclusion lenses defined in [`PERSONAS-FORMAT.md`](PERSONAS-FORMAT.md).

**Done when:** every in-scope journey is mapped to at least one confirmed persona plus the cross-cutting lenses.

### 3. Capture live evidence (live-first, static fallback)

Follow [`LIVE-CAPTURE.md`](LIVE-CAPTURE.md) to inspect the rendered UI in priority order:

1. Ephemeral browser capture (Playwright via the repo's existing harness or an available browser MCP tool) across desktop (`1280×800`), mobile (`375×812`), no-JS, keyboard focus, `axe-core`, and key states (happy path, validation errors, empty/loading/failed states).
1. User-supplied running URL or screenshots.
1. Static fallback inspecting routes, controllers, templates, and stylesheets directly.

Record which views and states were verified live versus inspected statically, and clean up every ephemeral capture script once evidence is gathered.

**Done when:** every in-scope view has collected evidence (live screenshots/DOM/a11y/axe output or explicit static file references) and a complete list of uninspected states.

### 4. Dispatch isolated review sub-agents in parallel

Start every sub-agent with a fresh context window so personas and technical axes stay distinct. Pass each sub-agent:

- The captured evidence (screenshot paths, DOM/a11y excerpts, axe output, and relevant template/route files) plus the `live-verified` / `static-only` coverage map.
- The canonical vocabulary from `GLOSSARY.md` and any exceptions from `DESIGN.md`.
- The scoring and severity rules from [`NIELSEN-RUBRIC.md`](NIELSEN-RUBRIC.md).

Launch in parallel:

- **One sub-agent per confirmed persona:** walk that persona's end-to-end journey as that user, testing goals, mental model, copy clarity, trust, error recovery, and access/digital-confidence friction. Return a brief journey narrative and concrete findings citing routes, states, and evidence.
- **Heuristic & GDS/Forge sub-agent:** score all 10 of Nielsen's usability heuristics across the inspected views and verify GOV.UK Design System, Service Standard, and Forge pattern fidelity (citing `gds` / `forge-development` conventions).
- **Accessibility (WCAG 2.2 AA) sub-agent:** audit axe-core output, semantic structure, heading hierarchy, form labels/errors, focus order, contrast, reflow at mobile/200% zoom, and no-JS progressive enhancement.

**Done when:** every persona sub-agent and both technical sub-agents have returned evidence-backed findings.

### 5. Synthesise, deduplicate, and write the report

Follow [`REPORT-FORMAT.md`](REPORT-FORMAT.md) to merge all sub-agent outputs into a single report at `.scratch/ux-review/<scope>-<YYYY-MM-DD>.md` (or the path the user specified):

1. Deduplicate overlapping root causes into canonical finding IDs (`UX-001`, `UX-002`, …), preserving **every** contributing persona, Nielsen heuristic, GDS/Forge reference, and WCAG criterion.
1. Assign Nielsen severity (`4` Catastrophe / WCAG 2.2 AA blocker, `3` Major, `2` Minor, `1` Cosmetic), evidence tag (`live-verified` or `static-only`), and recommended SDD next step (`/to-tickets`, `/to-spec`, or `defer`).
1. Include the 10-heuristic scorecard, short per-persona journey narratives, explicit scope/uninspected-states log, and a clean cleanup check confirming no app or test files were modified.
1. Print the compact executive summary table in chat so the user can triage findings and choose which IDs to pass into `/to-tickets` or `/to-spec`.

**Done when:** the Markdown report is written, all temporary capture artifacts outside the report are removed, `git status` confirms app code and tests are untouched, and the chat summary is presented for triage.
