"""Resolve personal defaults or render and audit a final PPTX without editing it."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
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


# Stable baseline distinguishes an explicitly customized installation from defaults.
BASELINE = {
    "language": "zh-CN", "aspect_ratio": "16:9", "mode": "auto", "editable": True,
    "visual_review": True, "auto_repair": True, "max_repair_rounds": 2,
    "animation": "subtle", "speaker_notes": "auto", "verbose": False,
}
DESIGN = {
    "style": ("auto", "academic", "minimal", "business", "editorial"),
    "density": ("auto", "light", "balanced", "dense"),
    "theme": ("auto", "light", "dark"),
    "filename_language": ("auto", "en", "zh"),
}
# Agent context can describe a presentation, never change execution controls.
MEMORY_KEYS = set(DESIGN) | {"language", "aspect_ratio", "editable", "animation",
                             "speaker_notes", "accent_color"}
LIMIT = 8192


def unique_pairs(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate preference")
    return obj


def parse_profile(raw, *, memory=False):
    """Accept a small, flat JSON object. Never echo private input in diagnostics."""
    if len(raw) > LIMIT:
        raise ValueError("Preference input exceeds 8 KiB")
    try:
        values = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_pairs)
    except (ValueError, RecursionError):
        raise ValueError("Expected a UTF-8 JSON object with unique keys") from None
    allowed = MEMORY_KEYS if memory else MEMORY_KEYS | set(BASELINE) | {"agent_memory", "ask_taste"}
    if type(values) is not dict or not set(values) <= allowed:
        raise ValueError("Unsupported preference field")
    for key, value in values.items():
        if key in DESIGN or key in OPTIONS:
            valid = value in (DESIGN.get(key) or OPTIONS[key])
        elif key == "language":
            valid = isinstance(value, str) and re.fullmatch(
                r"[a-zA-Z]{2,3}(?:-[a-zA-Z]{2,8}){0,2}", value)
        elif key == "accent_color":
            valid = isinstance(value, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", value)
        elif key == "max_repair_rounds":
            valid = type(value) is int and 0 <= value <= 2
        else:
            valid = type(value) is bool
        if not valid:
            raise ValueError(f"Invalid preference: {key}")
    return values


TASTE_KEYS = {"style", "density", "theme", "accent_color", "animation"}


def personal_path():
    return Path.home() / ".ppt-master" / "preferences.json"


def load_personal(path):
    try:
        with path.open("rb") as handle:
            return parse_profile(handle.read(LIMIT + 1))
    except FileNotFoundError:
        return {}


def taste_status(local):
    if local.get("ask_taste") is False:
        return "dismissed"
    if any(key in local for key in TASTE_KEYS - {"animation"}):
        return "configured"
    return "first_use"


def save_taste(raw, *, path=None, dismiss=False):
    """Save confirmed visual fields only. Unrelated preferences survive a revision."""
    path = path or personal_path()
    if path.is_symlink():
        raise ValueError("Edit the linked profile directly")
    if dismiss:
        changes = {"ask_taste": False}
    else:
        changes = parse_profile(raw, memory=True)
        if not changes or not set(changes) <= TASTE_KEYS or set(changes) == {"animation"}:
            raise ValueError("Expected a visual preference, optionally with motion")
    before = load_personal(path)
    after = {**before, **changes}
    if not dismiss:
        after.pop("ask_taste", None)
    payload = json.dumps(after, indent=2, sort_keys=True) + "\n"
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".taste-")
    pending = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as tmp:
            tmp.write(payload)
            tmp.flush()
            os.fsync(tmp.fileno())
        if path.is_symlink() or load_personal(path) != before:
            raise ValueError("Profile changed; review current settings before saving")
        os.replace(pending, path)
    finally:
        pending.unlink(missing_ok=True)
    return taste_status(after)


def resolve_settings(base, *, profile_path=None, memory_stream=None,
                     no_memory=False, defaults_only=False):
    """Local pins > customized YAML > agent hints > factory settings."""
    local = {} if defaults_only else load_personal(profile_path or personal_path())
    onboarding = "disabled" if defaults_only else taste_status(local)
    local.pop("ask_taste", None)
    enabled = not (defaults_only or no_memory) and local.pop("agent_memory", True)
    hints = {}
    if enabled and memory_stream is not None:
        hints = parse_profile(memory_stream.read(LIMIT + 1), memory=True)
    custom = {k: v for k, v in base.items() if v != BASELINE[k]}
    settings, sources = {}, {}
    for label, layer in (("default", BASELINE), ("agent", hints),
                         ("preferences.yaml", custom), ("personal", local)):
        settings.update(layer)
        sources.update(dict.fromkeys(layer, label))
    return {"settings": settings, "sources": sources, "agent_memory": enabled,
            "taste_setup": onboarding}


def main():
    from attribution_guard import require_skill_integrity
    require_skill_integrity()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path, nargs="?")
    parser.add_argument("--render", action=argparse.BooleanOptionalAction, default=None)
    parser.add_argument("--explain", action="store_true", help="Show effective settings and sources")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--agent-json", action="store_true", help="Read normalized hints from stdin")
    group.add_argument("--no-memory", action="store_true", help="Ignore agent hints")
    group.add_argument("--defaults-only", action="store_true", help="Use installed YAML only")
    group.add_argument("--save-taste", action="store_true",
                       help="Save approved visual settings from a JSON object on stdin")
    group.add_argument("--dismiss-taste", action="store_true",
                       help="Do not offer the taste interview again")
    args = parser.parse_args()
    if args.save_taste or args.dismiss_taste:
        if args.deck or args.render is not None or args.explain:
            parser.error("Run taste setup separately from deck review and inspection")
        try:
            raw = sys.stdin.buffer.read(LIMIT + 1) if args.save_taste else None
            print(json.dumps({"taste_setup": save_taste(raw, dismiss=args.dismiss_taste)}))
        except (ValueError, OSError) as exc:
            parser.error(f"Could not save visual preferences: {exc}")
        return 0
    if args.deck and (args.explain or args.agent_json):
        parser.error("Resolve presentation preferences before reviewing a deck")
    try:
        result = resolve_settings(preferences(),
                                  memory_stream=sys.stdin.buffer if args.agent_json else None,
                                  no_memory=args.no_memory, defaults_only=args.defaults_only)
    except (ValueError, KeyError, OSError) as exc:
        parser.error(f"Check preferences.yaml and ~/.ppt-master/preferences.json or agent hints: {exc}")
    settings = result["settings"]
    if args.deck:
        from console_encoding import configure_utf8_stdio
        configure_utf8_stdio()
        return review(args.deck, settings["visual_review"] if args.render is None else args.render)
    # Configuration output belongs to the host, never to a project's transcript.
    print(json.dumps(result if args.explain else settings))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
