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
EXIT_Y_BOTTOM_RE = re.compile(r"(?:^|;)exitY=1(?:\.0+)?(?:;|$)")
TEMPLATE_PLACEHOLDERS = (
    "YOUR-NAMESPACE",
    "YOUR APPLICATION NAME",
    "Your APP",
    "Use Below Images",
    "Example ECS Service",
    "EXample ECS Service",
    "Author · Date",
    "Author &middot; Date",
    "your queue name",
    "Your Service",
    "Extra Service",
    "OTHER SERVICE REACHABLE VIA INTERNET",
)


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


def redact_style(style: str) -> str:
    return DATA_URI_RE.sub("image=<base64>", style)


def compact_style(style: str) -> str:
    cleaned = redact_style(style)
    return cleaned[:100] + ("..." if len(cleaned) > 100 else "")


def _iter_cells(root_el: ET.Element) -> list[tuple[str, ET.Element, str]]:
    """Yield (id, mxCell, label) for mxCell and object/UserObject wrappers."""
    out: list[tuple[str, ET.Element, str]] = []
    for child in root_el:
        if child.tag in ("object", "UserObject"):
            cell = child.find("mxCell")
            if cell is not None:
                out.append((child.attrib.get("id", ""), cell, child.attrib.get("label", "")))
        elif child.tag == "mxCell":
            out.append((child.attrib.get("id", ""), child, child.attrib.get("value", "")))
    return out


def _abs_origin(cid: str, cell_map: dict[str, ET.Element]) -> tuple[float, float] | None:
    """Compute absolute (x, y) on the canvas by summing parent container offsets."""
    cell = cell_map.get(cid)
    if cell is None:
        return None
    geom = cell.find("mxGeometry")
    if geom is None or geom.attrib.get("relative") == "1":
        return None
    x = float(geom.attrib.get("x", "0"))
    y = float(geom.attrib.get("y", "0"))
    seen = {cid}
    parent = cell.attrib.get("parent", "")
    while parent and parent not in ("0", "1") and parent not in seen:
        seen.add(parent)
        pcell = cell_map.get(parent)
        if pcell is None:
            break
        if pcell.attrib.get("parent") == "0":
            break
        pgeom = pcell.find("mxGeometry")
        if pgeom is not None and pgeom.attrib.get("relative") != "1":
            x += float(pgeom.attrib.get("x", "0"))
            y += float(pgeom.attrib.get("y", "0"))
        parent = pcell.attrib.get("parent", "")
    return (x, y)


def cmd_inspect(args: argparse.Namespace) -> int:
    pages = iter_pages(Path(args.file))
    want_cells = set(args.cell or [])
    if not want_cells:
        print(f"File: {args.file} ({len(pages)} page(s))")
    found_cells: set[str] = set()

    for idx, pid, name, model in pages:
        if args.page is not None and idx != args.page and name != str(args.page):
            continue
        root_el = model.find("root")
        if root_el is None:
            continue

        entries = _iter_cells(root_el)
        cell_map = {cid: cell for cid, cell, _ in entries if cid}

        if want_cells:
            for cid, cell, label in entries:
                if cid not in want_cells:
                    continue
                found_cells.add(cid)
                kind = "edge" if cell.attrib.get("edge") == "1" else ("vertex" if cell.attrib.get("vertex") == "1" else "layer/cell")
                print(f"=== Cell {cid} ({kind}, page {idx}: {name}) ===")
                print(f"  parent: {cell.attrib.get('parent', '')}")
                if kind == "edge":
                    print(f"  source: {cell.attrib.get('source', '')}")
                    print(f"  target: {cell.attrib.get('target', '')}")
                geom = cell.find("mxGeometry")
                print(f"  geom:   {_fmt_geom(geom)}")
                abs_xy = _abs_origin(cid, cell_map)
                if abs_xy is not None:
                    print(f"  abs_xy: ({abs_xy[0]:g}, {abs_xy[1]:g})")
                print(f"  value:  {label!r}")
                print(f"  style:  {redact_style(cell.attrib.get('style', ''))}")
            continue

        w = model.attrib.get("pageWidth", "?")
        h = model.attrib.get("pageHeight", "?")
        print(f"\n=== Page {idx}: {name} (id={pid}, {w}x{h}) ===")

        layers = []
        vertices = []
        edges = []

        for cid, cell, val in entries:
            parent = cell.attrib.get("parent", "")
            style = cell.attrib.get("style", "")
            if parent == "0":
                layers.append((cid, val or "(default layer)"))
            elif cell.attrib.get("vertex") == "1":
                geom = cell.find("mxGeometry")
                vertices.append((cid, parent, _fmt_geom(geom), val, compact_style(style)))
            elif cell.attrib.get("edge") == "1":
                edges.append((cid, cell.attrib.get("source", ""), cell.attrib.get("target", ""), val))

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

    if want_cells:
        missing = sorted(want_cells - found_cells)
        if missing:
            print(f"Cell ID(s) not found: {', '.join(missing)}", file=sys.stderr)
            return 1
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
    path = Path(args.file)
    pages = iter_pages(path)
    errors: list[str] = []
    warnings: list[str] = []
    check_placeholders = not args.allow_placeholders and path.name != "Template_NetworkDiagram.drawio"

    for idx, _, name, model in pages:
        prefix = f"[page {idx} '{name}']"
        ids: set[str] = set()
        vertex_styles: dict[str, str] = {}

        for el in model.iter():
            if el.tag in ("mxCell", "object", "UserObject"):
                cid = el.attrib.get("id")
                if cid:
                    if cid in ids:
                        errors.append(f"{prefix} duplicate id: {cid}")
                    ids.add(cid)

        for cell in model.iter("mxCell"):
            cid = cell.attrib.get("id", "<no-id>")
            if cell.attrib.get("vertex") == "1" and cid != "<no-id>":
                vertex_styles[cid] = cell.attrib.get("style", "")

        for cell in model.iter("mxCell"):
            cid = cell.attrib.get("id", "<no-id>")
            val = cell.attrib.get("value", "")
            style = cell.attrib.get("style", "")
            parent = cell.attrib.get("parent")

            if parent and parent not in ids:
                errors.append(f"{prefix} cell {cid} has orphan parent '{parent}'")

            if HTML_TAG_RE.search(val) and "html=1" not in style:
                errors.append(
                    f"{prefix} cell {cid} has HTML markup in value but lacks 'html=1' in style: {val[:60]!r}"
                )

            if check_placeholders and val:
                for token in TEMPLATE_PLACEHOLDERS:
                    if token in val:
                        warnings.append(
                            f"{prefix} cell {cid} still contains template placeholder {token!r}"
                        )
                        break

            if cell.attrib.get("edge") == "1":
                geom = cell.find("mxGeometry")
                if geom is None:
                    errors.append(f"{prefix} edge {cid} is missing <mxGeometry> child")
                src = cell.attrib.get("source")
                tgt = cell.attrib.get("target")
                if src and src not in ids:
                    errors.append(f"{prefix} edge {cid} references unknown source '{src}'")
                if tgt and tgt not in ids:
                    errors.append(f"{prefix} edge {cid} references unknown target '{tgt}'")
                if src and tgt and src == tgt:
                    errors.append(f"{prefix} edge {cid} is a self-loop on '{src}'")
                if not src or not tgt:
                    warnings.append(
                        f"{prefix} edge {cid} is unattached (source={src!r}, target={tgt!r})"
                    )
                if src and EXIT_Y_BOTTOM_RE.search(style):
                    src_style = vertex_styles.get(src, "")
                    if "verticalLabelPosition=bottom" in src_style:
                        warnings.append(
                            f"{prefix} edge {cid} exits bottom (exitY=1) of bottom-labelled vertex '{src}' (may slice through label)"
                        )

    if warnings:
        print(f"LINT WARNINGS ({len(warnings)}):", file=sys.stderr)
        for warn in warnings:
            print(f"  - {warn}", file=sys.stderr)

    if errors or (args.strict and warnings):
        total = len(errors) + (len(warnings) if args.strict else 0)
        print(f"LINT FAILED ({total} issue(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    warn_note = f", {len(warnings)} warning(s)" if warnings else ""
    print(f"LINT OK: {args.file} ({len(pages)} page(s), 0 errors{warn_note})")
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
    p_inspect.add_argument(
        "--cell",
        action="append",
        default=None,
        help="Inspect specific cell ID(s) with full value, redacted style, and absolute coordinates",
    )
    p_inspect.set_defaults(func=cmd_inspect)

    p_lint = sub.add_parser(
        "lint",
        help="Check XML hygiene (html=1, ids, orphan parents, edges, bottom-label exits, placeholders)",
    )
    p_lint.add_argument("file")
    p_lint.add_argument(
        "--strict",
        action="store_true",
        help="Exit non-zero if any warnings are reported",
    )
    p_lint.add_argument(
        "--allow-placeholders",
        action="store_true",
        help="Suppress warnings about leftover template placeholder strings",
    )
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
