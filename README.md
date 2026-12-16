# PPT Master 7.2

**English** | [简体中文](./README_CN.md)

**Author** · [azusa_Lithos (@shirosaLithos)](https://github.com/shirosaLithos)

## New in 7.2 · Slides that fit your taste

**Choose a look once and start your next deck with it.** PPT Master carries your preferences from the whitespace on the cover to the density of content slides and the accent colors in charts. You can change the look for any project.

### First use

The first time you ask your AI assistant to create a deck after installation, it offers a short conversation. Describe what you like or share a reference slide.

1. **Layout** — Would you rather lead with a bold headline and open space or with charts and evidence?
2. **Color** — Light or dark backgrounds? Which color should draw attention to key points?
3. **Density** — One takeaway per slide or several data series side by side?

The assistant turns your answers and permitted preferences into a **visual profile** and describes how a sample slide would look. Adjust the proposal, use it once, or approve saving it locally. Once saved, the profile applies to future decks without another interview.

> **Try it** — “Help me create a PPT Master visual profile. Suggest a style and wait for my approval before saving.”

- **One-off change** — “Try a different style for this deck without changing my defaults.”
- **Revisit** — “Update my PPT Master visual profile.”
- **Skip** — “Skip this time” writes nothing. “Don’t ask again” records only the opt-out.

Setup happens in a compatible AI conversation. Direct requests to skip questions, strict template work and unattended jobs bypass setup. Approved visual settings stay in `~/.ppt-master/preferences.json` on your machine. The skill keeps raw answers, reference images and personal details out of the profile. See [first-use instructions](skills/ppt-master/references/taste-setup.md).

## Purpose

PPT Master turns PDFs, Word documents, and Markdown files into editable PowerPoint presentations (`.pptx`). It can also update an existing deck while keeping its layout, or add transitions, animations, and narration.

## Agent memory

PPT Master can use presentation preferences available to your AI assistant. Say “use a dark theme this time” or “ignore memory for this deck” to override them.

The agent selects relevant preferences from authorized context or its native memory feature. A local script merges the settings without searching chat logs or private memory stores. The skill never writes back automatically. The personal file below also works when the assistant has no memory.

### Keep preferences across installations

Create the optional file `~/.ppt-master/preferences.json` in your home directory (`%USERPROFILE%\.ppt-master\preferences.json` on Windows). Keep it outside the repository. Start with an empty object and add only the settings you want to pin.

```json
{}
```

- Choose `auto`, `academic`, `minimal`, `business`, or `editorial` for `style`. For `density`, use `auto`, `light`, `balanced`, or `dense`.
- Set `theme` to `auto`, `light`, or `dark`. Use a six-digit hex value for `accent_color`. Set `filename_language` to `auto`, `en`, or `zh` for new files.
- You can also specify any installation setting below. Set `"agent_memory": false` to disable memory for this skill while keeping file preferences. Say “use only the installed YAML this time” to skip both layers.
- **Priority** — Current instructions and template constraints → personal JSON → customized YAML fields → agent hints → factory defaults. Use JSON to pin a value even if it matches the factory default.

Run `python scripts/master7.py --explain` in the installed skill directory to inspect file-based preferences and their sources. The CLI alone cannot see AI memory. Ask the assistant “Which preferences did you use for this deck and where did they come from?” to check an actual run. See the [merge rules](skills/ppt-master/references/personalization.md).

## 7.0 features

- **Automatic creation** — The AI creates new decks without pausing for approval by default. Ask to review the outline or layout first for a guided workflow.
- **Slide review and repair** — On Windows, PowerPoint renders each slide and flags possible text overlaps, overflow, and awkward Chinese line breaks. The AI reviews the images and can correct and re-export the deck up to twice.
- **Chinese and academic content** — Improved GB18030 text import and a new [checklist](skills/ppt-master/references/quality7.md#authoring) for mixed Chinese and English text, equations, units, chart sources, and citations.
- **Slide reordering** — The [reordering tool](skills/ppt-master/scripts/resequence.py) creates a copy of a flat Quick project and updates marked page numbers, internal slide links, notes, and animation settings. It flags broken links and Morph transitions that lose their adjacent slide.
- **Personal defaults** — Set the language, aspect ratio, animation, speaker notes, and review options in [preferences.yaml](skills/ppt-master/preferences.yaml).
- **WAV narration** — Read PCM WAV durations without installing `ffprobe`.

## Install in an AI tool

For a first install, you need Git, Python 3.10 or later, and one of the tools below. If you already use a PPT Master plugin or skill, check which copy your AI loads before installing another one.

### 1. Download and install dependencies

```bash
git clone https://github.com/shirosaLithos/ppt-master.git
cd ppt-master
python -m venv .venv
```

If your system only has `python3`, use it to create the virtual environment. Activate the environment in the same terminal using the command for your platform.

**Windows PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

Install the dependencies and check the bundled skill. The integrity check stays silent on success. The last command prints your settings.

```bash
python -m pip install -r requirements.txt
python skills/ppt-master/scripts/attribution_guard.py
python skills/ppt-master/scripts/master7.py
```

### 2. Install for your user account

Copy the entire `skills/ppt-master` folder to the location below. The destination should directly contain `SKILL.md`, `preferences.yaml`, and `scripts/`. The tilde (`~`) represents your home directory.

| AI tool (official guide) | Installed directory |
| --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/ppt-master/` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/ppt-master/` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `~/.gemini/skills/ppt-master/` |

From the repository root, run this command for Codex. For Claude Code or Gemini CLI, replace `.agents` with `.claude` or `.gemini`. The command stops if the destination already exists, preserving your settings.

```bash
python -c "from pathlib import Path; import shutil; shutil.copytree('skills/ppt-master', Path.home()/'.agents/skills/ppt-master')"
```

### 3. Try it

On Windows, the skill prefers `~/.codex/ppt-master-venv/Scripts/python.exe` if present. Make sure that environment also has the dependencies installed.

Launch the AI tool from the activated terminal and start a new session. For a desktop app, give the AI the absolute path to the Python interpreter in the repository’s `.venv`. Place a PDF in the working directory and try this prompt.

> Use PPT Master to turn report.pdf into a six-slide presentation. Keep text and charts editable and review the layout of every slide.

## Personal preferences

Edit `preferences.yaml` in **the skill directory your AI actually loads**. For Codex installed as above, use `~/.agents/skills/ppt-master/preferences.yaml`. Editing the [repository defaults](skills/ppt-master/preferences.yaml) does not change an installed copy.

```yaml
language: zh-CN
aspect_ratio: "16:9"
mode: auto
editable: true
visual_review: true
auto_repair: true
max_repair_rounds: 2
animation: subtle
speaker_notes: auto
verbose: false
```

| Setting | Values and behavior |
| --- | --- |
| `language`, `aspect_ratio` | Fallback language such as `zh-CN` or `en`. Choose `16:9` or `4:3` for the slide size. |
| `mode` | `auto` creates new decks directly and plans redesigns first. Choose `quick` for a single pass or `guided` for staged approvals. |
| `editable` | `true` favors native text and charts. Set `false` to remove that preference. |
| `visual_review`, `auto_repair` | Set each to `true` or `false` to control rendering and AI repairs independently. |
| `max_repair_rounds` | Allow 0, 1, or 2 corrective exports. |
| `animation` | `subtle` uses a restrained fade, `none` disables motion, and `auto` follows the workflow. |
| `speaker_notes` | `auto` follows the brief, `on` adds notes, and `off` skips optional notes. |
| `verbose` | `true` shows detailed progress. Use `false` for brief updates. |

For a thesis defense, try `mode: guided`, `animation: none`, and `speaker_notes: on` to review the plan first and get speaker notes without animation. Keep all ten fields, each exactly once. Save the file and run `python scripts/master7.py` from the installed skill directory with the environment active to verify the settings. Explicit requests override defaults.

## License

PPT Master uses the [MIT License](LICENSE). The optional PDF converter uses PyMuPDF (AGPL-3.0). [Third-party icons](skills/ppt-master/templates/icons/THIRD_PARTY_NOTICES.md) have their own licenses.

## Tools

- **Codex CLI, Claude Code, or Gemini CLI** — Run the workflow from a chat prompt.
- **Python 3.10+** — Run the [built-in scripts](skills/ppt-master/scripts/README.md) to convert source files, process SVG graphics, and export slides.
- **PowerPoint** — Review and edit text, shapes, and charts in the exported deck.
