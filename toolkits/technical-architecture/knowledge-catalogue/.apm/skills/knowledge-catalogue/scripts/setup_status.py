#!/usr/bin/env python3
"""Report knowledge-catalogue setup status with fixes for anything missing.

Checks the knowledge root, hub registry and indexes, companion skills, the gh
CLI sign-in and whether an Atlassian MCP server is configured for Copilot CLI.
Only read-only status commands are run (`gh auth status`, `copilot mcp list`),
and their raw output is never printed. It doesn't check in-session tools; use
tool search for that.

Usage:
  python3 setup_status.py [--json] [--knowledge-root DIR]
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from hubkit import CONFIG_HELP, config_path, load_hubs, read_config

SKILL_DIR = Path(__file__).resolve().parent.parent
ROVO_GUIDES = "confluence-scanner references/install-rovo-macos.md or install-rovo-windows.md"


def run(cmd: list, timeout: int = 20) -> tuple:
    """Run a read-only status command; return (exit code or None, combined output)."""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, str(exc)


def check(name: str, ok: bool | None, required: bool, detail: str, fix: str = "") -> dict:
    """Build one check result."""
    return {"check": name, "ok": ok, "required": required, "detail": detail, "fix": fix}


def resolve_root(explicit: str) -> tuple[Path | None, str]:
    """Return (knowledge root or None, where it came from)."""
    source, value = "", explicit
    if value:
        source = "--knowledge-root"
    elif os.environ.get("KNOWLEDGE_HUB_ROOT"):
        source, value = "KNOWLEDGE_HUB_ROOT", os.environ["KNOWLEDGE_HUB_ROOT"]
    elif read_config().get("knowledge_root"):
        source, value = str(config_path()), read_config()["knowledge_root"]
    return (Path(value).expanduser().resolve() if value else None), source


def root_checks(root: Path | None, source: str) -> list:
    """Check the knowledge root, hub registry and Confluence space registry."""
    checks = [
        check(
            "Knowledge root configured",
            bool(root and root.is_dir()),
            True,
            f"{root} (from {source})" if root else "not set",
            CONFIG_HELP,
        )
    ]
    if root and (root / "hubs.md").is_file():
        hubs = load_hubs(root)
        missing = [h["id"] for h in hubs if not Path(h["index"]).is_file()]
        checks.append(
            check(
                "Hub registry (hubs.md)",
                not missing,
                True,
                f"{len(hubs)} hubs" + (f"; missing index: {', '.join(missing)}" if missing else ""),
                "Fix the index links in hubs.md, or run /knowledge-catalogue learn to create a hub",
            )
        )
    else:
        checks.append(
            check(
                "Hub registry (hubs.md)",
                False,
                True,
                "not found",
                "Create hubs.md in the knowledge root, or run /knowledge-catalogue learn <hub>",
            )
        )
    checks.append(
        check(
            "Confluence space registry",
            bool(root and (root / "confluence-spaces.md").is_file()),
            False,
            "confluence-spaces.md",
            "Created automatically by the first confluence-scanner scan",
        )
    )
    return checks


def companion_checks() -> list:
    """Check that the companion skills are installed next to knowledge-catalogue."""
    checks = []
    for skill in ("mojrepos", "confluence-scanner"):
        found = (SKILL_DIR.parent / skill / "SKILL.md").is_file()
        checks.append(
            check(
                f"Companion skill: {skill}",
                found,
                False,
                (
                    "installed next to knowledge-catalogue"
                    if found
                    else "not found next to knowledge-catalogue"
                ),
                f"Install the {skill} skill from the same source as knowledge-catalogue",
            )
        )
    return checks


def gh_check() -> dict:
    """Check the GitHub CLI is installed and signed in."""
    if shutil.which("gh"):
        code, _ = run(["gh", "auth", "status"])
        return check(
            "GitHub CLI signed in",
            code == 0,
            False,
            "gh auth status " + ("ok" if code == 0 else "failed"),
            "Run `gh auth login` yourself (needed for GitHub and mojrepos reads)",
        )
    return check(
        "GitHub CLI signed in",
        False,
        False,
        "gh not installed",
        "Install the GitHub CLI, then `gh auth login`",
    )


def atlassian_check() -> dict:
    """Check whether Copilot CLI has an Atlassian MCP server configured."""
    if shutil.which("copilot"):
        code, out = run(["copilot", "mcp", "list"])
        has = code == 0 and "atlassian" in out.lower()
        rovo = code == 0 and "mcp.atlassian.com" in out.lower()
        detail = (
            "Rovo MCP server configured"
            if rovo
            else (
                "an Atlassian server is configured (not mcp.atlassian.com)"
                if has
                else "no Atlassian server in Copilot CLI config"
            )
        )
        return check("Atlassian MCP for Copilot CLI", has, False, detail, f"See {ROVO_GUIDES}")
    return check(
        "Atlassian MCP for Copilot CLI",
        None,
        False,
        "copilot CLI not installed; check VS Code's MCP server list",
        f"See {ROVO_GUIDES}",
    )


def print_checks(checks: list) -> None:
    """Print check results as text."""
    done = sum(1 for c in checks if c["ok"])
    print(f"Setup status: {done}/{len(checks)} checks pass")
    for c in checks:
        mark = "✓" if c["ok"] else ("–" if c["ok"] is None else "✗")
        need = "" if c["ok"] else (" REQUIRED" if c["required"] else " optional")
        print(f"{mark}{need} {c['check']}: {c['detail']}")
        if not c["ok"] and c["fix"]:
            print(f"    fix: {c['fix']}")


def main() -> int:
    """Print setup status; exit 1 if a required check fails."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--knowledge-root", default="")
    a = ap.parse_args()
    checks = [
        check(
            "Python 3.9+",
            sys.version_info >= (3, 9),
            True,
            sys.version.split()[0],
            "Install Python 3.9 or newer",
        )
    ]
    checks += root_checks(*resolve_root(a.knowledge_root))
    checks += companion_checks()
    checks += [gh_check(), atlassian_check()]

    if a.json:
        print(json.dumps({"skill_dir": str(SKILL_DIR), "checks": checks}, indent=1))
    else:
        print_checks(checks)
    return 0 if all(c["ok"] for c in checks if c["required"]) else 1


if __name__ == "__main__":
    sys.exit(main())
