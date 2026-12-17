# Personas format and resolution

Multi-persona walkthroughs expose friction that a single generic checklist misses. Each persona should represent a concrete user with real goals, constraints, and failure sensitivities—not a marketing bio.

## Where to find personas

1. Check `PERSONAS.md` at the repository root.
1. If absent, check `docs/ux/personas.md`.
1. If neither exists:
   - Inspect routes, specs, user stories, and `GLOSSARY.md` to draft 2–4 concrete candidate personas.
   - Present the candidates to the user for confirmation before launching persona sub-agents.
   - Offer to save the confirmed personas to `PERSONAS.md`.

## `PERSONAS.md` schema

Use canonical role names from `GLOSSARY.md` and note any domain roles that are **not** direct UI users so sub-agents do not invent journeys for them.

```markdown
# Personas

Brief context on who uses this service (and which domain roles do not directly use the UI).

## <Persona Name> (<Canonical Role>)

- **Role:** Canonical domain role and typical job title.
- **Primary journeys & goals:** Exact routes/tasks they need to complete and what "done" means to them.
- **Context of use:** Frequency, time pressure, device/screen, interruptions, multitasking.
- **Domain & digital confidence:** Familiarity with service terminology, file handling, browser navigation, and GOV.UK forms.
- **Pain points & failure sensitivities:** What causes confusion, anxiety, mistrust, data loss, or abandonment.
- **Access needs:** Any specific assistive technology, vision, motor, or cognitive needs (or "None specific beyond standard cross-cutting checks").
```

## Mandatory cross-cutting lenses

Even when a repo's `PERSONAS.md` only lists core role personas, ensure the review always exercises these cross-cutting realities (either embedded in dedicated personas or applied during walkthroughs and accessibility checks):

- **Low digital confidence / non-tech-savvy user:** struggles with file formats/size limits, uploading/replacing files, browser back vs in-page back links, multi-tab workflows, and technical or legal jargon; needs unmistakable confirmation and plain-English recovery steps.
- **Keyboard-only user:** navigates strictly with `Tab`, `Shift+Tab`, `Enter`, `Space`, and arrow keys; requires skip links, logical focus order, visible focus outlines, and focus moving to error summaries.
- **Screen-reader & magnification user (200% zoom / mobile):** relies on landmarks, heading hierarchy, programmatic labels/hints/errors (`aria-describedby`), status announcements, and clean reflow without horizontal scrolling.
- **No-JavaScript / degraded connection user:** expects GOV.UK progressive enhancement so every essential task still completes cleanly without client-side JS.
