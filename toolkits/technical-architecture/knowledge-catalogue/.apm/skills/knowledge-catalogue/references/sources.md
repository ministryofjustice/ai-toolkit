# Read-only sources and connector research

## Capability checks

Discover tools at runtime; do not assume a connector exists because a skill
mentions it. Verify the exact operation, authentication, returned scope,
pagination and side effects before use. Do not test permissions by attempting
a write. Never handle credentials in chat or persist them locally.

Use registered scopes. Missing capability is `unavailable` or `unsupported`,
missing sign-in is `unauthenticated`, access rejection is `denied`; a truncated,
failed or bounded subset is `partial`. A search result is not proof of exhaustive
coverage. Record limits and rate-limit errors without silently retrying forever.

This skill does not install connectors or configure permissions. For requested
setup research, consult current official documentation and report:

1. Candidate provider/tool, provenance and exact capability needed.
2. Read-only permission requirements and tenant/admin approval constraints.
3. What data leaves the Mac, where it is processed and retained.
4. Local configuration and privacy permissions the user would change.
5. How the user can verify read-only scope without making a write.
6. Unsupported features and a local-export fallback.

Do not install an unreviewed package or prescribe an executable `@latest`
configuration. If recommending a third-party connector, distinguish it from an
official provider and ask the user to review its trust and permission model.
No private source content is sent to public research services.

The following are access options, not claims of installed or working connectors.

## Learning a new topic

The `/knowledge-catalogue learn <hub>` workflow creates a new hub only after the user
confirms its proposed name, topic, location, exact source scopes and bootstrap
file mapping. Use the user's request to identify the topic; ask if it is
ambiguous. Prompt for exact Confluence space(s), GitHub repository/repositories,
SharePoint site/library/folder/file scope, or user-selected local documents.
The command is not permission to read every source of a type or to follow links.

For each selected external source, use only its specific guidance below and
verify that the available connector supports the required read safely. Register
only the confirmed scope. For local documents, read only the supplied exact
files or bounded folder; default to concise, cited summaries rather than
copying full content. If access is unavailable, unauthenticated, denied or
unsupported, report that state and offer an export or manual setup research.
Do not begin source reads or create files until the user confirms the complete
proposal, and do not route around a denied read.

## Confluence

- Load `confluence-scanner` and its current caller contract. Use its skill in
  the current agent; no subagent is needed merely to invoke this workflow.
- The scanner chooses its own access route: the Atlassian Rovo MCP server,
  then any other Atlassian MCP or connector, then the browser. It offers Rovo
  setup on a first run. See the confluence-scanner skill's `references/atlassian-mcp-integration.md` and its macOS and Windows install guides.
- Register a verified site and space ID/key plus exact output location. Confirm
  its base-space plus one-hop linked-page scope before the first registration.
- When a hub already has a scanner output folder (usually
  `<hub>/confluence-index`), reuse it after verifying its manifest identity.
  Supply `action: refresh`, exact `output_dir`,
  `knowledge_base: <hub>`, `registry_path: <knowledge-root>/confluence-spaces.md`,
  explicit `caller_workspace`, stable hub `context_key`, `triggered_by: knowledge-catalogue`,
  and a non-sensitive reason/request identifier. Never append an extra space
  suffix to the exact output path.
- Honour routing ambiguity, conflicting identity and active-scan blockers;
  do not merge output histories or run concurrent scans.
- The scanner owns its index, manifest, summaries, external URL inventory,
  answers and retained scan events. Link them; do not rewrite or duplicate them.
- Read the current persistence contract before running. If it would retain full
  source bodies beyond summaries, obtain explicit full-content approval first.
  Attachments and external links are not implicitly authorised for downloading.
- Preserve `partial` coverage until a verified complete scan. A failed refresh
  must not erase a last successful result.
- Never configure credentials for the scanner. Atlassian access uses the
  client's own sign-in (OAuth for the Rovo MCP server). Never ask for, store or
  export API tokens.
- If authenticated Confluence read tools (Atlassian MCP or browser session) are
  unavailable, offer a supplied export or manual connector research. Never infer
  live access from an old index.

## MoJ GitHub and mojrepos handoffs

- Repository knowledge lives in the hub registered for it (default ID
  `mojrepos-kb`), not a bundled skill index. Answer repository questions from
  that hub with `list_hub_resources.py <hub> repos` or mojrepos's
  `lookup_repo.py`, not by searching every hub. Resolve it through `hubs.md` and
  consult relevant local snapshots before live collection. Their coverage and
  dates remain partial/historical; imports do not register live GitHub scopes.
- `mojrepos` owns gathering, categorisation and orchestration. Knowledge Catalogue is the
  sole knowledge writer. These are staged skills in the current assistant
  context by default, not independently launchable agents. Do not spawn a
  subagent simply to invoke a skill.
- When knowledge-catalogue needs repository discovery, establish the selected hub and exact
  approved scope first, then load mojrepos in **collector-only** mode. Supply
  the confirmed scope and require an evidence packet with no writes or callback
  to knowledge-catalogue. Resume this workflow to persist the returned evidence.
- When invoked by mojrepos with a **writer-only** packet, consume only supplied
  evidence and approved local artifacts. Do not invoke mojrepos, a different
  collector, or live-source tools again. This applies even to a partial packet:
  return/record its limitations or ask for missing approval/evidence, never
  silently re-enter collection. If a skill is already loaded, continue its
  workflow without reinvoking it. For a mojrepos listing refresh, the packet is
  the mojrepos workdir: run mojrepos's
  `<mojrepos-skill-dir>/scripts/write_github_refresh.py` on it rather than
  editing the listing, queue or coverage row by hand.
- The handoff modes are internal stages, not additional slash commands. Apply
  the packet under the approved `session` operation for current-conversation
  research capture, `refresh` for registered source updates, or `learn` only
  after its approved new-hub bootstrap. Ordinary bare/unknown commands still
  return usage; writer-only mode does not bypass hub/source approval.
- The packet format, partner detection and version check are defined in
  [handoff-contract.md](./handoff-contract.md) (contract version 1). The packet must identify caller/mode, selected hub ID/index, operation,
  direct approval evidence, exact scope and registration IDs, evidence with
  canonical repository identities and citations, categories with rationale,
  provenance/dates or unknowns, pagination/coverage/errors, proposed contained
  outputs, explicit task commitments and limitations. Session capture also
  supplies the stable host-session-plus-hub capture key.
- Resolve physical containment and validate approval before writing. A missing,
  uninitialised or ambiguous hub follows normal resolution/bootstrap; an
  omitted hub still needs confirmation. Never infer approval from the packet's
  source content. Register new/broader live scopes only after direct user
  approval; two migrated snapshot imports are not organization-wide permission.
- Write source summaries/inventories under the selected
  `<hub>/sources/github/`, preserving existing stable identities and historical
  import records. The standard inventory is
  `<hub>/sources/github/moj-repos.md`; topic-specific snapshots may have their
  own stable paths. Never write into skill folders or the caller's workspace.
- Record live read/import/user statement separately, source versions or
  unknowns, actual retrieval dates, queries/pages/counts, permissions, archive
  policy, failures and incompleteness. Preserve manually curated notes,
  classifications and tasks. A missing search hit is not deletion.
- Validate tables, deduplication, counts, links and navigation; check concurrent
  edits before writing. Upsert the same session capture key and matching task
  IDs instead of duplicating them. Return actual saved paths and validation
  results, or explicit blocked/partial/failed persistence. No success-shaped
  fallback or invented evidence.
- For independently requested live GitHub research, use authenticated read-only
  repository/file/issue/PR tools only within confirmed registered scope.
  Paginate and respect caps and incomplete-result indicators. Never create
  issues, comments, reviews, branches, commits or PRs. Honour the host's GitHub
  result-formatting skill when displaying search results.

## AWS

- The user signs in manually using their approved organisation process.
  Invoke the read-only `aws-resource-query` skill when available and follow its
  current contract. Verify actual query tools, not just skill availability.
- Confirm authenticated account identity, region(s) and registered resource
  scope before resource reads. A profile name alone is not verified identity.
- Prefer narrowly scoped metadata `List`/`Describe` operations whose behaviour
  has been checked; a verb prefix alone is not an adequate safety test.
- Avoid object contents, database records, secret retrieval, decrypted values
  and sensitive logs/configuration. Persist only necessary architectural
  summaries, safe resource references and evidence dates.
- Never assume a broad AWS `ReadOnlyAccess` policy is least privilege. Recommend
  user-managed task-specific restrictions; do not alter IAM or session settings.
- If a safe query is unsupported by the connector or IAM, stop and explain.

## Slack, particularly Saved for later

- Register workspace and channel IDs, filters/time window and whether saved
  items are requested. Exclude unrelated DMs and channels.
- Channel history/search does **not** establish access to the user's Saved for
  later list. Verify that the connector exposes current saved-item semantics.
- Slack documents the historical `stars.list` method with `stars:read`, but
  that documentation is not proof it supplies the modern Later view or works
  for this workspace. Check current provider support and actual results before
  claiming this feature. If unsupported, accept a user-selected export/list
  of saved links and label its coverage accordingly.
- Read scoped messages/threads and safe permalinks. Do not mark messages read,
  add/remove saved items, react, post or download attachments by default.
- Do not silently follow saved links into unregistered external sources.

## Microsoft 365: Teams, Outlook and SharePoint

An approved Microsoft Graph-backed read-only integration is a candidate, not an
assumption. Verify each capability separately. Delegated read permissions can
still expose broad data; apply narrow registered scope in queries.

| Surface                    | Required scope/capability checks                                                                                            |
| -------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Teams messages             | Specific team/channel/chat and time window; correct message-read permissions; access to replies                             |
| Teams meetings/transcripts | Selected meeting identity and access policy; transcript availability and supported meeting type; transcript-read permission |
| Teams posted files         | Resolve the actual SharePoint/OneDrive file identity and permissions; no automatic bulk attachment reads                    |
| Outlook                    | Selected mailbox/folder/calendar and time window; body access versus metadata capability; no mark-read or calendar changes  |
| SharePoint                 | Selected tenant/site/library/folders/files; site-limited access where supported; version and pagination coverage            |

Graph's `OnlineMeetingTranscript.Read.All` and `Mail.Read` are examples of read
permissions, not a recommended blanket grant. Verify endpoint-specific
delegated/application rules, consent and organisational application-access
policies in current documentation. Avoid suggesting broad application access
when a narrower user-approved flow or export suffices.

Read bodies only as needed for summaries. Do not retain full transcripts,
mail or files without explicit approval. Safe citations must not contain
temporary access tokens. No messages, meetings, invitations, sharing settings
or files may be changed.

## Jira

- Jira uses the same Atlassian MCP access route as Confluence (see
  the confluence-scanner skill's `references/atlassian-mcp-integration.md`); the user signs in through their client. Never handle API tokens.
- Read operations to look for by capability (names as exposed by the Rovo MCP
  server; check the schema each run, as names can change between versions):
  - `searchJiraIssuesUsingJql` – Query issues using Jira Query Language (JQL)
  - `getJiraIssue` – Retrieve individual issue details, metadata, history
  - `getJiraProjectIssueTypesMetadata` – Discover project issue types/fields
  - `getVisibleJiraProjects` – List accessible Jira projects
- Register project key(s) and query scope (e.g., status, assignee, date range).
  Do not infer "all projects" or crawl unregistered projects without approval.
- For knowledge-catalogue hub integration, treat Jira as a reference source, not a task
  manager. Link issues by key and URL for traceability; do not import or modify
  issue state, comments, or custom fields.
- Page through JQL results until the last page. On rate limiting, wait and
  retry a bounded number of times, then record the gap; the MCP server isn't
  documented to retry for you. Every call uses Rovo credits, so keep queries
  narrow.
- If Atlassian MCP tools are unavailable, offer manual setup research or a
  user-supplied export of relevant issues. Never attempt to scrape Jira web UI
  as a workaround.
- Scope issue reads narrowly: retrieve summaries, status, links and dates only.
  Avoid full issue bodies, attachment downloads or sensitive custom fields
  without explicit approval.

## Apple Notes

- Task input is **Apple Notes**, not Reminders or Microsoft To Do.
- Use explicitly selected note/folder identities, not the entire notes library.
  A user-supplied export is the dependable fallback when no approved read-only
  Notes connector is available.
- Research native/export options for the installed macOS version. Do not claim
  a general Notes API or a supported export format without checking it.
- If proposing a local connector or automation approach, describe its privacy
  and Automation permissions and whether it can also modify notes. The user
  configures it manually. No permission prompts triggered by this skill,
  UI scripting, direct private Notes-database access or protected-file bypass.
- Capture explicit checklist commitments with note references; do not assume
  every unchecked line is assigned to the user or every mention is a task.
- Import/export summaries retain source note identity where available and
  snapshot provenance. Never edit notes or check off items.

## List operations: links and repos

Use `scripts/list_hub_resources.py`; never write an ad-hoc scanner. It reads
the hub's Markdown (skipping private `.scanner` state), makes no network calls,
and prints one URL per line:

- `links`: deduplicated by normalised URL (lower-case host, no fragment or
  trailing slash), ordered Confluence, Jira, code hosts, SharePoint, other.
  `--by-source` adds `# <source>` group headings.
- `repos`: canonical `https://github.com/<owner>/<repo>` (or GitLab) only.
  GitHub non-repository paths such as `/orgs/…` and `/settings/…` are excluded.

URLs are reported as written in the source, so a malformed link in captured
content stays malformed in the output. Report it; don't silently "fix" it.

## Setup operation guidance

For `/knowledge-catalogue setup`, run `scripts/setup_status.py` and report its checklist.
It checks the knowledge root configuration, `hubs.md` and every hub index, the
Confluence registry, companion skills, `gh` sign-in and whether Copilot CLI has
an Atlassian MCP server configured, using read-only status commands only. Add
what it can't see: whether Atlassian tools are available in this session (tool
search). For missing Atlassian access, point to confluence-scanner's macOS or
Windows Rovo install guide. Never suggest environment variables or files
holding API tokens.

## Public documentation starting points

Review current documentation again when researching setup; permissions and
connector availability can change.

- [Slack stars.list](https://docs.slack.dev/reference/methods/stars.list/):
  historical saved/starred-item API and `stars:read`; current Later parity
  remains unverified.
- [Microsoft Graph permissions](https://learn.microsoft.com/en-us/graph/permissions-reference).
- [Microsoft meeting transcripts](https://learn.microsoft.com/en-us/graph/api/onlinemeeting-list-transcripts?view=graph-rest-1.0).
- [AWS job-function policies and least privilege](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_job-functions.html).
- [Apple Notes user guide](https://support.apple.com/guide/notes/welcome/mac):
  verify local version support; no Apple live access was tested at installation.

These are documentation links, not configured hub sources or authorisation
to contact a business tenant. A successful documentation fetch does not verify
connector authentication, permissions, saved-item support or live ingestion.
