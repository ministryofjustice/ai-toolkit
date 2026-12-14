# Visual Layout and Review Checklist

Complete both passes before handing off a network diagram.

## Mandatory visual layout pass

Run `python3 scripts/drawio_helper.py lint <file.drawio>` first so mechanical
XML defects (`html=1;` missing on `<br>`/`<b>` labels, duplicate IDs, orphan
parents, unattached or self-loop edges, `exitY=1` on bottom-labelled icons, and
leftover template placeholders) fail fast before rendering.

Render every changed page with
`python3 scripts/drawio_helper.py export <file.drawio> <out.png> --page <idx>`
(uses `--scale 1 --border 20` by default; avoid `--scale 2` on large ~3500×2700
LAA canvases because Chromium's tile memory limit silently clips the bottom of
the image). Save the final rendered PNG alongside the `.drawio` output (e.g.
`<output>.png`, or `<output>-page-<idx>.png` for multi-page diagrams) unless the
user asks for `.drawio` only. Inspect the rendered output at normal reading
zoom, repeating edit, lint, render, and inspection until every page passes.
Re-render after the final save because routing and text wrapping can shift on
save.

1. **Label padding:** Every label fits inside its owning shape with visible
   padding on all sides. Resize the shape or shorten the label rather than
   allowing overflow.
2. **Clear bounding boxes:** Titles, subtitles, legends, notes, images, and
   containers occupy separate bounding boxes with visible gaps. Keep text clear
   of icons, images, boundary headings, and other text.
3. **Connector lanes:** Reserve clear lanes between shapes. Keep edge labels
   short and positioned on unobstructed segments; reroute any connector or label
   crossing a shape or another label.
4. **Container containment:** Child shapes sit wholly inside their parent
   container and below its title band. Enlarge containers instead of compressing
   contents.
5. **Readable typography:** Use at least 12 pt for ordinary labels and 14 pt for
   important system names unless the reference baseline uses a larger size. Add
   a page or expand the canvas rather than shrinking fonts.
6. **Edge and density check:** Zoom into dense regions and canvas edges to
   confirm there is no clipping, overlap, or cramped spacing.

## Final review checklist

Confirm every item before handoff:

- [ ] Output began as a byte-for-byte copy of `resources/Template_NetworkDiagram.drawio`.
- [ ] Reusable template cells and exact style strings were retained or
      duplicated wherever applicable; removed template cells were unsupported by
      repository evidence.
- [ ] Every evidenced deployable unit, persistent store, external dependency,
      and trust boundary is represented and matches infrastructure/deployment
      definitions.
- [ ] Inbound, outbound, and asynchronous flows show direction and protocol or
      relationship where known.
- [ ] Proposed, optional, or inferred elements are visually distinct (dashed
      lines and legend).
- [ ] No secrets, credentials, tokens, personal data, private/internal IP
      addresses, unapproved hostnames, or unsupported operational claims appear
      (documented public or service domains are fine).
- [ ] Every changed page has been visually rendered or opened and passes all six
      layout checks above.
- [ ] The saved `.drawio` file is valid and visually consistent with the closest
      bundled LAA network example while remaining accurate for the target
      repository.
