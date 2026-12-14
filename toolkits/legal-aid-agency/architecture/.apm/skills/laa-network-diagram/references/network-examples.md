# LAA Network Diagram Examples

These bundled examples come from the `ministryofjustice/laa-architectural-diagrams`
corpus so the skill remains self-contained. All paths are relative to
`resources/examples/`.

## Example catalogue

| Resource | Pages | Use it to learn |
| --- | ---: | --- |
| `ApiService_Network.drawio` | 1 | Focused API/network LLD with a compact service boundary |
| `MultiPage_Service_Network.drawio` | 3 | Main network view plus supporting pages for a richer service |
| `WebService_Current_Proposed_Network.drawio` | 2 | Current and proposed comparison with consistent infrastructure views |
| `MultiService_Current_Proposed_Network.drawio` | 2 | Larger current and proposed network topology with higher dependency density |

Examples retain topology, icons, layout, and connector conventions while
replacing real service names, people, repository URLs, domains, account
identifiers, namespaces, and organisation-specific labels with generic
placeholders. Treat them as structural references, never as factual claims
about the LAA estate.

## Baseline principles

1. **Begin with context.** Make the service, external actors, and
   upstream/downstream systems identifiable before internal infrastructure.
2. **Expose operational boundaries.** Show hosting, network, environment, and
   namespace boundaries where they affect ownership, routing, security, or
   failure modes.
3. **Show meaningful flows.** Communicate direction and, where evidenced,
   protocol, synchronous or asynchronous behaviour, and data movement.
4. **Use multiple pages deliberately.** Separate current/proposed or
   pre/post-incident views when combining them would reduce clarity. Each page
   must answer a distinct engineering question.
5. **Keep LAA names recognisable.** Use names from repository evidence and
   expand acronyms where ambiguity would hinder a reader unfamiliar with the
   estate.
6. **Make uncertainty visible.** Surface assumptions and unresolved questions on
   the diagram rather than filling gaps with plausible infrastructure.
7. **Optimise for handover.** Enable developers, platform engineers, security
   reviewers, and support engineers to identify deployable units, dependencies,
   trust transitions, and failure surfaces quickly.

## Inspecting an example

Use `drawio_helper.py` rather than loading raw XML (the examples contain large
embedded base64 icons):

1. Run `python3 scripts/drawio_helper.py inspect resources/examples/<example.drawio>`
   (pass `--page <idx>` to inspect a single page, or `--cell <id>` for full
   style and coordinates of one cell). Fall back to `drawio-list_pages` and
   `drawio-get_page` only if Python is unavailable.
2. Note boundary hierarchy, visual vocabulary, legend structure, and label
   density.
3. Return to your working copy of `resources/Template_NetworkDiagram.drawio` and
   reproduce the useful conventions with target-repository evidence.

Never merge example XML wholesale into a deliverable: doing so can carry over
stale cell IDs, parent relationships, embedded metadata, or obsolete technology.
