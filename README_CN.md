# PPT Master 7.2

[English](./README.md) | **简体中文**

**作者**　[azusa_Lithos (@shirosaLithos)](https://github.com/shirosaLithos)

## 7.2 新功能 · 让 PPT 更合你的审美

**选一次喜欢的风格，以后做 PPT 就有了自己的起点。** 从封面的留白、正文的信息密度到图表的强调色，PPT Master 会把你的偏好用在整套幻灯片里。每次任务仍然可以换风格。

### 第一次使用

安装后，第一次让 AI 创作演示文稿时，Agent 会主动问几个简短问题。你可以直接说喜欢什么，也可以给它看一页喜欢的幻灯片。

1. **选版面** — 喜欢醒目的大标题和留白，还是图表与数据占主角？
2. **定配色** — 偏爱浅色还是深色？希望用什么颜色突出重点？
3. **调节奏** — 每页讲一个观点，还是把几组数据放在一起比较？

Agent 会结合你的回答和获准使用的偏好，生成一份**审美方案**，用一页具体的排版示例说明效果。你可以调整、只用于本次，或确认保存到本机。保存后，下次无需重新回答。

> **立即体验**　“帮我建立 PPT Master 审美档案，先给我一个风格建议，等我确认再保存。”

- **临时切换**　“这次换个风格，不改我的默认设置。”
- **重新设置**　“重新调整我的 PPT Master 审美档案。”
- **跳过**　“这次跳过”不会写文件。“以后不再问”只记录关闭引导的选择。

首次引导由支持该技能的 AI 在对话中发起。直接出稿、严格套用模板和无人值守任务会跳过引导。已保存的视觉设置保存在本机 `~/.ppt-master/preferences.json`。技能不会把问答原文、参考图或个人资料写进档案。详见[首次使用说明](skills/ppt-master/references/taste-setup.md)。

## 用途

PPT Master 将 PDF、Word 和 Markdown 文档转为可编辑的 PowerPoint 演示文稿（`.pptx`）。也可以沿用已有演示文稿的版式更新内容，或添加转场、动画和旁白。

## 使用 Agent 记忆

开始制作前，PPT Master 会参考 AI 已获准使用的演示偏好。支持记忆的 Agent 可以在新任务中沿用你明确表达过的排版习惯。你仍可以说“这次用深色”或“这次不使用记忆”。

**如何生效**　由 Agent 从可用上下文或获准使用的记忆功能中提取偏好，交给本地脚本合并。脚本不会搜索历史聊天或私有记忆库，也不会自动写回记忆。若 AI 没有提供记忆，仍可使用下方个人配置。

### 跨安装保留个人偏好

在用户主目录下创建 `.ppt-master` 文件夹和其中的 `preferences.json`，即 `~/.ppt-master/preferences.json`（Windows 为 `%USERPROFILE%\.ppt-master\preferences.json`）。这是可选的本机文件，不用放进仓库。从空对象开始，按需添加想固定的字段。

```json
{}
```

- `style` 可选 `auto`、`academic`、`minimal`、`business`、`editorial`。信息密度 `density` 可选 `auto`、`light`、`balanced`、`dense`。
- `theme` 可选 `auto`、`light`、`dark`。强调色 `accent_color` 使用六位十六进制色值。新文件命名语言 `filename_language` 可选 `auto`、`en`、`zh`。
- 也可填写下方安装配置中的任意字段。设置 `"agent_memory": false` 可关闭本技能的记忆读取，个人文件仍然生效。要暂时跳过这两项，直接说“这次只用安装配置”。
- **优先顺序**　当前要求和模板限制 → 个人 JSON → 修改过的 YAML 字段 → Agent 记忆 → 出厂默认值。想固定一个与出厂值相同的设置，也请写入 JSON。

在已安装的技能目录运行 `python scripts/master7.py --explain` 查看文件配置及来源。命令行本身看不到 AI 记忆。想确认某次制作实际采用的偏好，可以问 AI：“这份 PPT 用了哪些个人偏好？分别来自哪里？”详见[偏好合并规则](skills/ppt-master/references/personalization.md)。

## 7.0 功能

- **自动制作** — 新建演示文稿时默认直接生成。想先确认大纲或版式，可以在对话中要求先看方案。
- **逐页检查与修复** — 在 Windows 上用 PowerPoint 渲染每页，标出可能的文字重叠、溢出和中文断行问题。AI 核对画面后可修复并重新导出，最多两轮。
- **中文与学术排版** — 改进 GB18030 文本导入，为中英文混排、公式、单位、图表来源和参考文献增加[检查清单](skills/ppt-master/references/quality7.md#authoring)。
- **调整页序** — [调页工具](skills/ppt-master/scripts/resequence.py) 为采用扁平布局的 Quick 项目创建副本，同步更新已标记的页码、跨页链接、备注和动画配置。遇到失效链接或不再相邻的 Morph 动画时会提示处理。
- **个人偏好** — 在 [preferences.yaml](skills/ppt-master/preferences.yaml) 中设置默认语言、画幅、动画、演讲备注和检查选项。
- **WAV 旁白** — 可直接读取 PCM WAV 音频时长，无需额外安装 `ffprobe`。

## 在 AI 工具中安装

以下步骤适用于首次安装。已有同名插件或 Skill 时，先确认 AI 加载的是哪一份，避免重复安装。准备好 Git、Python 3.10 或更高版本，以及下表中的任一 AI 工具。

### 1. 下载并安装依赖

```bash
git clone https://github.com/shirosaLithos/ppt-master.git
cd ppt-master
python -m venv .venv
```

如果系统只有 `python3`，用它创建虚拟环境。在当前终端中激活环境，按系统任选一条命令。

**Windows PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

安装依赖并检查仓库里的 Skill。校验成功时第一条检查命令没有输出，第二条会打印当前配置。

```bash
python -m pip install -r requirements.txt
python skills/ppt-master/scripts/attribution_guard.py
python skills/ppt-master/scripts/master7.py
```

### 2. 安装到个人技能目录

将整个 `skills/ppt-master` 文件夹复制到下表所示位置，确保目标目录内直接包含 `SKILL.md`、`preferences.yaml` 和 `scripts/`。`~` 代表用户主目录。

| AI 工具（官方说明） | 安装后的目录 |
| --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/ppt-master/` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/ppt-master/` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `~/.gemini/skills/ppt-master/` |

在仓库根目录运行以下命令即可安装到 Codex。使用 Claude Code 或 Gemini CLI 时，把命令中的 `.agents` 换成 `.claude` 或 `.gemini`。目标目录已存在时命令会停止，保留原有设置。

```bash
python -c "from pathlib import Path; import shutil; shutil.copytree('skills/ppt-master', Path.home()/'.agents/skills/ppt-master')"
```

### 3. 试用

Windows 上若已有 `~/.codex/ppt-master-venv/Scripts/python.exe`，本技能会优先使用它，请确认该环境也已安装依赖。

在已激活虚拟环境的终端启动 AI 工具并新建会话。若使用桌面应用，请告诉 AI 使用仓库中 `.venv` 的 Python 解释器，并提供其绝对路径。把 PDF 放进当前工作目录后，可以这样提问。

> 用 PPT Master 把 report.pdf 做成 6 页中文汇报，保留可编辑文字和图表，最后逐页检查排版。

## 个人偏好

编辑**实际加载的 Skill 目录**中的 `preferences.yaml`。例如，按上面步骤安装的 Codex 使用 `~/.agents/skills/ppt-master/preferences.yaml`。修改仓库里的[默认文件](skills/ppt-master/preferences.yaml)不会自动更新已复制的版本。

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

| 设置 | 可选值与作用 |
| --- | --- |
| `language`、`aspect_ratio` | 备用语言如 `zh-CN`、`en`。画幅可选 `16:9` 或 `4:3`。 |
| `mode` | `auto` 默认直接新建，重设计时先规划。选 `quick` 优先快速制作，选 `guided` 分阶段确认。 |
| `editable` | `true` 优先使用原生文字和图表，`false` 取消这项偏好。 |
| `visual_review`、`auto_repair` | 分别用 `true` 或 `false` 控制渲染检查和 AI 修复。 |
| `max_repair_rounds` | 允许修复后重新导出 0、1 或 2 次。 |
| `animation` | `subtle` 使用轻微淡入淡出，`none` 关闭动画，`auto` 由工作流决定。 |
| `speaker_notes` | `auto` 按任务决定，`on` 添加演讲备注，`off` 关闭可选备注。 |
| `verbose` | `true` 显示详细进度，`false` 仅显示简要进度。 |

例如，答辩前想先确认大纲、关闭动画并生成讲稿，可把对应三项改为 `mode: guided`、`animation: none` 和 `speaker_notes: on`。保留全部十个字段，每项只写一次。保存后在安装目录打开终端，用已激活的环境运行 `python scripts/master7.py` 核对配置。对话中的明确要求优先于默认值。

## 协议

项目采用 [MIT 许可证](LICENSE)。可选的 PDF 转换工具使用 PyMuPDF（AGPL-3.0）。[第三方图标](skills/ppt-master/templates/icons/THIRD_PARTY_NOTICES.md)遵循各自的许可协议。

## 工具

- **Codex CLI、Claude Code 或 Gemini CLI** — 通过对话发起制作或修改任务。
- **Python 3.10 及以上版本** — 运行[内置脚本](skills/ppt-master/scripts/README.md)，转换源文件、处理 SVG 图形并导出幻灯片。
- **PowerPoint** — 查看和编辑导出文件中的文字、形状和图表。
