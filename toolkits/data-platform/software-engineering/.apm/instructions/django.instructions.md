---
description: Conventions for building secure, maintainable Django applications.
source: https://github.com/ministryofjustice/ai-toolkit/blob/main/toolkits/data-platform/software-engineering/.apm/instructions/django.instructions.md
applyTo: "**/*.py,**/templates/**/*.html"
---

# Django Instructions

## Scope and Principles

- Apply the general Python guidance alongside these Django-specific instructions; prefer the more specific guidance where they overlap.
- Prefer Django built-ins over third-party packages when they meet requirements.
- Follow existing project conventions and documented Django best practices.
- Use the `django-scaffolding` skill when establishing or restructuring a Django project.

## Project Structure and Routing

- Organise code by app with clear ownership boundaries.
- Keep app URL patterns in app-level `urls.py` files and include them from the project URLconf.
- Use named, namespaced URLs and `reverse()` or `reverse_lazy()` rather than hardcoded paths.

## Models and Database

- Keep model `__str__` methods simple and human-readable.
- Add custom managers/querysets where they encapsulate repeated business logic or provide a natural, reusable query interface.
- Enforce data invariants when data is created or modified. Prefer database constraints where possible; do not assume field definitions alone enforce all application-level constraints.
- Rely on established model invariants in consumers rather than repeatedly validating stored data.
- Avoid N+1 queries; use caching deliberately where justified, with a clear invalidation strategy.
- Prefer the ORM; use parameterised queries if raw SQL is unavoidable.
- Use transactions where multiple database operations must succeed or fail together, and row locking where there is an identifiable concurrency risk.
- Keep transactions short and avoid holding database locks across external calls unless specifically justified.

## Views, Authentication and Permissions

- Prefer class-based generic views for common CRUD patterns; use function-based views where simpler or better suited to the flow.
- Require authentication by default, preferably enforced centrally with explicit public exceptions.
- Use `LoginRequiredMixin` or `@login_required` where authentication is not enforced centrally. Document intentional public endpoints.
- Keep permission checks explicit and close to entry points; return appropriate HTTP responses for expected failures.
- Keep context processors free of side effects and expensive per-request queries.
- Offload work to a background task queue where latency or reliability requirements justify asynchronous processing.

## Forms and Validation

- Use `ModelForm` for model-backed forms unless a plain `Form` is a better fit.
- Keep validation deterministic and centralised: use field-level validation for single-field rules and form/model-level validation for cross-field rules.
- Validate user input at the appropriate entry point and rely on established validation guarantees downstream rather than duplicating checks across layers.

## Admin

- Register models with usable `ModelAdmin` classes where administration is needed.
- Restrict admin access tightly and harden it in production.

## API Design and Integration

- Keep request/response contracts explicit; serialise data without leaking internal model details.
- Implement pagination and filtering where data volume and consumer requirements justify them.
- Maintain OpenAPI documentation alongside API changes, covering authentication, error shapes, pagination and versioning where applicable.
- Follow documented API contracts and existing API client conventions; keep integration details in clients and business logic in consumers.
- Handle expected transport and HTTP failures consistently across the client.
- Translate domain exceptions into appropriate HTTP/API responses without leaking implementation details.

## Templates and HTMX

- Use template inheritance and keep reusable includes small, focused, consistently named and in predictable locations.
- Pass explicit context to includes using `{% include ... with ... only %}`.
- Keep business logic in views or services, not in templates or HTMX attributes.
- Use HTMX where it simplifies interactions; prefer server-rendered fragments over introducing a full SPA.
- Preserve progressive enhancement where practical; test fragment and full-page fallback behaviour when both are supported.

## Testing and Tooling

- Follow the general Python testing guidance and use pytest-django built-in fixtures where appropriate.
- Use the database only when needed; focus tests on business logic, permissions, context behaviour and integration boundaries.
- Do not test framework internals or mock Django internals or the ORM in ways that hide integration regressions.
- Keep unit-style and integration-style tests together when it improves discoverability.
- Run `make lint` (ruff) before committing; keep canonical lint, format and test commands aligned with CI.

## Frontend and Static Assets

- For frontend applications, use [GOV.UK Frontend](https://design-system.service.gov.uk/components/), [MoJ components](https://design-patterns.service.justice.gov.uk/components/) and [X-GOV.UK prototype components](https://govuk-prototype-components.x-govuk.org/).
- Build CSS from SCSS via a canonical command and commit compiled assets to the project's static path.

## Security Defaults

- Keep CSRF protection enabled for state-changing requests using cookie/session authentication.
- In production, use secure cookies (Secure, HttpOnly, appropriate SameSite), HSTS and restricted allowed hosts. Keep `DEBUG=False` outside local development.
- Load secrets from the environment; never commit them.
- Keep health endpoints lightweight and public only when infrastructure requires it.

## Observability Defaults

- Follow the general Python logging guidance.
- Include a request/correlation ID in logs and return it in responses where practical.
- Expose separate liveness and readiness checks; readiness should verify critical dependencies.
- Keep health check endpoints lightweight and public only when infrastructure requires it.
- Use Sentry for error capture; rely on automatic unhandled-exception capture and avoid manual double-capture.
- For handled exceptions, either log with context or send to Sentry, not both.

## Error Reporting

- Use Sentry for error capture; rely on automatic unhandled-exception capture and avoid manual double-capture.
- For handled exceptions, either log with context or send to Sentry, not both.

## Exceptions

- Document significant deviations where the rationale would otherwise be unclear.
- Choose the simplest deviation that solves the requirement without weakening security or test reliability.
