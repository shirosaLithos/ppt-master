# PPT Master 7.0

[English](./README.md) | **简体中文**

**作者**　[azusa_Lithos (@shirosaLithos)](https://github.com/shirosaLithos)

## 用途

PPT Master 将 PDF、Word 和 Markdown 文档转为可编辑的 PowerPoint 演示文稿（`.pptx`）。也可以沿用已有演示文稿的版式更新内容，或添加转场、动画和旁白。

## 7.0 新功能

- **自动制作** — 新建演示文稿时默认直接生成。想先确认大纲或版式，可以在对话中要求先看方案。
- **逐页检查与修复** — 在 Windows 上用 PowerPoint 渲染每页，标出可能的文字重叠、溢出和中文断行问题。AI 核对画面后可修复并重新导出，最多两轮。
- **中文与学术排版** — 改进 GB18030 文本导入，为中英文混排、公式、单位、图表来源和参考文献增加[检查清单](skills/ppt-master/references/quality7.md#authoring)。
- **调整页序** — [调页工具](skills/ppt-master/scripts/resequence.py) 为采用扁平布局的 Quick 项目创建副本，同步更新已标记的页码、跨页链接、备注和动画配置。遇到失效链接或不再相邻的 Morph 动画时会提示处理。
- **个人偏好** — 在 [preferences.yaml](skills/ppt-master/preferences.yaml) 中设置默认语言、画幅、动画、演讲备注和检查选项。
- **WAV 旁白** — 可直接读取 PCM WAV 音频时长，无需额外安装 `ffprobe`。

## 协议

项目采用 [MIT 许可证](LICENSE)。可选的 PDF 转换工具使用 PyMuPDF（AGPL-3.0）。[第三方图标](skills/ppt-master/templates/icons/THIRD_PARTY_NOTICES.md)遵循各自的许可协议。

## 工具

- **Codex CLI、Claude Code 或 Gemini CLI** — 通过对话发起制作或修改任务。
- **Python 3.10 及以上版本** — 运行[内置脚本](skills/ppt-master/scripts/README.md)，转换源文件、处理 SVG 图形并导出幻灯片。
- **PowerPoint** — 查看和编辑导出文件中的文字、形状和图表。
