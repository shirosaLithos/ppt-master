# PPT Master 7.0 · Quality checks

## Authoring

- Match the supplied language and template. On Windows check installed faces with
  `(New-Object System.Drawing.Text.InstalledFontCollection).Families.Name` after loading System.Drawing.
  For Simplified Chinese prefer Microsoft YaHei, then Noto Sans CJK SC or Source Han Sans SC
  if installed. Check punctuation, digits, Latin labels, symbols and Chinese in the same line.
  Set the correct SVG lang. Measure the chosen font, leave line-height headroom, keep values
  with units, and reflow whole phrases to avoid a stranded final character or leading punctuation.
- For academic slides connect the question, method, evidence and limitations. Preserve original
  units, uncertainty, significant figures, superscripts and subscripts. Use native equations
  and editable charts where supported. Label axes, state data sources next to figures and
  match citations to actual sources. Flag missing evidence instead of fabricating references.
- For a focused edit preserve unaffected pages, speaker notes and object identity. Keep the
  source and editable outputs separate. Do not rasterize text to hide an export defect.

## Delivery

1. After the existing checker and postflight pass, run
   `python3 "${SKILL_DIR}/scripts/master7.py" "<final.pptx>"`. Override with
   `--render` or `--no-render` only when requested. Each run creates a fresh review directory
   beside the deck. Match the SHA-256 and page count in review.json to this export.
2. Read delivery errors and advisories. Inspect **every** slide PNG when rendering is enabled.
   PowerPoint flags possible text collisions, overflow, out-of-slide text, replacement
   characters and awkward Chinese line breaks. These are candidates. Confirm against the
   image, especially for groups, overlays and shadows. Inspect images, tables, equations,
   footnotes, contrast and font substitutions visually. LibreOffice with PyMuPDF supplies
   images only. Never equate a clean XML report with verified layout.
3. Exit 1 means delivery failed. Exit 2 means rendering unavailable or incomplete. Try a
   working local renderer if available, otherwise disclose missing visual coverage.
   Exit 3 means review flagged candidates. Exit 0 still requires inspection if enabled.
4. When auto_repair is enabled, automatically fix confirmed defects at their source.
   Widen a label, reflow at phrase boundaries, move colliding objects or select an installed
   font. Preserve content, numerical precision and template constraints. Rerun the owning
   checks, export and review the new deck. Stop early if clean or unchanged. Limit the
   entire delivery to max_repair_rounds corrective exports (0–2). Never silently approve a
   failed file. Report unresolved page numbers and limitations, including skipped checks.
   Static PNGs cannot verify playback. Keep existing motion and audio checks.

## Revision

Use resequence.py on numbered flat Quick SVGs. It writes a new sibling project, preserving
the original. Notes use exact slide stems and animations use the standard slides mapping.
Use `id="page-number"` on a standalone SVG text element for the current number and
`id="page-ref-3"` for a numeric reference to slide 3. Use standard href="#slide-3" links.
Check free-form contents labels and any unmarked page numbers manually. Rebuild narration
from the new order. If a target was deleted, Morph adjacency changed, a custom format was
used or a template owns structure, resolve at source before export. Always rerun the final
Quick checker, notes validation, native export and delivery review on the revised project.
