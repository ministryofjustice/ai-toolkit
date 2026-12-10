---
name: django-scaffolding
description:
  Guidance for creating new Django projects, configuring environments and establishing
  project structure. Use when scaffolding a Django application or making significant changes
  to its foundational configuration.
---

# Django Project Scaffolding

- Default to Django LTS releases for production projects; document the reason and upgrade path if using non-LTS.
- Use a custom user model from the start of a new project.
- Use split, environment-specific settings layered over a shared base (for example `common`, `local`, `test`, `production`).
- Keep production settings minimal and security-focused; keep environment differences explicit.
- Load secrets from environment variables; never commit them.
- Keep environments at parity; treat backing services (database, cache, queues) as attached resources configured per environment.
- Keep processes stateless and disposable: avoid local session/file state, and support fast startup and graceful shutdown.
- Provide canonical lint, format and test commands via a `Makefile` or the readme, and align CI with them.
