#!/usr/bin/env python3
"""Resolve a hub by ID, name, alias or directory, or list all hubs (no network).

Usage:
  python3 resolve_hub.py QUERY [--json] [--knowledge-root DIR]
  python3 resolve_hub.py --list [--json]

Exit codes: 0 resolved, 3 not found or ambiguous (suggestions printed), 2 config error.
"""

import argparse
import json
import sys

from hubkit import add_root_arg, knowledge_root, load_hubs, resolve_hub


def main() -> int:
    """Resolve a hub query or list all hubs."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("query", nargs="?")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--json", action="store_true")
    add_root_arg(ap)
    a = ap.parse_args()
    root = knowledge_root(a.knowledge_root)

    if a.list or not a.query:
        hubs = load_hubs(root)
        if a.json:
            print(json.dumps({"knowledge_root": str(root), "hubs": hubs}, indent=1))
        else:
            print(f"knowledge root: {root}")
            for h in hubs:
                print(f"{h['id']} | {h['name']} | {h['dir']}")
        return 0

    hub, suggestions = resolve_hub(root, a.query)
    if hub:
        print(
            json.dumps(hub, indent=1)
            if a.json
            else f"id: {hub['id']}\nname: {hub['name']}\ndir: {hub['dir']}\nindex: {hub['index']}"
        )
        return 0
    if a.json:
        print(json.dumps({"query": a.query, "suggestions": suggestions}, indent=1))
    elif suggestions:
        print(f"No single hub matches {a.query!r}. Did you mean:")
        for h in suggestions:
            print(f"  {h['name']} ({h['id']})")
    else:
        print(f"No hub matches {a.query!r}. Use --list to see all hubs.")
    return 3


if __name__ == "__main__":
    sys.exit(main())
