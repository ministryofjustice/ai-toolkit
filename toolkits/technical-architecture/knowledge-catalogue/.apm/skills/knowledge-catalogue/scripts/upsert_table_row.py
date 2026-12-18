#!/usr/bin/env python3
"""Insert or replace one row in a Markdown table inside a hub file (no network).

Use it for index coverage rows, registrations, session/navigation tables and
task registers instead of hand-editing table text. The row is matched on one
key column; other rows, user notes and text outside the table are untouched.

Usage:
  python3 upsert_table_row.py --hub HUB --file REL_PATH --section "Heading"
      --key-col "Registration ID" --row '{"Registration ID": "x", ...}'
      [--expect-sha SHA256] [--dry-run] [--knowledge-root DIR]
  python3 upsert_table_row.py --registry hubs|confluence-spaces --key-col "Hub ID" --row '{...}'

--registry targets one of the two root registries knowledge-catalogue may write
(hubs.md or confluence-spaces.md) instead of a hub file.

--row is JSON keyed by column header; missing columns keep their old value on
replace, or are left empty on insert. --expect-sha makes the write fail if the
file changed since you read it (get the value from a previous run's output or
`shasum -a 256`). Prints the file's new SHA-256.
"""

import argparse
import json
import sys
from pathlib import Path

from hubkit import (
    add_root_arg,
    atomic_write,
    contained,
    die,
    find_table,
    hub_from_arg,
    knowledge_root,
    render_row,
    sha256,
    split_row,
)


def target_path(a: argparse.Namespace, root: Path) -> Path:
    """Resolve the file to edit from --registry or --hub/--file, refusing unsafe paths."""
    if a.registry:
        if a.hub or a.file:
            die("use either --registry or --hub/--file")
        path = root / f"{a.registry}.md"
    else:
        if not (a.hub and a.file):
            die("--hub and --file are required unless --registry is used")
        hub_dir = Path(hub_from_arg(root, a.hub)["dir"])
        path = hub_dir / a.file
        if not contained(path, hub_dir):
            die(f"refusing to write outside the hub: {path}")
    if not path.is_file():
        die(f"no such file: {path}")
    if a.expect_sha and sha256(path) != a.expect_sha:
        die(f"{path} changed since it was read (SHA mismatch); re-read before writing", 4)
    return path


def upsert(lines: list, span: tuple[int, int], key_col: str, row: dict) -> str:
    """Replace the row whose key matches, or insert it at the table end; return the action."""
    header = split_row(lines[span[0]])
    for i in range(span[0] + 2, span[1]):
        current = dict(zip(header, split_row(lines[i])))
        if current.get(key_col, "") == str(row[key_col]):
            lines[i] = render_row(header, {**current, **row})
            return "replaced"
    lines.insert(span[1], render_row(header, row))
    return "inserted"


def main() -> int:
    """Upsert the row and print the action and new SHA-256."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--hub")
    ap.add_argument("--file", help="path relative to the hub directory")
    ap.add_argument("--registry", choices=["hubs", "confluence-spaces"])
    ap.add_argument("--section", default="", help="heading text above the table (any level)")
    ap.add_argument("--key-col", required=True)
    ap.add_argument("--row", required=True)
    ap.add_argument("--expect-sha", default="")
    ap.add_argument("--dry-run", action="store_true")
    add_root_arg(ap)
    a = ap.parse_args()
    path = target_path(a, knowledge_root(a.knowledge_root))

    row = json.loads(a.row)
    if a.key_col not in row:
        die(f"--row must include the key column {a.key_col!r}")
    lines = path.read_text().split("\n")
    span = find_table(lines, a.section)
    if not span:
        die(f"no table found under heading {a.section!r} in {path}")
    header = split_row(lines[span[0]])
    unknown = set(row) - set(header)
    if unknown:
        die(f"unknown columns {sorted(unknown)}; table columns are {header}")
    if a.key_col not in header:
        die(f"key column {a.key_col!r} not in table columns {header}")

    action = upsert(lines, span, a.key_col, row)
    text = "\n".join(lines)
    if a.dry_run:
        print(f"DRY RUN: would have {action} row {row[a.key_col]!r} in {path}")
        return 0
    atomic_write(path, text)
    print(f"{action} row {row[a.key_col]!r} in {path}\nsha256 {sha256(path)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
