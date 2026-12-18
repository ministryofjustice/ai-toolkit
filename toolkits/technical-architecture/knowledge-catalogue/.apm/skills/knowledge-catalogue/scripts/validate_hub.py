#!/usr/bin/env python3
"""Check a hub's Markdown before reporting a save as successful (no network).

Checks: table rows have the header's column count (catches unescaped pipes),
relative links resolve (URL-encoded spaces allowed), links stay inside the
knowledge root, duplicate keys in tables whose first column is one of
--unique-keys, and leftover *.tmp files from interrupted writes. Site-relative
links ("/path") copied from source content are ignored. Coverage tables can
legitimately repeat a registration, one row per attempt, so their keys aren't checked.

Usage:
  python3 validate_hub.py HUB [--files REL_PATH ...] [--unique-keys "Task ID" ...]
      [--knowledge-root DIR]

--files limits checks to the files you just changed. Exit 1 if problems are
found; each is printed as path:line: message.
"""

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote

from hubkit import (
    add_root_arg,
    contained,
    hub_from_arg,
    is_separator,
    iter_files,
    knowledge_root,
    split_row,
)

LINK = re.compile(r"\]\((?!https?:|mailto:|#)([^)\s]+)\)")
TEMPLATE_HINT = re.compile(r"<[^>]+>")


def check_table_line(path: Path, n: int, line: str, table: dict, problems: list) -> None:
    """Check one table line against the current table's header width and unique keys."""
    cols = len(split_row(line))
    if table["cols"] is None:
        table["cols"] = cols
        first = split_row(line)[0].lower() if cols else ""
        table["keys"] = {} if first in table["unique"] else None
    elif is_separator(line):
        pass
    elif cols != table["cols"]:
        problems.append(f"{path}:{n}: table row has {cols} columns, header has {table['cols']}")
    elif table["keys"] is not None:
        keys = table["keys"]
        k = split_row(line)[0]
        if k in keys:
            problems.append(f"{path}:{n}: duplicate key {k!r} (first at line {keys[k]})")
        keys[k] = n


def check_links(path: Path, n: int, line: str, root: Path, problems: list) -> None:
    """Check that relative links on a line resolve and stay inside the knowledge root."""
    for m in LINK.finditer(line):
        target = m.group(1).split("#")[0]
        if not target or target.startswith("/") or TEMPLATE_HINT.search(target):
            continue
        dest = path.parent / unquote(target)
        if not contained(dest, root):
            problems.append(f"{path}:{n}: link leaves the knowledge root: {target}")
        elif not dest.exists():
            problems.append(f"{path}:{n}: broken link: {target}")


def check_file(path: Path, root: Path, problems: list, unique: set) -> None:
    """Append table and link problems found in one Markdown file."""
    lines = path.read_text(encoding="utf-8", errors="replace").split("\n")
    in_code = False
    table: dict = {"cols": None, "keys": {}, "unique": unique}
    for n, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if line.startswith("|"):
            check_table_line(path, n, line, table, problems)
        else:
            table["cols"] = None
        check_links(path, n, line, root, problems)


def main() -> int:
    """Validate the hub (or the listed files) and print any problems."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("hub")
    ap.add_argument("--files", nargs="*")
    ap.add_argument(
        "--unique-keys",
        nargs="*",
        default=["Task ID", "Hub ID"],
        help="first-column headers whose values must be unique",
    )
    add_root_arg(ap)
    a = ap.parse_args()
    root = knowledge_root(a.knowledge_root)
    hub = hub_from_arg(root, a.hub)
    hub_dir = Path(hub["dir"])
    files = [hub_dir / f for f in a.files] if a.files else list(iter_files(hub_dir))
    problems: list[str] = []
    for f in files:
        if not f.is_file():
            problems.append(f"{f}: missing")
            continue
        check_file(f, root, problems, {k.lower() for k in a.unique_keys})
    problems += [f"{t}: leftover temporary file" for t in iter_files(hub_dir, (".tmp",))]
    for p in problems:
        print(p)
    print(f"{hub['id']}: {len(files)} files checked, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
