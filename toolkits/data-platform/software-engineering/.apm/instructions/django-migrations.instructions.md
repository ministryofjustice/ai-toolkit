---
description: Schema change workflow for Django projects running migrations against shared or production data.
source: https://github.com/ministryofjustice/ai-toolkit/blob/main/toolkits/data-platform/software-engineering/.apm/instructions/django-migrations.instructions.md
applyTo: "**/migrations/*.py"
---

# Django Schema Changes

- Use expand/contract: ship additive changes first, then remove old schema in a later release.
- Keep migrations small, focused and reversible where possible.
- Test high-risk or long-running migrations on staging and document a fallback plan in the PR.
