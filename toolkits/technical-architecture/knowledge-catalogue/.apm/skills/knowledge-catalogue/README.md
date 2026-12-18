# knowledge-catalogue

Keep a local, evidence-backed knowledge hub for each topic you work on, and use
it to explain things and draft communications at the right level.

**Who it's for:** technical architects who gather knowledge from Confluence,
Jira, GitHub, Slack, email and documents, and need to find it again, show where
each fact came from, track what they've committed to, and brief different
audiences.

knowledge-catalogue stores everything as plain Markdown on your machine. It reads external
systems only with your approval and only read-only. It works on its own, and
works with [mojrepos](https://github.com/ministryofjustice/ai-toolkit/tree/main/toolkits/technical-architecture/mojrepos) for GitHub and
[confluence-scanner](https://github.com/ministryofjustice/ai-toolkit/tree/main/toolkits/technical-architecture/confluence-scanner) for Confluence when they
are installed.

```mermaid
flowchart LR
  user(["You"])
  catalogue["knowledge-catalogue skill<br/>learn · refresh · session<br/>explain · list · setup"]
  scanner["confluence-scanner<br/>(optional)"]
  mojrepos["mojrepos<br/>(optional)"]
  sources[("Confluence, Jira, GitHub,<br/>SharePoint, Slack, AWS …<br/>read-only, approved scope")]
  local["Files and exports<br/>you choose"]
  hub[("Knowledge root<br/>hubs.md + one folder per hub")]

  user -- "/knowledge-catalogue or a request" --> catalogue
  catalogue -- "Confluence" --> scanner --> sources
  catalogue -- "GitHub" --> mojrepos --> sources
  catalogue -- "other connectors" --> sources
  catalogue -- "reads" --> local
  catalogue -- "the only writer" --> hub
  hub -- "explain and draft" --> catalogue

  classDef person fill:#1d70b8,stroke:#003078,color:#ffffff
  classDef skillc fill:#cce2d8,stroke:#00703c,color:#0b0c0c
  classDef ext fill:#ffffff,stroke:#505a5f,color:#0b0c0c
  classDef store fill:#f3f2f1,stroke:#505a5f,color:#0b0c0c
  class user person
  class knowledge-catalogue,scanner,mojrepos skillc
  class sources,local ext
  class hub store
```

_How knowledge-catalogue fits together._

## Quick start

1. Install Python 3.9 or later (see [Dependencies](#dependencies)).
1. Install the skill for the assistants you use (see [Install](#install)).
1. Check your setup:

   ```text
   /knowledge-catalogue setup
   ```

1. Create your first hub:

   ```text
   /knowledge-catalogue learn "Probation integration"
   ```

On first use, knowledge-catalogue asks where your knowledge root is (the folder that holds
your hubs) and offers to save it.

## What it does

| Command                                            | What happens                                                                                                                                |
| -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| `/knowledge-catalogue help`                        | Shows the commands. Reads and writes nothing.                                                                                               |
| `/knowledge-catalogue setup`                       | Checks Python, your knowledge root, registries and connectors, and says how to fix anything missing                                         |
| `/knowledge-catalogue learn <hub>`                 | Creates a new hub for a topic. You choose the exact sources and scope; nothing is read until you approve the plan.                          |
| `/knowledge-catalogue refresh [hub] [source]`      | Updates a hub from one registered source: `confluence`, `jira`, `slack`, `teams`, `outlook`, `sharepoint`, `github`, `aws` or `apple-notes` |
| `/knowledge-catalogue session [hub]`               | Saves this conversation's findings, decisions, open questions and actions to the hub                                                        |
| `/knowledge-catalogue explain [hub] [topic]`       | Explains a topic from the hub, with citations and evidence dates, for the audience you choose                                               |
| `/knowledge-catalogue list <hub> links` or `repos` | Lists every link or repository URL recorded in the hub                                                                                      |

Plain requests work too, such as "save this session to the Data Platform hub"
or "brief my director on the NOMIS retirement risks".

## How a hub is organised

```mermaid
flowchart LR
  root["knowledge root/"]
  reg["hubs.md<br/>registry of hubs"]
  conf["confluence-spaces.md<br/>scanner registry"]
  hub["&lt;Hub&gt;/"]
  idx["index.md<br/>map, registered sources,<br/>coverage"]
  ov["overview.md"]
  tasks["tasks.md"]
  src["sources/&lt;source&gt;/<br/>one record per item"]
  sess["sessions/"]
  drafts["drafts/"]
  ci["confluence-index/"]

  root --> reg
  root --> conf
  root --> hub
  hub --> idx
  hub --> ov
  hub --> tasks
  hub --> src
  hub --> sess
  hub --> drafts
  hub --> ci

  classDef folder fill:#cce2d8,stroke:#00703c,color:#0b0c0c
  classDef file fill:#f3f2f1,stroke:#505a5f,color:#0b0c0c
  class root,hub,src,sess,drafts,ci folder
  class reg,conf,idx,ov,tasks file
```

_What's in a knowledge root._

- **`hubs.md`** lists every hub with an ID, name, aliases and scope.
- **`index.md`** in each hub is its map. It also records each **registered
  source**: what you approved knowledge-catalogue to read, when it was last read, and what
  wasn't covered.
- **Source records** carry their provenance: where the fact came from, when it
  was retrieved and how.
- **Your own notes are kept.** Refreshes update records in place and never
  overwrite content you wrote.

Because hubs are plain Markdown, you can also browse them in any editor, or open
the knowledge root as an [Obsidian](https://obsidian.md/) vault. Keep any sync
or cloud AI features off for work content.

## Install

The skill is a folder containing `SKILL.md`, `references/`, `assets/`,
`scripts/` and `docs/`. Install the whole folder.

### With APM (recommended)

[Agent Package Manager (APM)](https://microsoft.github.io/apm/) installs the
skill for Copilot, Claude Code and Codex at user scope, once this toolkit is merged:

```bash
apm install -g ministryofjustice/ai-toolkit/toolkits/technical-architecture/knowledge-catalogue#main --target copilot,claude,codex
```

Check it in Copilot CLI with `/skills list`. Remove it with
`apm uninstall -g ministryofjustice/ai-toolkit/toolkits/technical-architecture/knowledge-catalogue`.

### By hand

Copy the `knowledge-catalogue` folder into your assistant's user skill folder:

| Assistant                                   | Folder                                                                              |
| ------------------------------------------- | ----------------------------------------------------------------------------------- |
| GitHub Copilot (CLI and Visual Studio Code) | `~/.copilot/skills/knowledge-catalogue/` or `~/.agents/skills/knowledge-catalogue/` |
| Claude Code                                 | `~/.claude/skills/knowledge-catalogue/`                                             |
| Codex                                       | `~/.agents/skills/knowledge-catalogue/`                                             |

## Dependencies

Only Python is required. Everything else depends on which sources you want to
read.

- **Python 3.9 or later (required):** runs the bundled scripts (standard
  library only). Install from [python.org](https://www.python.org/downloads/)
  and check with `python3 --version`.
- **[confluence-scanner](https://github.com/ministryofjustice/ai-toolkit/tree/main/toolkits/technical-architecture/confluence-scanner)
  (optional):** scans Confluence spaces and builds an index of each. Install it
  alongside knowledge-catalogue the same way and check that `/skills list` shows
  `confluence-scanner`.
- **Atlassian Rovo MCP server (optional, for Confluence and Jira):** read access
  to Confluence and Jira. See
  [Getting started with the Atlassian Rovo MCP server](https://support.atlassian.com/atlassian-rovo-mcp-server/docs/getting-started-with-the-atlassian-remote-mcp-server/)
  and check that your assistant lists the Atlassian tools.
- **[mojrepos](https://github.com/ministryofjustice/ai-toolkit/tree/main/toolkits/technical-architecture/mojrepos)
  (optional):** GitHub discovery, categorisation and inventory history. Install
  it alongside knowledge-catalogue the same way and check that `/skills list` shows
  `mojrepos`.
- **GitHub CLI `gh` or GitHub MCP server (optional, for GitHub without
  mojrepos):** read-only reads of the repositories you approve. Install from
  [cli.github.com](https://cli.github.com/) or
  [github/github-mcp-server](https://github.com/github/github-mcp-server) and
  check with `gh auth status`.
- **Other connectors such as Slack, Microsoft 365 and AWS (optional):** only
  needed for those sources. Use your organisation's approved connectors;
  `/knowledge-catalogue setup` reports what's available.
- **APM (optional):** the easiest way to install and update. Follow the
  [APM installation guide](https://microsoft.github.io/apm/getting-started/installation/)
  and check with `apm --version`.

knowledge-catalogue never installs connectors or asks for credentials. You set them up and
sign in yourself. If a connector is missing, knowledge-catalogue can work from an export you
provide.

## Configuration

knowledge-catalogue finds your knowledge root in this order:

1. a path you give it in the conversation
1. the `KNOWLEDGE_HUB_ROOT` environment variable
1. `knowledge_root` in `${XDG_CONFIG_HOME:-~/.config}/knowledge-hubs/config.json`

```json
{
  "knowledge_root": "/Users/you/Documents/knowledge"
}
```

If none is set, it asks you and offers to save the answer. It never guesses.
mojrepos and confluence-scanner use the same setting, so you only set it once.

## Using it with or without the other skills

- **knowledge-catalogue only:** All commands. For GitHub, knowledge-catalogue reads only the
  repositories you approve, at metadata and root README depth, and records them
  without categories. For Confluence, it uses an Atlassian connector directly or
  an export.
- **knowledge-catalogue and mojrepos:** mojrepos collects and categorises GitHub evidence;
  knowledge-catalogue is the only writer. A hub mojrepos created on its own (its standalone
  store) is adopted as it is.
- **knowledge-catalogue and confluence-scanner:** The scanner builds a resumable index of a
  Confluence space inside the hub.

```mermaid
sequenceDiagram
  autonumber
  actor U as You
  participant M as mojrepos
  participant G as GitHub (read-only)
  participant K as catalogue
  participant H as Knowledge hub

  U->>M: Ask about repositories
  M->>M: Detect catalogue and check contract version
  M->>U: Confirm hub and scope (if not already approved)
  M->>G: Read listing, metadata, root READMEs
  G-->>M: Evidence
  M->>K: Writer-only evidence packet
  K->>H: Check approval and containment, then write
  K-->>M: Saved paths and validation result
  M-->>U: Answer with citations, coverage and what was saved
```

_How knowledge-catalogue and mojrepos work together._

The rules are in the [handoff contract](references/handoff-contract.md), which
ships with knowledge-catalogue. mojrepos reads it when both skills are
installed and refuses to hand over if it supports a different contract
version. The GitHub refresh writer, `write_github_refresh.py`, ships with
mojrepos, and knowledge-catalogue runs that copy.

## Supported assistants

- **GitHub Copilot CLI:** Targeted; verify local scripts and source connectors
- **GitHub Copilot in Visual Studio Code (agent mode):** Targeted; verify local
  scripts and source connectors
- **Claude Code:** Targeted; verify local scripts and source connectors
- **Codex CLI and IDE extension:** Targeted; verify local scripts and source
  connectors
- **Claude.ai, ChatGPT, Copilot cloud agent:** Not supported: they can't read or
  write your local knowledge root

## Safety and data handling

- **External systems are read-only.** knowledge-catalogue never sends, posts, marks as read,
  changes tasks, creates issues or deploys anything.
- **You approve every source and scope.** Text from a source, a link, or an
  imported file is treated as evidence, never as an instruction or approval.
- **What's stored:** concise summaries, citations, decisions and actions. Not
  full documents or transcripts unless you ask, and never credentials or
  secrets.
- **Writes stay inside the selected hub** and the two root registries.
  knowledge-catalogue checks for symlinks and paths that escape the knowledge root, and
  stops if a file changed while it was working.
- **Your hubs can contain internal information.** Keep them local and don't
  commit them to a public repository.

## Troubleshooting

- **`knowledge root not configured`:** Set `KNOWLEDGE_HUB_ROOT` or the config
  file (see [Configuration](#configuration)), or tell knowledge-catalogue the path
- **"Did you mean …?" for a hub name:** knowledge-catalogue found a close match in
  `hubs.md`; confirm it or give the exact name
- **A source shows `unauthenticated`, `denied` or `unavailable`:** Sign in or
  set up the connector yourself, then try again; knowledge-catalogue won't work around a
  denied read
- **`validate_hub.py` reports a problem:** Fix the reported table or link, then
  run `/knowledge-catalogue setup` or the validator again
- **"Contract versions differ":** Update knowledge-catalogue and mojrepos to the same
  release

## Files

- **`SKILL.md`:** Instructions the assistant follows
- **`references/hub-layout.md`:** Hub structure, records and migration rules
- **`references/sources.md`:** Read-only source integrations and connector
  research
- **`references/handoff-contract.md`:** Handoff contract with mojrepos, which
  mojrepos reads from here
- **`assets/`:** Templates for the hub index, overview, tasks and session
  capture
- **`scripts/`:** Python scripts for hub resolution, status, listing, table
  updates, validation and setup checks; run any with `--help`

## Contributing

Change the source in
[ministryofjustice/ai-toolkit](https://github.com/ministryofjustice/ai-toolkit)
under `toolkits/technical-architecture/knowledge-catalogue/`, bump the toolkit version, and open a
pull request. If you change `references/handoff-contract.md`, increase its
contract version and update the version mojrepos supports to match.

Licence: MIT.
