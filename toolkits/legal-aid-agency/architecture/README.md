# Legal Aid Agency Architecture Toolkit

Agent skills for producing and maintaining Legal Aid Agency (LAA) architecture
artefacts.

## Included skills

- **`laa-network-diagram`** (`.apm/skills/laa-network-diagram/SKILL.md`) —
  Creates or updates LAA low-level design (LLD) network and deployment `.drawio`
  diagrams from repository evidence using the bundled template and anonymised
  LAA examples.

## Prerequisites

### Draw.io MCP (Copilot CLI)

Install the Draw.io MCP plugin for stencil search (`drawio-search_shapes`), page
checks (`drawio-list_pages`), and interactive previews:

```bash
copilot plugin marketplace add jgraph/drawio-mcp
copilot plugin install drawio@drawio
```

### Local inspection, linting, and PNG export

- **Python 3** — required by
  `.apm/skills/laa-network-diagram/scripts/drawio_helper.py` (`inspect`, `lint`,
  `export`).
- **draw.io Desktop** *(recommended)* — enables headless PNG rendering via
  `drawio_helper.py export` for visual layout checks (on macOS:
  `brew install --cask drawio`).

## Recommended models

Based on current testing of `laa-network-diagram`:

- **Gemini 4 Neon** *(recommended)* — highest diagram accuracy by a clear
  margin.
- **GPT 6.1 Sol** — produces reasonably good output, though less accurate than Neon.
- **GPT 6.1 Luna** — lowest cost option, with lower accuracy.
