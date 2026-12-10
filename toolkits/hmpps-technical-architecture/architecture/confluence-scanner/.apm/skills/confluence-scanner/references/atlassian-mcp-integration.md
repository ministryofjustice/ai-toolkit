# Atlassian MCP access for the scanner

Read this before a scan or refresh when choosing how to reach Confluence. It
covers tool selection, connection checks and where users find setup help. It
does not change the scope or safety rules in [SKILL.md](../SKILL.md).

## Access route

The scanner supports one route: the Atlassian Rovo MCP server, which this
toolkit declares as its MCP dependency (`https://mcp.atlassian.com/v2/mcp`).
Record the server used in the scan manifest.

Don't assume the server is connected, or rely on fixed tool names. Use tool
search to find Atlassian tools that can list accessible resources, list
spaces, list pages in a space and read a page, then read their schemas. Confirm
the connection with one read-only call, such as listing accessible resources,
which also gives you the `cloudId`.

If no suitable Atlassian tools are available, or the user isn't signed in,
stop live scanning and point the user to the setup links below. On denied
access, stop and report it; never bypass it through another route or account.
Browser-only scanning is not supported.

## Tool choice

Tool names and parameters below were correct when this guide was written.
Confirm them against the current schemas before use.

| Need                                      | Typical tool                          | Notes                                                               |
| ----------------------------------------- | ------------------------------------- | ------------------------------------------------------------------- |
| Resolve space key → stable ID             | `getConfluenceSpaces` (`keys` filter) | Returns space ID used for page listing                              |
| Enumerate every page                      | `getPagesInConfluenceSpace`           | `spaceId`, `status=current`, follow `cursor` until none is returned |
| Read a page body and version              | `getConfluencePage`                   | `pageId` may also accept tiny-link IDs from `/wiki/x/` URLs         |
| Resolve a link when only a title is known | `searchConfluenceUsingCql`            | A candidate only. Confirm the ID with `getConfluencePage`           |
| Anything else                             | Generic `fetch`                       | Read-only GET only; prefer the specific tools above                 |

If the MCP server cannot enumerate or retrieve the approved pages, report the
limitation and preserve the checkpoint rather than switching to browser access.

## Errors

The bundled helper does not retry or back off. The agent must handle errors:

- 429 or other transient errors: wait, retry a bounded number of times, then
  record the page as failed and continue. Honour any retry-after guidance.
- 401 or expired session: stop and ask the user to sign in again. Don't
  repeat unauthenticated requests.
- 403 or restricted page: record it as restricted with the reason. Never try
  to get it another way.

## User setup

Setup and sign-in are the user's. Point them to the official documentation
rather than giving step-by-step instructions:

- Atlassian:
  [getting started with the Atlassian Rovo MCP server](https://support.atlassian.com/atlassian-rovo-mcp-server/docs/getting-started-with-the-atlassian-remote-mcp-server/)
- GitHub Copilot CLI:
  [adding MCP servers](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-mcp-servers)
- Visual Studio Code:
  [MCP servers](https://code.visualstudio.com/docs/agent-customization/mcp-servers)
- Other assistants: their own MCP documentation

New tools usually appear only in a new session, so the user may need to restart
and resume from the checkpoint. Never ask for API tokens or passwords in chat,
or write them to the workspace, the knowledge base, `.vscode/` or `.copilot/`
files.
