# Evaluation rubric: Nielsen heuristics, GDS/Forge & WCAG 2.2 AA

## Nielsen's 10 Usability Heuristics (LAA / GOV.UK lens)

Score each heuristic across the reviewed views (`Pass`, `Minor issues`, `Major issues`, `Critical`, or `Not applicable` with a 1-line rationale):

1. **H1 — Visibility of system status:** Does the user always know where they are in the journey, whether uploads/submissions succeeded, and whether async processing is queued, complete, review-required, or failed?
1. **H2 — Match between system and the real world:** Does copy use plain English and the domain's canonical terms (`GLOSSARY.md`), avoiding terms listed under `_Avoid_`, internal system jargon, technical error codes, or raw database/API field names?
1. **H3 — User control and freedom:** Can users safely go back, edit earlier answers, inspect or remove uploaded files, and cancel/recover without losing prior work or creating duplicates?
1. **H4 — Consistency and standards:** Do pages follow GOV.UK Design System, MOJ Frontend, and Forge conventions consistently (headers, service navigation, back links, buttons, status tags, summary lists, tabs)?
1. **H5 — Error prevention:** Does the UI prevent avoidable mistakes before submission (clear format/size constraints upfront, preventing submission mid-upload, clear distinction between missing data and empty data)?
1. **H6 — Recognition rather than recall:** Are relevant details (applicant name, uploaded filenames, limits, next actions, current case context) visible when needed so users don't have to remember them across pages?
1. **H7 — Flexibility and efficiency of use:** Can frequent/high-volume users (regular Providers, Caseworkers) scan lists, upload multiple files, and inspect outcomes quickly without tedious repetition or cluttered layouts?
1. **H8 — Aesthetic and minimalist design:** Does each page focus on one clear thing (GDS "one thing per page"), with clean visual hierarchy, appropriate density, and no redundant noise or placeholder clutter?
1. **H9 — Help users recognise, diagnose, and recover from errors:** Do error summaries and inline field errors explain *what* went wrong and *how to fix it* in plain English, preserve user input, and link directly to the offending field?
1. **H10 — Help and documentation:** Is contextual guidance (hint text, evidence checklists, empty/unavailable state explanations) placed right at the point of need without overwhelming the page?

## GDS, Service Standard & Forge fidelity

Consult the active `gds` and `forge-development` skills (and `DESIGN.md` if present). Check specifically:

- GOV.UK page template anatomy (skip link, header/service navigation, phase banner where appropriate, back link placement, `<main>`, footer).
- One thing per page, question-page pattern, Check answers pattern, Confirmation page pattern, Error summary + inline error pattern, Accessible tables/summary lists/tabs/status tags.
- Progressive enhancement (works without JavaScript) and plain-English content design (front-loaded headings, action-oriented buttons, clear empty/error states).
- Forge journey conventions where Forge is in use (step sequencing, back navigation, session preservation, standard field rendering).

## WCAG 2.2 AA accessibility checklist

Treat confirmed WCAG 2.2 AA failures as **Severity 4 (Critical)**. Check:

- Automated `axe-core` rules (zero AA violations).
- Page `<title>` uniqueness and `"Error: "` prefix on validation failures.
- Single `<h1>`, logical heading hierarchy (`h1` → `h2` → `h3`), proper landmark regions.
- Programmatic labels, hints, and error associations (`for`/`id`, `aria-describedby`, `fieldset`/`legend` for groups).
- Keyboard operability, visible focus indicators (WCAG 2.4.7 / 2.4.11 Focus Not Obscured), and target size (WCAG 2.5.8).
- Colour contrast (4.5:1 normal text, 3:1 large text and UI components) and not relying on colour alone for status.
- Reflow at `320px`/`375px` width (no horizontal page scroll for standard content; accessible scrolling/stacking for dense tables) and `200%` text zoom.

## Severity scale (Nielsen 1–4)

| Severity | Label | Definition | Default SDD guidance |
|---|---|---|---|
| **4** | **Catastrophe / Critical** | Blocks task completion, causes data loss/duplicate records, misleads users into wrong legal/case decisions, or **violates WCAG 2.2 AA**. | Must fix; route to `/to-tickets` or `/to-spec` immediately. |
| **3** | **Major** | Causes high friction, frequent errors, broken mental models, or clear GOV.UK Design System pattern breaches. | High priority; route to `/to-tickets` or `/to-spec`. |
| **2** | **Minor** | Causes noticeable friction or copy/layout confusion, but users can still complete the task reliably. | Fix opportunistically via `/to-tickets`. |
| **1** | **Cosmetic** | Minor visual polish or wording tweak with minimal usability impact. | Batch or `defer` until convenient. |
