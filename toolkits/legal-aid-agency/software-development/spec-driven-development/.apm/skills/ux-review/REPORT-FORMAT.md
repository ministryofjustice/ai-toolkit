# UX review report format

Write the full report to `.scratch/ux-review/<scope>-<YYYY-MM-DD>.md` (unless the user specifies another path), then print the compact executive summary in chat.

## Deduplication rules

- Merge findings from different sub-agents that share the same underlying root cause into **one canonical finding (`UX-001`, `UX-002`, …)**, ordered from highest severity (`4`) to lowest (`1`).
- Preserve **every** contributing lens on the merged finding (all affected personas, Nielsen heuristic IDs, GDS/Forge pattern names, and WCAG 2.2 AA criteria).
- Never drop a unique persona concern merely because the heuristic/GDS pass did not flag it.
- Tag every finding's evidence honestly:
  - `live-verified` — observed directly in rendered browser DOM, screenshots, keyboard pass, or `axe-core` output.
  - `static-only` — inferred from templates/routes/CSS without live runtime verification.

## Markdown report template

```markdown
# UX Review — <Scope>

- **Date:** YYYY-MM-DD
- **Target:** <service / journeys / routes / git ref / URL>
- **Capture mode:** Live browser (`1280×800`, `375×812`, no-JS, keyboard, `axe-core`) | User URL/screenshots | Static-only
- **Personas reviewed:** <list of personas>
- **Design context loaded:** `gds`, `forge-development` (if applicable), `GLOSSARY.md`, `DESIGN.md` (if present)

## Scope and coverage

- **Inspected views & states:** <explicit list of routes and states verified live or statically>
- **Not inspected / limitations:** <explicit list of unreachable routes, auth-gated flows, or states that could not be triggered>

## Executive summary

| Severity | Count | Live-verified | Static-only |
|---|---:|---:|---:|
| 4 — Critical / WCAG AA | 0 | 0 | 0 |
| 3 — Major | 0 | 0 | 0 |
| 2 — Minor | 0 | 0 | 0 |
| 1 — Cosmetic | 0 | 0 | 0 |

## Nielsen's 10 heuristics scorecard

| # | Heuristic | Rating | Key findings |
|---|---|---|---|
| H1 | Visibility of system status | Pass / Minor / Major / Critical | `UX-001`, ... |
| H2 | Match between system and the real world | ... | ... |
| H3 | User control and freedom | ... | ... |
| H4 | Consistency and standards | ... | ... |
| H5 | Error prevention | ... | ... |
| H6 | Recognition rather than recall | ... | ... |
| H7 | Flexibility and efficiency of use | ... | ... |
| H8 | Aesthetic and minimalist design | ... | ... |
| H9 | Help users recognise, diagnose, and recover from errors | ... | ... |
| H10 | Help and documentation | ... | ... |

## Persona journey narratives

### <Persona 1>
2–4 sentences describing where the journey felt smooth, where friction or anxiety peaked, and which findings (`UX-NNN`) affect them most.

## Prioritised findings

### UX-001 — <Concise problem title>

- **Severity:** 4 — Critical (or 3 — Major / 2 — Minor / 1 — Cosmetic)
- **Evidence:** `live-verified` | `static-only`
- **Location:** `<route(s)>` — `<file path(s)>` — `<state/viewport>`
- **Lenses:** Personas: `<names>` | Heuristics: `H#` | Standards: `<GDS pattern / Forge / WCAG 2.2 AA criterion>`
- **Problem:** Concrete description of what was observed and why it harms the user.
- **Recommendation:** Specific, actionable UX/GDS/Forge change (referencing GDS components/patterns where applicable).
- **Suggested SDD handoff:** `/to-tickets` (self-contained fix) | `/to-spec` (journey/structural change) | `defer` (out of scope / low impact)
```

## Chat summary format

After saving the report file, respond concisely in chat with:

1. Path to the saved report and capture mode used.
1. Severity counts table.
1. Top findings (`UX-NNN`, severity, route, 1-line problem, suggested SDD step).
1. Explicit note of any uninspected states and confirmation that application code and tests were left untouched.
1. Prompt for human triage: ask which finding IDs they want to send to `/to-tickets` or `/to-spec`.
