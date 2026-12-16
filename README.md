# PPT Master 7.0

**English** | [简体中文](./README_CN.md)

**Author** · [azusa_Lithos (@shirosaLithos)](https://github.com/shirosaLithos)

## Purpose

PPT Master turns PDFs, Word documents, and Markdown files into editable PowerPoint presentations (`.pptx`). It can also update an existing deck while keeping its layout, or add transitions, animations, and narration.

## What’s new in 7.0

- **Automatic creation** — The AI creates new decks without pausing for approval by default. Ask to review the outline or layout first for a guided workflow.
- **Slide review and repair** — On Windows, PowerPoint renders each slide and flags possible text overlaps, overflow, and awkward Chinese line breaks. The AI reviews the images and can correct and re-export the deck up to twice.
- **Chinese and academic content** — Improved GB18030 text import and a new [checklist](skills/ppt-master/references/quality7.md#authoring) for mixed Chinese and English text, equations, units, chart sources, and citations.
- **Slide reordering** — The [reordering tool](skills/ppt-master/scripts/resequence.py) creates a copy of a flat Quick project and updates marked page numbers, internal slide links, notes, and animation settings. It flags broken links and Morph transitions that lose their adjacent slide.
- **Personal defaults** — Set the language, aspect ratio, animation, speaker notes, and review options in [preferences.yaml](skills/ppt-master/preferences.yaml).
- **WAV narration** — Read PCM WAV durations without installing `ffprobe`.

## License

PPT Master uses the [MIT License](LICENSE). The optional PDF converter uses PyMuPDF (AGPL-3.0). [Third-party icons](skills/ppt-master/templates/icons/THIRD_PARTY_NOTICES.md) have their own licenses.

## Tools

- **Codex CLI, Claude Code, or Gemini CLI** — Run the workflow from a chat prompt.
- **Python 3.10+** — Run the [built-in scripts](skills/ppt-master/scripts/README.md) to convert source files, process SVG graphics, and export slides.
- **PowerPoint** — Review and edit text, shapes, and charts in the exported deck.
