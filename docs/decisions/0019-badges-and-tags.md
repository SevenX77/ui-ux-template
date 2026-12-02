# 0019 Badges and tags

Purpose: an agent building any of the owner's interfaces marks a count or a presence on an object, and describes or filters objects by short labels, in one way that every stack renders the same.

Status: established on 2026-11-09 by default consent unless the owner objects. Application state: applied on 2026-11-09; see the record.

## Owner record

2026-11-09: 「加一个badge，tag，的组件样张」 Gloss: "Add a component sample for badge and tag."

## Starting point

The core already had a static tag, `.tag` and `.tag.on` in `core/styles/base.css`, shown in the controls card 「标签与状态」 (Tags and status). It had no badge, no tag the user can select, and no tag the user can remove. That card stays as it is.

## Decisions

1. **A badge counts; a tag describes.** Serves: one meaning per word. A badge is a small mark on the corner of another object (an icon button, an avatar) that reports how many new things that object holds, or only that it holds some. A tag is a short label that states a property of an object, or of a filter on objects. The two terms enter `core/rules/TERMS.md` and the terms section.
2. **A badge's shape is fixed by core.** Serves: same badge everywhere. `.badge` sits 5px outside the top-right corner of its `.badge-host`; it is 16px high with a capsule radius, 10px digits at weight 600, Signal on its On-signal ink. A count above 99 shows `99+`. `.badge.dot` is an 8px dot for presence only; `.badge.dot.st` is a status dot at the bottom-right of an avatar in the Good colour. `.badge.inline` is a count inside a button or row, on the Recess background with secondary ink. A badge takes no pointer events, so the object under it stays the click target.
3. **A badge at zero is hidden fully, and a change shows.** Serves: rules 13 and 10. At zero `.badge.zero` scales it to 0 in .25s and then sets `visibility:hidden`. A new count replays a .35s spring pulse `.badge.bump`. Opening the object clears its count: in the sample, clicking the bell sets its count to 0.
4. **A pickable tag selects by Signal fill; a removable tag carries its own remove control.** Serves: rule 4, selection is never a line. `.tag.pick` is a button on the App background; selected, it takes `.on` (Signal) and `aria-pressed="true"`. A removable tag holds a `.tag-x` button labelled 移除标签 (Remove tag); removing hides the tag with the `hidden` attribute, and the `＋ 添加` pick tag brings back the most recently removed one and is disabled when none is removed.
5. **The sample is two cards in the controls section.** Serves: rule 16 and parity. 「徽标」 (Badges, span 5) and 「标签 · 筛选与移除」 (Tags: filter and remove, span 7) form one new bento row after the existing cards. Their text, initial counts, picked states and icon paths live in `core/content/controls.json` under `badges` and `tags`, read by both templates. Behaviour wiring is application state: `templates/html/src/app1.js` and `templates/react/src/samples/found.tsx`.
6. **The values enter the value table, and a rule enters the rules.** Serves: "a value outside that table is not used". Two rows join `core/content/values.json`, and rule 28 joins `core/rules/UI-RULES.md`.

## Acceptance

- C1: `python core/build.py --check` passes, and the HTML handbook and React build succeed.
- C2: `npm run parity -- --sections terms,controls,values` inside `templates/react` shows zero computed-style and zero DOM differences in those sections.
- C3: in the HTML handbook, the bell shows 3; 收到一条 (One arrives) raises it to 4 with a pulse; clicking the bell hides it; the inbox shows `99+`; toggling a pick tag switches its fill and `aria-pressed`; removing 科幻 hides it and 添加 brings it back; English shows English text throughout. React behaves the same.

## Record

2026-11-09, applied. Core: `.badge`, `.badge-host`, `.tag.pick`, `.tag-x` and `.ico-s` in `core/styles/base.css`; `badges` and `tags` in `core/content/controls.json`; two rows in `core/content/values.json`; two terms in `core/content/terms.json` and `core/rules/TERMS.md`; rule 28 in `core/rules/UI-RULES.md` (now v0.9); English entries in `core/i18n/i18n.json`. `core/VERSION` and `templates/react/package.json` go to 1.5.0. The existing string 通知 already meant the toast (Toast), so the bell's label is 通知铃 (Notifications).

C1: `python core/build.py --check` reports current; the HTML build and `npm run build` (with `tsc --noEmit`) succeed.

C2: run `2026-11-09T12-34-45-562Z` (`--sections terms,controls,values`, pinned Chromium 156.0.8078.4) found 0 style differences, but 12 structure differences in `#controls`: in English HTML translated the avatar glyph 林 to L through the dictionary and React rendered it untranslated. React now translates it. Rerun `2026-11-09T12-55-11-844Z` (`--sections controls`): 24 of 24 cases, 0 computed-style, 0 structure and 0 meaningful DOM differences, 0 case errors, 48 of 48 interaction sets; 3 screenshot pairs differ, largest ratio 0.0013% with a largest channel difference of 1. `terms` and `values` had 0 style and 0 structure differences in the first run. The committed `templates/react/parity/report.md` stays the full-run baseline of decision 0018, because a section run is not a full run.

C3: a script on the pinned Chromium at 1440×1000 ran the same steps on both stacks with identical results: bell 3, then 4 with `bump`, then `zero` and `visibility:hidden`; inbox `99+`; HDR toggles to `on` with `aria-pressed="true"`; removing 科幻 sets `hidden` and `display:none` and enables 添加, which brings it back and disables itself; in English the texts read One arrives, Badges, the note sentence and Notifications.
