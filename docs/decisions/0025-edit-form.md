# 0025 Edit form

Purpose: a person corrects the values of a page by a control everyone recognises, an Edit button that turns the values into fields, while the values at rest read as one calm, aligned list.

Status: established on 2026-12-03 by the owner's instruction of that day (record 1). Module: `core/styles`. Supersedes decision [0024](0024-in-place-edit.md) as a whole and rule 38's text, which is struck through in place. Revision 1 (2026-12-03, record 2): the Edit control is an icon, a group may be a folding card, the fields of an open form are stacked form fields, a value's notes fold, and source tags leave the rows (decision 5; decisions 2 and 3 marked in place).

## Owner record

1. **2026-12-03** (casting-front, the role profile of Casting Studio): 「UI样式能不能统一优化一下? 表单修改还是用传统的edit按钮, 再变成input框. 现在的排版样式非常难受」 (gloss: "Can the UI style be unified and improved? Editing a form should use the traditional Edit button, which then turns into input boxes. The current layout is very uncomfortable.").

## Decisions

1. **Values at rest are rows of label and value.** Serves: "one calm, aligned list". `.fe` holds `.fe-h` (the title `.fe-t` and the Edit button `.fe-edit`), `.fe-rows` and `.fe-foot`. A `.fe-row` is a grid of the label `.fe-l` (secondary ink, a fixed column of `--fe-label`, 6.5em) and the value `.fe-v` (primary ink); a note of a value (`.fe-note`, with its key `.fe-note-k`) stands under it in secondary ink. Below a container width of 300px a row stacks the label over the value.
2. **The Edit button opens the whole group.** Serves: "a control everyone recognises". ~~`.fe-edit` is a `.btn ghost sm` with the pencil.~~ `.fe-edit` is a 28-pixel icon button with the pencil, its name and tip 编辑 (revision 1). Pressing it sets `data-state=editing` on `.fe`: each editable value is replaced in its row by its field (`.input`, a `textarea.input`, `.picks`, a slider or two numbers), the row standing as a form field with the label over its control (revision 1), and `.fe-foot` shows `保存` (Save, `.btn sm`) and `取消` (Cancel, `.btn ghost sm`); Esc cancels. ~~The rows keep their columns, so the labels do not move.~~
3. **Five states.** Serves: every outcome of a save is visible. `data-state` is `idle`, `editing`, `saving` (Save busy with `aria-busy`, fields disabled), `refused` (the form stays open; `.fe-msg` under the field concerned, in the Bad colour) or `offline` (the Edit button carries `aria-disabled` and the reason as its tip). ~~A saved change marks its value's source with the tag 人工 (Manual);~~ a changed value offers its restore action after the label (revision 1); what a value is and how it is stored stays with the application.
4. **In-place edit is retired.** Serves: one way to edit. `.ie*`, the React binding `InlineEdit` and the sample 原地编辑 are removed; the sample 编辑表单 (span 7) takes the place, with a group that saves (骨相 refused outside −5 to 5) and a group that is offline. Its content is `core/content/controls.json` `editForm`; the wiring is application state in `templates/html/src/app1.js` and the React binding `EditForm` in `templates/react/src/ui/editForm.tsx`.
5. **Cards, folded notes, no source tags (revision 1).** Serves record 2. With `fold` an edit form is a card (`.fe.cfg`, the template's folding section): its head is the folding toggle (title and chevron) with the Edit icon beside it, and it starts open unless `fold` is `closed`; an open form never folds. A value's notes (须有, 忌: what the analysis wrote for this value) fold behind one line `须有 · 忌 ⌄` (`.fe-notes`), and stand unfolded as fields while the form edits. A row carries no source tag: where a value comes from is the label's tip.

## Acceptance

- C1: `python3 core/build.py --check` passes, and the HTML handbook and the React build succeed.
- C2: `node parity/check.mjs --sections controls` inside `templates/react` shows zero computed-style and zero structure differences in that section.
- C3: in either stack, 编辑 on 基本信息 turns 角色名, 骨相 and 小传 into fields; 骨相 9 and 保存 keep the form open with 超出范围：-5 到 5 under 骨相; 骨相 1 and 保存 return to reading with 1 and the restore action; 外形's 编辑 does not open and its tip reads 需要连接后端才能编辑.
