"""Resolve personal defaults or render and audit a final PPTX without editing it."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile
import re

ROOT = Path(__file__).resolve().parents[1]
OPTIONS = {
    "mode": ("auto", "quick", "guided"),
    "animation": ("subtle", "none", "auto"),
    "speaker_notes": ("auto", "on", "off"),
    "aspect_ratio": ("16:9", "4:3"),
}


def preferences(path=None):
    """Flat YAML scalars only, so portable installs need no YAML package."""
    data = {}
    for line in (path or ROOT / "preferences.yaml").read_text(encoding="utf-8-sig").splitlines():
        line = line.partition("#")[0].strip()
        if not line:
            continue
        key, sep, value = line.partition(":")
        key, value = key.strip(), value.strip().strip('"\'')
        if not sep or key in data or not value:
            raise ValueError(line)
        if key in OPTIONS:
            if value not in OPTIONS[key]:
                raise ValueError(line)
        elif key == "max_repair_rounds":
            value = int(value)
            if not 0 <= value <= 2:
                raise ValueError(line)
        elif key in ("editable", "visual_review", "auto_repair", "verbose"):
            value = {"true": True, "false": False}[value.lower()]
        elif key != "language" or not re.fullmatch(r"[a-zA-Z-]+", value):
            raise ValueError(line)
        data[key] = value
    if set(data) != set(OPTIONS) | {"language", "editable", "visual_review", "auto_repair",
                                    "max_repair_rounds", "verbose"}:
        raise ValueError("Incomplete preferences.yaml")
    return data


def review(deck, render=True):
    from pptx_delivery_check import audit_pptx_delivery
    deck = deck.resolve(strict=True)
    if deck.suffix.lower() != ".pptx":
        raise ValueError("Expected .pptx")
    with zipfile.ZipFile(deck) as package:
        count = sum(bool(re.fullmatch(r"ppt/slides/slide\d+\.xml", p)) for p in package.namelist())
    dest = Path(tempfile.mkdtemp(prefix="review-", dir=deck.parent))
    report = {"file": deck.name, "sha256": hashlib.sha256(deck.read_bytes()).hexdigest(),
              "slides": count, "rendered": False, "layout": [],
              "delivery": audit_pptx_delivery(str(deck))}
    if render:
        try:
            if os.name == "nt" and shutil.which("powershell.exe"):
                subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-File",
                                str(ROOT / "scripts/render_review.ps1"), str(deck), str(dest)],
                               check=True, timeout=240)
                report["layout"] = json.loads((dest / "layout.json").read_text(encoding="utf-8-sig"))
                report["engine"] = "PowerPoint"
            elif shutil.which("soffice"):
                import pymupdf as fitz
                with tempfile.TemporaryDirectory() as tmp:
                    subprocess.run(["soffice", "-env:UserInstallation=" + Path(tmp).as_uri(),
                                    "--headless", "--convert-to", "pdf", "--outdir",
                                    str(dest), str(deck)], check=True, timeout=240)
                with fitz.open(dest / (deck.stem + ".pdf")) as pdf:
                    for i, page in enumerate(pdf, 1):
                        page.get_pixmap(dpi=120).save(dest / f"slide-{i:03}.png")
                report["engine"] = "LibreOffice (image review only)"
            else:
                raise RuntimeError("No supported renderer")
            images = list(dest.glob("slide-*.png"))
            if not count or len(images) != count or any(not p.stat().st_size for p in images):
                raise ValueError("Incomplete render")
            report["rendered"] = True
        except (ImportError, OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            report["render_error"] = str(exc)
    result = dest / "review.json"
    result.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Review: {result} | rendered={report['rendered']} | layout={len(report['layout'])}"
          f" | delivery={report['delivery']['status']}")
    if report["delivery"]["status"] == "failed":
        return 1
    if render and not report["rendered"]:
        print(report["render_error"])
        return 2
    return 3 if report["layout"] else 0


if __name__ == "__main__":
    from console_encoding import configure_utf8_stdio
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path, nargs="?")
    parser.add_argument("--render", action=argparse.BooleanOptionalAction, default=None)
    args = parser.parse_args()
    settings = preferences()
    if args.deck:
        raise SystemExit(review(args.deck, settings["visual_review"] if args.render is None else args.render))
    print(json.dumps(settings, ensure_ascii=False))
