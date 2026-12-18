"""Shared helpers for knowledge-catalogue scripts: config, hub registry, tables, URLs, safe writes.

Standard library only. No network access.
"""

import argparse
import difflib
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Iterator, NoReturn
from urllib.parse import unquote, urlparse, urlunparse

CONFIG_HELP = (
    "Set the knowledge root with --knowledge-root, the KNOWLEDGE_HUB_ROOT environment "
    'variable, or {"knowledge_root": "/path"} in '
    "${XDG_CONFIG_HOME:-~/.config}/knowledge-hubs/config.json"
)
SKIP_DIRS = {".scanner", ".git", "__pycache__"}


def die(msg: str, code: int = 2) -> NoReturn:
    """Print an error to stderr and exit."""
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


# ---------- configuration ----------


def config_path() -> Path:
    """Return the shared knowledge-hubs config file path."""
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "knowledge-hubs" / "config.json"


def read_config() -> dict:
    """Return the shared config, or {} when there is none."""
    p = config_path()
    return json.loads(p.read_text()) if p.is_file() else {}


def knowledge_root(explicit: str = "", require_registry: bool = True) -> Path:
    """Resolve the knowledge root: explicit value, env var, then config file."""
    value = (
        explicit
        or os.environ.get("KNOWLEDGE_HUB_ROOT", "")
        or read_config().get("knowledge_root", "")
    )
    if not value:
        die(f"knowledge root not configured. {CONFIG_HELP}")
    root = Path(value).expanduser().resolve()
    if require_registry and not (root / "hubs.md").is_file():
        die(f"no hubs.md in knowledge root {root}. {CONFIG_HELP}")
    return root


def add_root_arg(ap: argparse.ArgumentParser) -> None:
    """Add the shared --knowledge-root argument."""
    ap.add_argument(
        "--knowledge-root", default="", help="defaults to KNOWLEDGE_HUB_ROOT or the config file"
    )


# ---------- Markdown tables ----------


def split_row(line: str) -> list:
    """Split a Markdown table row on unescaped pipes."""
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.rstrip("\n"))[1:-1]]


def is_separator(line: str) -> bool:
    """True for a Markdown table separator row."""
    return line.startswith("|") and set(line.replace("|", "").strip()) <= {"-", ":", " "}


def find_table(lines: list, heading: str = "") -> tuple[int, int] | None:
    """Return (header_idx, end_idx) of the first table, optionally under '## heading'."""
    start = 0
    if heading:
        want = heading.strip().lower()
        matches = [
            i
            for i, line in enumerate(lines)
            if line.startswith("#") and line.lstrip("#").strip().lower() == want
        ]
        if not matches:
            return None
        start = matches[0] + 1
    for i in range(start, len(lines)):
        if heading and lines[i].startswith("#") and i > start:
            return None
        if lines[i].startswith("|") and i + 1 < len(lines) and is_separator(lines[i + 1]):
            end = i + 2
            while end < len(lines) and lines[end].startswith("|"):
                end += 1
            return i, end
    return None


def read_table(text: str, heading: str = "") -> list:
    """Return the rows (as dicts) of the first table, optionally under '## heading'."""
    lines = text.splitlines()
    span = find_table(lines, heading)
    if not span:
        return []
    header = split_row(lines[span[0]])
    return [dict(zip(header, split_row(line))) for line in lines[span[0] + 2 : span[1]]]


def cell(value: object) -> str:
    """Escape a value for use in a single Markdown table cell."""
    return str(value if value is not None else "").replace("\n", " ").replace("|", "\\|").strip()


def render_row(header: list, row: dict) -> str:
    """Render a dict as a Markdown table row in header order."""
    return "| " + " | ".join(cell(row.get(h, "")) for h in header) + " |"


# ---------- hub registry ----------


def load_hubs(root: Path) -> list:
    """Return the hubs registered in the root's hubs.md."""
    hubs = []
    for row in read_table((root / "hubs.md").read_text()):
        link = re.search(r"\]\(([^)]+)\)", row.get("Relative index path", "") or "")
        if not link:
            continue
        index = (root / unquote(link.group(1))).resolve()
        aliases = [
            a.strip()
            for a in re.split(r"[,;]", row.get("Aliases", ""))
            if a.strip() and a.strip().lower() not in ("none", "none recorded")
        ]
        hubs.append(
            {
                "id": row.get("Hub ID", ""),
                "name": row.get("Name", ""),
                "aliases": aliases,
                "scope": row.get("Scope", ""),
                "index": str(index),
                "dir": str(index.parent),
            }
        )
    return hubs


def resolve_hub(root: Path, query: str) -> tuple[dict | None, list]:
    """Return (hub, suggestions). hub is None when there's no exact match."""
    hubs = load_hubs(root)
    q = query.strip().strip('"').lower()
    p = Path(query).expanduser()
    if p.is_dir():
        rp = p.resolve()
        for h in hubs:
            if Path(h["dir"]) == rp:
                return h, []
    exact = [
        h
        for h in hubs
        if q in [h["id"].lower(), h["name"].lower()] + [a.lower() for a in h["aliases"]]
    ]
    if len(exact) == 1:
        return exact[0], []
    if len(exact) > 1:
        return None, exact
    keys: dict[str, dict] = {}
    for h in hubs:
        for k in [h["id"], h["name"]] + h["aliases"]:
            keys[k.lower()] = h
    close = difflib.get_close_matches(q, list(keys), n=5, cutoff=0.5)
    close += [k for k in keys if q and (q in k or k in q) and k not in close]
    seen: set[str] = set()
    out: list[dict] = []
    for k in close:
        if keys[k]["id"] not in seen:
            seen.add(keys[k]["id"])
            out.append(keys[k])
    return None, out


def hub_from_arg(root: Path, query: str) -> dict:
    """Resolve a hub argument or exit with suggestions."""
    hub, suggestions = resolve_hub(root, query)
    if hub:
        if not contained(Path(hub["dir"]), root):
            die(f"hub {hub['id']} resolves outside the knowledge root")
        return hub
    if suggestions:
        die(
            f"hub {query!r} not found or ambiguous. Did you mean: "
            + ", ".join(f"{h['name']} ({h['id']})" for h in suggestions)
            + "?",
            3,
        )
    die(f"hub {query!r} not found in {root / 'hubs.md'}", 3)


# ---------- paths and writes ----------


def contained(path: Path, base: Path) -> bool:
    """True if path (or its nearest existing parent) resolves inside base."""
    probe = Path(path)
    tail = []
    while not probe.exists() and probe != probe.parent:
        tail.append(probe.name)
        probe = probe.parent
    real = probe.resolve().joinpath(*reversed(tail))
    if ".." in tail:
        return False
    base = base.resolve()
    return real == base or base in real.parents


def sha256(path: Path) -> str:
    """Return the SHA-256 of a file, or "" when it does not exist."""
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else ""


def atomic_write(path: Path, text: str) -> None:
    """Write a file via a temporary sibling and rename."""
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


def iter_files(hub_dir: Path, suffixes: tuple = (".md",)) -> Iterator[Path]:
    """Yield hub files with the given suffixes, skipping tool directories."""
    for dirpath, dirnames, filenames in os.walk(hub_dir):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for f in filenames:
            if f.endswith(suffixes):
                yield Path(dirpath) / f


# ---------- URLs ----------

_URL = re.compile(r"https?://[^\s<>\]\[\"'`|]+")
_TRAIL = ".,;:!?*_'\"`>"
GITHUB_NON_REPO = {
    "orgs",
    "settings",
    "apps",
    "users",
    "features",
    "marketplace",
    "topics",
    "enterprises",
    "login",
    "search",
    "sponsors",
    "pulls",
    "issues",
    "notifications",
    "about",
    "site",
    "security",
    "pricing",
    "collections",
    "organizations",
    "new",
    "codespaces",
    "explore",
    "readme",
    "copilot",
}


def clean_url(url: str) -> str:
    """Strip trailing punctuation and unbalanced closing parentheses from a URL."""
    url = url.rstrip(_TRAIL)
    while url.endswith(")") and url.count("(") < url.count(")"):
        url = url[:-1].rstrip(_TRAIL)
    return url


def extract_urls(text: str) -> list:
    """HTTP(S) URLs from Markdown links, angle brackets and bare text, cleaned."""
    out = []
    for m in re.finditer(r"\]\((https?://[^)\s]+(?:\([^)\s]*\)[^)\s]*)*)\)", text):
        out.append(clean_url(m.group(1)))
    for m in _URL.finditer(text):
        out.append(clean_url(m.group(0)))
    return [u for u in out if urlparse(u).netloc and "<" not in u]


def normalise_url(url: str) -> str:
    """Lower-case scheme and host, drop the fragment and trailing slash."""
    p = urlparse(url)
    return urlunparse(
        (p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/") or "/", p.params, p.query, "")
    )


def repo_url(url: str) -> str | None:
    """Canonical https://host/owner/repo for GitHub/GitLab repository URLs, else None."""
    p = urlparse(url)
    host = p.netloc.lower()
    parts = [x for x in p.path.split("/") if x]
    if len(parts) < 2:
        return None
    if host in ("github.com", "www.github.com"):
        if parts[0].lower() in GITHUB_NON_REPO:
            return None
        owner, repo = parts[0], parts[1]
        host = "github.com"
    elif "gitlab" in host:
        owner, repo = parts[0], parts[1]
    else:
        return None
    repo = re.sub(r"\.git$", "", repo)
    if not re.fullmatch(r"[A-Za-z0-9._-]+", owner) or not re.fullmatch(r"[A-Za-z0-9._-]+", repo):
        return None
    return f"https://{host}/{owner}/{repo}"
