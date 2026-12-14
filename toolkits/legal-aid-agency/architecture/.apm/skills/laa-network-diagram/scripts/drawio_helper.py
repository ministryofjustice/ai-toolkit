#!/usr/bin/env python3
"""Lightweight helper for inspecting, linting, and exporting LAA .drawio files.

Avoids dumping 100 KB+ base64-embedded XML into agent context when working with
Template_NetworkDiagram.drawio and bundled LAA examples.
"""

from __future__ import annotations

import argparse
import base64
import re
import shutil
import subprocess
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

HTML_TAG_RE = re.compile(r"<(?:br|b|i|u|div|span|font|p|ul|ol|li)\b", re.IGNORECASE)
DATA_URI_RE = re.compile(r"image=data:image/[^;]+;[^;]*")


def load_diagram_model(diagram: ET.Element) -> ET.Element:
    model = diagram.find("mxGraphModel")
    if model is not None:
        return model
    text = (diagram.text or "").strip()
    if not text:
        raise ValueError(f"Diagram '{diagram.attrib.get('name', '')}' has no mxGraphModel")
    raw = base64.b64decode(text)
    xml_bytes = zlib.decompress(raw, -15)
    xml_str = urllib.parse.unquote(xml_bytes.decode("utf-8"))
    return ET.fromstring(xml_str)


def iter_pages(path: Path) -> list[tuple[int, str, str, ET.Element]]:
    root = ET.parse(path).getroot()
    if root.tag == "mxGraphModel":
        return [(0, "0", "Page-1", root)]
    pages = []
    for idx, diagram in enumerate(root.findall("diagram")):
        pages.append(
            (
                idx,
                diagram.attrib.get("id", str(idx)),
                diagram.attrib.get("name", f"Page-{idx + 1}"),
                load_diagram_model(diagram),
            )
        )
    return pages


def compact_style(style: str) -> str:
    cleaned = DATA_URI_RE.sub("image=<base64>", style)
    return cleaned[:100] + ("..." if len(cleaned) > 100 else "")


def cmd_inspect(args: argparse.Namespace) -> int:
    pages = iter_pages(Path(args.file))
    print(f"File: {args.file} ({len(pages)} page(s))")
    for idx, pid, name, model in pages:
        if args.page is not None and idx != args.page and name != str(args.page):
            continue
        w = model.attrib.get("pageWidth", "?")
        h = model.attrib.get("pageHeight", "?")
        print(f"\n=== Page {idx}: {name} (id={pid}, {w}x{h}) ===")
        root_el = model.find("root")
        if root_el is None:
            continue

        layers = []
        vertices = []
        edges = []

        for child in root_el:
            if child.tag in ("object", "UserObject"):
                cell = child.find("mxCell")
                cid = child.attrib.get("id", "")
                label = child.attrib.get("label", "")
                parent = cell.attrib.get("parent", "") if cell is not None else ""
                if parent == "0":
                    layers.append((cid, label))
                elif cell is not None and cell.attrib.get("vertex") == "1":
                    geom = cell.find("mxGeometry")
                    coords = _fmt_geom(geom)
                    vertices.append((cid, parent, coords, label, compact_style(cell.attrib.get("style", ""))))
                continue

            if child.tag != "mxCell":
                continue

            cid = child.attrib.get("id", "")
            parent = child.attrib.get("parent", "")
            val = child.attrib.get("value", "")
            style = child.attrib.get("style", "")

            if parent == "0":
                layers.append((cid, val or "(default layer)"))
            elif child.attrib.get("vertex") == "1":
                geom = child.find("mxGeometry")
                vertices.append((cid, parent, _fmt_geom(geom), val, compact_style(style)))
            elif child.attrib.get("edge") == "1":
                edges.append((cid, child.attrib.get("source", ""), child.attrib.get("target", ""), val))

        print(f"\nLayers ({len(layers)}):")
        for lid, lname in layers:
            print(f"  {lid}: {lname!r}")

        print(f"\nVertices ({len(vertices)}):")
        for cid, parent, coords, val, style in vertices:
            short_val = " ".join(val.split())[:80]
            print(f"  {cid} [parent={parent}] {coords} label={short_val!r} style={style}")

        print(f"\nEdges ({len(edges)}):")
        for cid, src, tgt, val in edges:
            short_val = " ".join(val.split())[:60]
            print(f"  {cid}: {src} -> {tgt} label={short_val!r}")
    return 0


def _fmt_geom(geom: ET.Element | None) -> str:
    if geom is None:
        return "(no-geom)"
    x = geom.attrib.get("x", "0")
    y = geom.attrib.get("y", "0")
    w = geom.attrib.get("width", "?")
    h = geom.attrib.get("height", "?")
    return f"({x},{y} {w}x{h})"


def cmd_lint(args: argparse.Namespace) -> int:
    pages = iter_pages(Path(args.file))
    errors: list[str] = []

    for idx, _, name, model in pages:
        prefix = f"[page {idx} '{name}']"
        ids: set[str] = set()
        for el in model.iter():
            if el.tag in ("mxCell", "object", "UserObject"):
                cid = el.attrib.get("id")
                if cid:
                    if cid in ids:
                        errors.append(f"{prefix} duplicate id: {cid}")
                    ids.add(cid)

        for cell in model.iter("mxCell"):
            cid = cell.attrib.get("id", "<no-id>")
            val = cell.attrib.get("value", "")
            style = cell.attrib.get("style", "")

            if HTML_TAG_RE.search(val) and "html=1" not in style:
                errors.append(
                    f"{prefix} cell {cid} has HTML markup in value but lacks 'html=1' in style: {val[:60]!r}"
                )

            if cell.attrib.get("edge") == "1":
                if cell.find("mxGeometry") is None:
                    errors.append(f"{prefix} edge {cid} is missing <mxGeometry> child")
                src = cell.attrib.get("source")
                tgt = cell.attrib.get("target")
                if src and src not in ids:
                    errors.append(f"{prefix} edge {cid} references unknown source '{src}'")
                if tgt and tgt not in ids:
                    errors.append(f"{prefix} edge {cid} references unknown target '{tgt}'")
                if src and tgt and src == tgt:
                    errors.append(f"{prefix} edge {cid} is a self-loop on '{src}'")

    if errors:
        print(f"LINT FAILED ({len(errors)} issue(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"LINT OK: {args.file} ({len(pages)} page(s), 0 issues)")
    return 0


def find_drawio_cli() -> str | None:
    mac_app = Path("/Applications/draw.io.app/Contents/MacOS/draw.io")
    if mac_app.is_file():
        return str(mac_app)
    for name in ("drawio", "draw.io"):
        found = shutil.which(name)
        if found:
            return found
    return None


def cmd_export(args: argparse.Namespace) -> int:
    cli = find_drawio_cli()
    if not cli:
        print(
            "draw.io Desktop CLI not found (checked /Applications/draw.io.app and PATH).",
            file=sys.stderr,
        )
        return 2

    def _run(page_index: int) -> subprocess.CompletedProcess[str]:
        cmd = [
            cli,
            "--export",
            "--format",
            "png",
            "--scale",
            str(args.scale),
            "--border",
            str(args.border),
            "--page-index",
            str(page_index),
            "--output",
            args.output,
            args.file,
        ]
        return subprocess.run(cmd, capture_output=True, text=True)

    # draw.io Desktop >= 27.0.2 uses 1-based --page-index; older builds use 0-based.
    result = _run(args.page + 1)
    combined = (result.stdout or "") + "\n" + (result.stderr or "")
    if result.returncode != 0 and "page" in combined.lower():
        result = _run(args.page)
        combined = (result.stdout or "") + "\n" + (result.stderr or "")

    if "tile memory limits exceeded" in combined.lower():
        print(
            "WARNING: Chromium tile memory limit exceeded during export; retry with --scale 1.",
            file=sys.stderr,
        )
    if result.returncode != 0:
        print(combined.strip(), file=sys.stderr)
        return result.returncode
    print(f"Exported {args.output} (page {args.page}, scale {args.scale})")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect, lint, and export LAA .drawio files.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_inspect = sub.add_parser("inspect", help="Print compact structure without base64 bloat")
    p_inspect.add_argument("file")
    p_inspect.add_argument("--page", type=int, default=None, help="Zero-based page index")
    p_inspect.set_defaults(func=cmd_inspect)

    p_lint = sub.add_parser("lint", help="Check XML hygiene (html=1, ids, edges)")
    p_lint.add_argument("file")
    p_lint.set_defaults(func=cmd_lint)

    p_export = sub.add_parser("export", help="Render a page to PNG via draw.io Desktop CLI")
    p_export.add_argument("file")
    p_export.add_argument("output")
    p_export.add_argument("--page", type=int, default=0, help="Zero-based page index (default: 0)")
    p_export.add_argument("--scale", type=float, default=1, help="Export scale (default: 1)")
    p_export.add_argument("--border", type=int, default=20, help="Border pixels (default: 20)")
    p_export.set_defaults(func=cmd_export)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
