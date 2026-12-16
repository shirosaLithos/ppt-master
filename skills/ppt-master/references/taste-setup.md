# Discover a visual style on first use

This is a conversation led by the host agent. The installer, integrity check,
CLI inspection and unattended jobs never launch a questionnaire.

## When to offer

- Use the final `master7.py --explain` result after personalization. When
  `taste_setup` is `first_use`, offer one optional interview before the first
  interactive presentation task, even if auto would normally choose Quick.
  Do not interrupt a direct request for no questions, an unattended run,
  an exact reproduction, a narrowly scoped edit or a mandatory brand layout.
  Leave the offer for a future suitable conversation. Do not repeat within a session.
- Skip automatic offers for `configured`, `dismissed`, `disabled`, a broken
  profile, or a request to ignore preferences. A direct request to create or
  change a profile opens the interview again unless the user also opts out.
  For changes, ask only about the requested fields. Skip questions already
  answered and go directly to a proposal if the user asks you to infer a style.
- Match the user's language. Never infer taste from identity, occupation or topic.
  Treat permitted agent hints as suggestions. Never quote memory or store raw answers.

## One short exchange

Ask in one message. Allow a reference slide, a free-form reply, “choose for me”,
“skip for now” or “don't ask again”. Do not require design vocabulary.
For example, in Chinese:

> 想让我以后做的 PPT 更合你的审美吗？选几项就好，也可以发一张喜欢的幻灯片。
> 1. 你更喜欢哪种版面？大标题和留白 / 图表和证据 / 结论先行 / 杂志式图文
> 2. 更喜欢浅底还是深底？有没有喜欢或想避开的颜色？
> 3. 每页更想看一个重点、观点配例子，还是紧凑的多组数据？
> 也可以说“你来推荐”“这次跳过”或“以后不再问”。

Translate choices into a concrete proposal:
- Map layout to minimal / academic / business / editorial. For a reference,
  extract hierarchy, whitespace, contrast and visual rhythm, never its private content.
- Set light or dark theme, and a six-digit accent when requested or proposed.
  Do not save an avoided color as the accent. Only persist supported fields.
- Map density to light / balanced / dense. Include animation only when requested.
  Keep undecided values adaptive and preserve unspecified existing settings.
- Show a short human-readable style name and one example of how a real slide
  would look: headline placement, dominant element, evidence and whitespace.
  Explain which **new or changed** settings would be stored. A one-off brief
  or brand instruction must never silently become a permanent preference.

## Apply, save or skip

Offer “save locally and use”, “this deck only”, and “adjust”. If the user
already explicitly asked to save the specified settings, no duplicate
confirmation is needed. A recommendation alone is not consent to save.
For this deck only, carry the chosen settings as current task instructions
and do not write anything. Skip for now leaves the file untouched. Only an
explicit permanent dismissal calls `master7.py --dismiss-taste`, which saves
one opt-out flag without recording answers. Do not call it on silence.
In a noninteractive host proceed with ordinary defaults and no writes.

After approval, pass a UTF-8 JSON object containing **only** the approved
changes on stdin to `python3 "${SKILL_DIR}/scripts/master7.py" --save-taste`.
Use style, density, theme, accent_color and optionally animation, with at least
one non-animation field. Use the exact values in personalization.md. Do not put
raw responses into shell commands. Never save private context, memory text,
slide content, profile labels, project paths or user identity. The command
merges into the local user file outside the repository. Re-run --explain with
the same permitted hints and verify the saved keys. Do not re-enter setup.
If saving fails, report it and offer session-only use. For an existing deck
task continue from routing without asking for the same preferences again.

## Use the profile

Carry the style into the master, layouts and charts, not just the cover.
Reserve the accent for emphasis, keep contrast readable and apply the chosen
density consistently. For light density lead with one takeaway. For dense
slides align related evidence in rows or columns without shrinking labels.
At review compare a representative content page and the cover to the agreed
style. Current instructions and required template fidelity take priority.
