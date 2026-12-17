# Live UI capture protocol

Prefer inspecting the **rendered UI** over static templates. Server-rendered GOV.UK Frontend, MOJ Frontend, and HMPPS Forge views generate markup, error summaries, focus states, and layout behaviour that only appear at runtime.

## Priority order

Follow the highest available tier and record which tier was used per route and state:

### Tier 1 — Ephemeral browser automation (preferred)

Check the repository for Playwright (e.g. `@playwright/test`, `@axe-core/playwright`), a local test server harness, or an available browser MCP tool.

When driving Playwright directly:

1. Store temporary capture scripts and raw screenshots in a scratch/temp location outside application source and test directories (for example `/tmp/ux-review-<timestamp>/` or the session workspace).
1. Reuse the project's existing test database, stub auth, and API mocks (such as MSW or fixture seeders) rather than modifying app code or adding permanent tests.
1. Capture each in-scope route across:
   - **Desktop viewport:** `1280×800` (full-page screenshot + DOM/accessibility snapshot).
   - **Mobile viewport:** `375×812` (check horizontal overflow, touch targets, wrapping, tables/tabs).
   - **No-JS pass:** `javaScriptEnabled: false` to verify GOV.UK progressive enhancement (form submission, tabs, error messages, file actions).
   - **Keyboard & focus pass:** Tab sequence through interactive elements, skip link, visible focus indicator, and error-summary focus management.
   - **Automated accessibility scan:** run `axe-core` (WCAG 2.0/2.1/2.2 A & AA tags) on each rendered state and save full violation details (rule ID, impact, selector, HTML snippet).
1. Trigger and capture **non-happy states** wherever feasible:
   - Empty validation submission and invalid input/file errors
   - Empty lists / zero-item states
   - In-progress / queued / failed / unavailable async states
   - Navigation back-link and reload/resubmission behaviour

### Tier 2 — User-supplied URL or screenshots

If the app cannot be booted by the agent (e.g. interactive SSO with no test stub, missing Docker runtime), ask the user for either a running local/staging URL or screenshots of the target views, and inspect those alongside the source templates.

### Tier 3 — Static fallback

When neither browser capture nor screenshots are available, inspect routes, controllers, view templates, validation schemas, client scripts, and stylesheets directly.

- Tag every finding from Tier 3 as `static-only`.
- Account for standard `govuk-frontend` runtime behaviour (such as `govukErrorSummary` automatic focus via `initAll()`) rather than flagging its absence in Nunjucks templates as a confirmed defect; list runtime focus, contrast, zoom, and no-JS behaviour under uninspected limitations instead.
- Explicitly list what could not be verified (visual hierarchy, computed colour contrast, keyboard focus ring visibility, rendered Forge markup, runtime error states).

## Evidence & cleanup rules

- Inspect captured screenshots directly using the image viewing tool before drawing visual or layout conclusions.
- Record concrete evidence for every finding: route URL, state name, viewport, axe rule/selector, and template/source file path.
- Remove every temporary script you created before finishing the review. Keep screenshots only if referenced in a session/report folder the user expects; never leave untracked files inside application source or test directories.
