#!/usr/bin/env python3
"""Summarise a hub's registrations, refresh ages, sessions and open tasks (no network).

Use it before refresh, explain or session work to see what is stale without
reading every file. Ages come from "Last successful read (UTC)" in the hub
index's "Coverage and refresh attempts" table.

Usage:
  python3 hub_status.py HUB [--max-age-days N] [--json] [--knowledge-root DIR]

With --max-age-days, live registrations older than N days (or with no
successful read) are flagged as due. One-off imports are never due.
"""

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from hubkit import add_root_arg, hub_from_arg, knowledge_root, read_table


def parse_time(text: str) -> datetime | None:
    """Parse the first date (and optional time) in text as UTC."""
    m = re.search(r"(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}:\d{2})(?::\d{2})?)?", text or "")
    if not m:
        return None
    return datetime.fromisoformat(f"{m.group(1)}T{m.group(2) or '00:00'}:00+00:00")


def coverage_rows(index: str, registrations: dict, max_age_days: float | None) -> list:
    """Summarise each coverage row with its age and, if requested, whether it is due."""
    now = datetime.now(timezone.utc)
    coverage = []
    for r in read_table(index, "Coverage and refresh attempts"):
        rid = r.get("Registration ID", "")
        last = parse_time(r.get("Last successful read (UTC)", ""))
        age = round((now - last).total_seconds() / 86400, 1) if last else None
        due = None
        is_import = "import" in registrations.get(rid, {}).get("Type", "").lower()
        if max_age_days is not None and not is_import:
            due = age is None or age > max_age_days
        coverage.append(
            {
                "registration": rid,
                "type": registrations.get(rid, {}).get("Type", ""),
                "status": r.get("Status", ""),
                "last_success": last.isoformat() if last else None,
                "age_days": age,
                "due": due,
            }
        )
    return coverage


def count_open_tasks(tasks_file: Path) -> int:
    """Count tasks.md rows that are not done, cancelled or blank."""
    open_tasks = 0
    if tasks_file.exists():
        for t in read_table(tasks_file.read_text()):
            if (t.get("Status", "") or "").strip().lower() not in ("done", "cancelled", ""):
                open_tasks += 1
    return open_tasks


def main() -> int:
    """Print the hub status as text or JSON."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("hub")
    ap.add_argument("--max-age-days", type=float)
    ap.add_argument("--json", action="store_true")
    add_root_arg(ap)
    a = ap.parse_args()
    hub = hub_from_arg(knowledge_root(a.knowledge_root), a.hub)
    hub_dir = Path(hub["dir"])
    index = Path(hub["index"]).read_text(encoding="utf-8")

    registrations = {
        r.get("Registration ID", ""): r for r in read_table(index, "Registered sources")
    }
    coverage = coverage_rows(index, registrations, a.max_age_days)
    open_tasks = count_open_tasks(hub_dir / "tasks.md")
    sessions = (
        sorted((hub_dir / "sessions").glob("*.md")) if (hub_dir / "sessions").is_dir() else []
    )

    out = {
        "hub": hub["id"],
        "name": hub["name"],
        "dir": str(hub_dir),
        "coverage": coverage,
        "registrations_without_coverage": sorted(
            set(registrations) - {c["registration"] for c in coverage}
        ),
        "open_tasks": open_tasks,
        "sessions": len(sessions),
        "latest_session": sessions[-1].name if sessions else None,
    }
    if a.json:
        print(json.dumps(out, indent=1))
        return 0
    print(f"{hub['name']} ({hub['id']}): {open_tasks} open tasks, {len(sessions)} session records")
    for c in coverage:
        age = "never" if c["age_days"] is None else f"{c['age_days']} days ago"
        flag = " DUE" if c["due"] else ""
        print(
            f"  {c['registration']}: last success {c['last_success'] or 'none'} "
            f"({age}){flag} [{c['status']}]"
        )
    for r in out["registrations_without_coverage"]:
        print(f"  {r}: registered, no coverage row")
    return 0


if __name__ == "__main__":
    sys.exit(main())
