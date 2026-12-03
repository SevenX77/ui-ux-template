# 0024 In-place edit

Purpose: an agent building any of the owner's interfaces lets a person correct a value where it is read, in one way that every stack renders the same, without the page moving and with every outcome of the save visible.

Status: ~~established on 2026-12-02 by default consent unless the owner objects. Application state: applied on branch `feat/inline-edit`; see the record.~~
> **Superseded** by decision [0025](0025-edit-form.md) on 2026-12-03: values are edited through a group's Edit button; in-place edit is retired.

## Starting point

The core had a text field (`.input`), a slider, a segmented control, pickable tags and a menu, but no way to edit a value in the place it is read. Casting Studio decision 0142 D6 (casting-backend, `casting-studio/docs/decisions/0142-editable-role-profile-through-the-workbench-and-mcp.md`) needs one for every analysed attribute of a role's profile, and the global frontend rule requires a component that the template lacks to be added to the template first.

This decision is numbered 0024 and its rule 38 because the open branch `feat/upstreaming-v1-9` already holds decision 0023 and rules 32 to 37; whichever merges second keeps its numbers.

## Decisions

1. **The value is its own trigger.** Serves: one control per value, no extra buttons at rest. `.ie` holds `.ie-v`, a button whose text is the value; a click, or Enter while it has the focus, opens the editor. A pencil `.ie-pen` at the trigger's right edge shows on hover and on `:focus-visible` only (rule 24), in room the trigger reserves, so it never pushes the text.
2. **The field covers the value's own box.** Serves: rule 25, nothing moves. In editing, `.ie-in` (an `.input`) is placed absolutely over the trigger and the trigger is hidden, keeping its size. Enter or leaving the field saves; Esc cancels; a field of several lines breaks the line with Shift+Enter. A chooser that cannot fit the box (a list, a slider, two numbers) opens as `.ie-pop`, a floating panel under the value on the Raise surface with the float shadow, and closes on Esc or a press outside it.
3. **A save has five states, and core draws them.** Serves: every outcome is visible. `data-state` on `.ie` is `idle`, `saving` (the new value stays in place at secondary ink with `aria-busy`), `saved`, `refused` (the old value returns and the reason shows in `.ie-msg` under it, in the Bad colour) or `offline` (the trigger carries `aria-disabled` and the reason as its tip; the pencil shows at .4). `editing` is the open editor. What a value is and how it is stored stays with the application.
4. **The sample is one card in the controls section.** Serves: rule 16 and parity. 「原地编辑」 (In-place edit, span 7) shows a text value, a number on a range whose out-of-range save is refused, and an offline value; a saved value's source tag reads 人工 (Manual). Text and values live in `core/content/controls.json` under `inlineEdit`; behaviour wiring is application state in `templates/html/src/app1.js` and in `templates/react/src/samples/found.tsx`, which renders the React binding `InlineEdit` of `templates/react/src/ui/inlineEdit.tsx`.
5. **A rule and a term enter the rules.** Rule 38 joins `core/rules/UI-RULES.md`; the term 原地编辑 (In-place edit) joins `core/rules/TERMS.md`.

## Acceptance

- C1: `python3 core/build.py --check` passes, and the HTML handbook and the React build succeed.
- C2: `node parity/check.mjs --sections controls` inside `templates/react` shows zero computed-style and zero structure differences in that section.
- C3: in either stack, clicking 林晚 opens a field over it with the same box; Enter with a new name dims it, then the 人工 tag shows; setting 骨相 to 9 shows 9 dimmed, then −2 returns with 超出范围：-5 到 5 under it; 年龄 does not open and its tip reads 需要连接后端才能编辑.

## Record

2026-12-02, applied on `feat/inline-edit`. Core: `.ie`, `.ie-v`, `.ie-pen`, `.ie-in`, `.ie-pop`, `.ie-msg` and `.ie-cell` in `core/styles/base.css`; `inlineEdit` in `core/content/controls.json`; English entries in `core/i18n/i18n.json`; rule 38 and one term. `core/VERSION` stays 1.8.0 on this branch, because `feat/upstreaming-v1-9` raises it to 1.9.0; the merge that comes second raises it once more. The first consumer is Casting Studio's role profile (casting-front `casting-studio/src/ui/inlineEdit.tsx`, a copy of the React binding).
