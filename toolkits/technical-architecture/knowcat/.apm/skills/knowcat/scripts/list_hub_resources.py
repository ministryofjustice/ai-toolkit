#!/usr/bin/env python3
"""List the links or repositories recorded in a hub, without visiting them.

Local only: reads the hub's Markdown files (skipping private .scanner state).
Output is one URL per line, so it can be piped or counted.

Usage:
  python3 list_hub_resources.py HUB links [--by-source] [--knowledge-root DIR]
  python3 list_hub_resources.py HUB repos [--knowledge-root DIR]

HUB is a hub ID, name, alias (as in hubs.md) or hub directory.
"""

import argparse
import sys
from pathlib import Path
from urllib.parse import urlparse

from hubkit import (
    add_root_arg,
    extract_urls,
    hub_from_arg,
    iter_files,
    knowledge_root,
    normalise_url,
    repo_url,
)


def source_type(url: str) -> str:
    """Classify a URL as confluence, jira, code, sharepoint or other."""
    host = urlparse(url).netloc
    if "atlassian.net" in host:
        return "jira" if "/browse/" in url or "/jira/" in url else "confluence"
    if "github.com" in host or "gitlab" in host:
        return "code"
    if "sharepoint" in host:
        return "sharepoint"
    return "other"


ORDER = ["confluence", "jira", "code", "sharepoint", "other"]


def main() -> int:
    """Print the hub's links or repositories, one per line."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("hub")
    ap.add_argument("what", choices=["links", "repos"])
    ap.add_argument("--by-source", action="store_true", help="group links under source headings")
    add_root_arg(ap)
    a = ap.parse_args()
    hub = hub_from_arg(knowledge_root(a.knowledge_root), a.hub)

    found = set()
    for f in iter_files(Path(hub["dir"])):
        for u in extract_urls(f.read_text(encoding="utf-8", errors="replace")):
            if a.what == "repos":
                r = repo_url(u)
                if r:
                    found.add(r)
            else:
                found.add(normalise_url(u))

    if a.what == "repos":
        items = sorted(found, key=str.lower)
    else:
        items = sorted(found, key=lambda u: (ORDER.index(source_type(u)), u))
    try:
        current = None
        for u in items:
            if a.by_source and a.what == "links" and source_type(u) != current:
                current = source_type(u)
                print(f"# {current}")
            print(u)
    except BrokenPipeError:
        sys.stderr.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
