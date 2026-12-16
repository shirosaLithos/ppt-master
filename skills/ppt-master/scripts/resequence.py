"""Reorder a flat Quick deck into a fresh sibling without touching the original."""
import argparse
import json
from pathlib import Path
import re
import shutil
import tempfile
from xml.etree import ElementTree as ET

from slide_roster import discover_slide_svgs
from total_md_split import parse_total_md


def rewrite(text, number, positions):
    def target(old):
        if int(old) not in positions:
            raise ValueError(f"Reference to omitted slide {old}")
        return positions[int(old)]

    def marker(match):
        tag, ref, digits = match.groups()
        value = target(ref) if ref else number
        if ref:
            tag = tag.replace(f"page-ref-{ref}", f"page-ref-{value}")
        return tag + str(value).zfill(len(digits) if digits.startswith("0") else 1)

    text = re.sub(r'''(<text\b[^>]*\sid=["']page-(?:number|ref-(\d+))["'][^>]*>\s*)(\d+)(?=\s*</text>)''',
                  marker, text)
    text = re.sub(r'''(\bhref\s*=\s*["']#slide-)(\d+)(?=["'])''',
                  lambda m: m[1] + str(target(m[2])), text)
    root = ET.fromstring(text)
    if any("data-pptx-layout" in k or "data-pptx-master" in k or "data-pptx-source-ref" in k
           for el in root.iter() for k in el.attrib):
        raise ValueError("Use the structured or native workflow")
    return text


def reorder(source, dest, order):
    source, dest = source.resolve(), dest.resolve()
    if dest.parent != source.parent or dest.exists():
        raise ValueError("Choose a new sibling directory")
    for name in ("spec_lock.md", "design_spec.md", "page_plan.json", "narration_timing.json",
                 "narration_animations.json", "narration", "audio", "svg_final"):
        path = source / name
        if path.is_file() or (path.is_dir() and any(path.iterdir())):
            raise ValueError(f"Requires manual revision: {name}")
    pages = discover_slide_svgs(source / "svg_output")
    if not order or len(set(order)) != len(order) or min(order) < 1 or max(order) > len(pages):
        raise ValueError("Use distinct 1-based positions")
    if any(not re.match(r"^\d+[_-]", p.stem) for p in pages):
        raise ValueError("Expected numbered stems like 01_intro")
    positions = {old: new for new, old in enumerate(order, 1)}
    stems = [p.stem for p in pages]
    names = {stems[i-1]: re.sub(r"^\d+", f"{j:02}", stems[i-1]) for i, j in positions.items()}
    notes_dir = source / "notes"
    total = notes_dir / "total.md"
    notes = parse_total_md(total, stems, False) if total.exists() else {}
    if total.exists() and set(notes) != set(stems):
        raise ValueError("Resolve incomplete notes first")
    for p in notes_dir.glob("*.md"):
        if p == total:
            continue
        body = p.read_text(encoding="utf-8-sig").strip()
        if p.stem not in stems or (total.exists() and body != notes[p.stem].strip()):
            raise ValueError(f"Check note {p.name}")
        notes[p.stem] = body
    if notes and set(notes) != set(stems):
        raise ValueError("Missing slide notes")
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        out = Path(temp) / "project"
        shutil.copytree(source, out, ignore=lambda d, files: (
            {"svg_output", "notes", "exports", "validation", "backup", "backups"}
            if Path(d) == source else set()))
        (out / "svg_output").mkdir()
        (out / "notes").mkdir()
        blocks = []
        for old, new in names.items():
            svg = (source / "svg_output" / (old + ".svg")).read_text(encoding="utf-8")
            (out / "svg_output" / (new + ".svg")).write_text(
                rewrite(svg, int(re.match(r"\d+", new)[0]), positions), encoding="utf-8")
            if notes:
                (out / "notes" / (new + ".md")).write_text(notes[old], encoding="utf-8")
                blocks.append(f"# {new}\n\n{notes[old].strip()}\n")
        if blocks:
            (out / "notes/total.md").write_text("\n".join(blocks), encoding="utf-8")
        motion = out / "animations.json"
        if motion.exists():
            data = json.loads(motion.read_text(encoding="utf-8-sig"))
            slides = data["slides"]
            if set(slides) - set(stems):
                raise ValueError("Unknown animation slide")
            data["slides"] = {}
            previous = None
            for old, new in names.items():
                if old in slides:
                    item = slides[old]
                    if "morph" in item:
                        if not previous or item["morph"]["from"] != previous:
                            raise ValueError("Rebuild Morph pairs for new adjacency")
                        item["morph"]["from"] = names[previous]
                    data["slides"][new] = item
                previous = old
            motion.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        out.rename(dest)
    return names


if __name__ == "__main__":
    from console_encoding import configure_utf8_stdio
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("dest", type=Path)
    parser.add_argument("order", type=int, nargs="+")
    args = parser.parse_args()
    print(reorder(args.source, args.dest, args.order))
