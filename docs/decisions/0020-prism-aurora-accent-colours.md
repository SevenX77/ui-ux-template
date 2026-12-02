# 0020 A fixed accent and gradient tags for Prism and Aurora

Purpose: Prism (light) and Aurora (dark) read as coloured themes whose accent clearly belongs to each theme, while every text and state the accent carries stays readable.

Status: established. The owner's rounds 7 and 8 fixed the accents and kept the gradient tags; on 2026-11-27 the owner directed the work finished locally (「在本地继续，做完」, gloss: "continue locally and finish it"). Application state: applied on 2026-11-27 on branch `prism-aurora-accent`; see "Adoption record". The proposal page and folder named under "Evidence" were deleted in that change and remain in history at commit `70b7a0e`.

The purpose changed in round 7: until round 6 it also said that a person can choose the product's accent from a set of colours. The owner withdrew that choice (record below).

## Owner record

- 2026-11-12 (relayed as a paraphrase): several variants of a saturated, user-selectable accent for Prism and Aurora, because both themes use a black or white accent that contradicts their character.
- 2026-11-13, on round 1 (paraphrase): far too vivid ("过于艳丽", gloss: "too gaudy"); take shadcn/ui as the reference for the feel.
- 2026-11-13, on round 2: 「没什么改变啊 / 你能不能结合原来这两个主题上面的颜色来设计啊」 (gloss: "Nothing really changed. Can't you design it using the colours already on these two themes?").
- 2026-11-13, on round 3: 「要有一个主题色，这个主题色要和你左上角这一大块渐变统一」「给一排彩色标签badge，badge从你那条渐变色里面选」「可以选不同的主题色」「不要有屎黄色」 (gloss: "There must be one theme colour, unified with that big gradient block in the top left"; "Give a row of coloured badges taken from that gradient strip"; "Different theme colours can be selected"; "No shit-yellow").
- 2026-11-13, on round 4: 「你没明白我的意思 / 1. 可以选主题色，就像shadcn一样，那些颜色，当然你要根据我们的风格调整具体颜色 / 2. 选中一个主题色，整个主题的渐变色要根据主题色来重新设定，包括左上角那两块大渐变」 (gloss: "You did not get what I meant. 1. The theme colour can be chosen, like shadcn — those colours, though you adjust the exact values to our style. 2. When a theme colour is selected, all of the theme's gradients are reset from that theme colour, including the two big gradients in the top left.").
- 2026-11-13, on rounds 5 and 6: 「怎么这颜色越改越丑了啊 / 1. 不要选多种主题色了，就固定主题色。用我截图的蓝色和紫色 / 2. 渐变色标签保留 / 出一个顶板设计」 (gloss: "Why do the colours get uglier with every revision? 1. No more choosing among several theme colours; fix the theme colour. Use the blue and the violet from my screenshots. 2. Keep the gradient-coloured tags. Produce a final design."). 顶板 is read as 定版 ("final version"), a typing slip. The calling session identified the two screenshots: the blue is the Prism panel at the round-5 default accent (primary button `#6572b9` with white text, next to today's Prism Volume card); the violet is the Aurora panel at that default (primary button `#7a4dff` with white text, next to today's Aurora Volume card).
- 2026-11-13, on the final design (commit `4c39879`), with a crop of the Prism panel showing the primary button `#6572b9` above the first gradient tag 剧情 `#6276e0`: 「主题色要用类似下面那个饱和度更高的这种，颜色再偏蓝一点点」 (gloss: "The theme colour should be like the more saturated one below it, and a little bit bluer.").

The quotations are records. The operative reading is "Decision" below: the round-7 ruling withdraws the selectable accent of rounds 3–6 and keeps the gradient-coloured row of round 3, which this decision calls gradient tags; the round-8 note replaces Prism's accent by a more saturated, slightly bluer one (Decision 1).

## Terms

- **Accent** (主题色): the colour a theme gives to Signal, the small solid colour meaning "this is the current one" (`core/rules/TERMS.md`): token `signal`, with `on-signal` the text drawn on it.
- **Link and line colour** (`signal-ink`): the shade of the accent used where the accent is drawn as text or as a thin line (links, focus outlines, the active input line), chosen so that it reads on the theme's text surfaces.
- **Reading highlight** (`mark`) and **selected-row tint** (`sel`): two tints that core draws under text.
- **Volume card**: the card with the theme's radial gradient (token `vol`), drawn with text colour `vol-ink`.
- **Swatch**: the gradient that represents a theme (`swatch` in `core/tokens/themes.json`); for Prism and Aurora a three-stop linear gradient.
- **Gradient tag**: a tag, the short label that describes a property of an item (for example 剧情 "story", 角色 "cast"), whose fill is one sample of the theme's swatch. Six gradient tags take the swatch at 0, 20, 40, 60, 80 and 100 %. They are tags and not badges: they name what an item is about and carry no count or status.
- **Muddy colour**: a colour that is olive or brown by the rule in `core/proposals/0020-accents/design.json` (`muddy`), calibrated in rounds 4–6 on the owner's 「不要有屎黄色」.
- **OKLCH**: L lightness (0–1), C chroma (0 is grey), h hue in degrees. **Contrast** is the WCAG 2 ratio: 4.5:1 for text, 3:1 for a state shown by a fill.

## Current state

`core/tokens/themes.json` gives Prism and Aurora their ink colour as accent: Prism `"signal":"#14151a"` with `"on-signal":"#fff"`, Aurora `"signal":"#f3f3f5"` with `"on-signal":"#0b0b0d"`. Their colour lives in the Volume card and the swatch:

| | Prism (light) | Aurora (dark) |
| --- | --- | --- |
| `vol` | `radial-gradient(70% 90% at 12% 92%,#3b3f9e 0,transparent 70%),radial-gradient(70% 90% at 100% 100%,#c6e6f5 0,transparent 68%),radial-gradient(90% 80% at 40% 0,#a4c3e2 0,transparent 75%),#7c8fc9` | `radial-gradient(60% 90% at 8% 100%,#7a4dff 0,transparent 68%),radial-gradient(60% 90% at 100% 100%,#ff7ab8 0,transparent 66%),radial-gradient(70% 70% at 60% 0,#5ac8ff 0,transparent 70%),#15151c` |
| `swatch` | `linear-gradient(135deg,#5b6fd8,#d9779f,#e0985a)` | `linear-gradient(135deg,#7a4dff,#ff7ab8,#5ac8ff)` |
| `mark` / `sel` | `#d9dff8` / `#e6e9f1` | `#2a2442` / `#2a2a31` |

Core draws the accent as a line in nine declarations: the focus outline (`core/styles/base.css` line 14, `data.css` line 85, `scenes.css` line 143, `sf.css` line 358), the active input line (`base.css` line 122, `data.css` line 36), the drop target (`scenes.css` line 284), the kanban column under a drag (`scenes.css` line 306) and the notes focus (`scenes.css` line 329).

## Decision

1. **One fixed accent per theme, no picker.** Aurora takes the violet its Volume card paints, `#7a4dff`. Prism takes a blue of its own gradient family at the saturation of its first gradient tag (table below). No option list, picker or per-accent value exists (serves: the accent belongs to the theme, because it is a colour of the theme's own gradient).
   - **Prism's accent (round 8).** Start: the 剧情 tag `#6276e0`, oklch(0.6025 0.1613 272.63), the swatch's first stop lightened for its dark tag text. Turn the hue 6° toward blue, to 266.63; this sits in the middle of the "a little bit bluer" range of 4–8°, and the owner asked for a small step. Then move the lightness by the smallest amount that carries white text at 4.5:1 and fills at 3:1 against every Prism surface: −0.027. Chroma is kept, because sRGB holds up to 0.232 at that lightness and hue. Result: `#4d71d7`, oklch(0.5746 0.1615 266.70), white text 4.51:1. `design.json` states this derivation (`derive`: from `#6276e0`, dh −6), and `build.py` computes the value.
   - **Same family as the Volume card.** The Volume card's colours lie between hue 228 and 276 (deep pool `#3b3f9e` 276, base `#7c8fc9` 270, top pool `#a4c3e2` 249, ice pool `#c6e6f5` 228), and its chroma reaches 0.151 in the deep pool. The new accent, at hue 267 and chroma 0.162, sits between the base and the top pool with the deep pool's saturation, so it reads as the card's own blue. The swatch's first stop `#5b6fd8` (oklch 0.579 0.161 272) is almost the same colour, 6° less blue. The Volume card is unchanged.
   - The previous accent `#6572b9` (round 4: the first point of the Volume card's fade that carries white text, 36.1 % of the way from the base `#7c8fc9` to the deep pool `#3b3f9e`) had chroma 0.110 and read greyish next to the tags.
2. **The Volume card and the swatch stay exactly as today.** `vol` and `swatch` are not changed (serves: the theme keeps its character; only the black or white accent goes).
3. **Links and thin lines use `signal-ink`.** The accent itself reads as text at only 4.17:1 on Prism's card and 3.62:1 on Aurora's card, below 4.5. `signal-ink` is the accent moved by the smallest OKLCH lightness change that reads at 4.5:1 on app and card: Prism `#4d71d7` (L 0.575) darkens by 0.018 to `#486bd1`, which reads 4.52:1 on its card; Aurora `#7a4dff` (L 0.577) lightens by 0.048 to `#8668ff`, which reads 4.54:1 on its card. Thin lines would pass 3:1 with the accent itself; they take `signal-ink` too, so that a focused link and its outline are one colour (serves: every text and line in the accent is readable).
4. **The reading highlight follows the accent; the selected-row tint stays.** `mark` is the accent mixed into the app surface at 20 %, the proportion production highlights use: for Prism, `color-mix(in srgb, #4d71d7 20%, #fff)` = `#dbe3f7`, on which the ink `#14151a` reads 14.19:1. `sel` stays today's neutral tint (serves: the highlight is visibly the theme's colour; the selection tint needs no hue).
5. **Gradient tags.** A row of six tags filled with the swatch sampled at six even points, in gamma-encoded sRGB, the space in which browsers draw a gradient of hex stops, so each tag equals the swatch at its point. The text is one dark theme colour for the row: Prism `ink` `#14151a`, Aurora `on-c` `#0b0b0d`; white would read only 4.05:1 on Prism's first tag. A sample below 4.5:1 moves in OKLCH lightness only, by the smallest step that passes. Example: Prism's first sample is the swatch's first stop `#5b6fd8`, which reads 4.09:1 with `#14151a`; lightened by 0.024 it becomes `#6276e0` at 4.50:1. The other five samples pass unchanged (serves: the coloured row the owner kept, readable).
6. **Checks stay on every remaining value:** the contrast thresholds (text on the accent 4.5, accent fill against ground, app, card, sunk and raise 3, link and line 4.5, ink on the highlight 7, tag text 4.5) and the muddy check. `python3 -I core/proposals/0020-accents/build.py --check` fails when a value misses one.

## Final values

From `core/proposals/0020-accents/values.md`, generated by `build.py` from `design.json` and `core/tokens/themes.json`. The contrast column names the surface with the lowest ratio.

| Token | Prism | contrast | Aurora | contrast | today (Prism / Aurora) |
| --- | --- | --- | --- | --- | --- |
| `signal` | `#4d71d7` | fill 3.68 (sunk) | `#7a4dff` | fill 3.27 (raise) | `#14151a` / `#f3f3f5` |
| `on-signal` | `#fff` | 4.51 on signal | `#fff` | 4.85 on signal | `#fff` / `#0b0b0d` |
| `signal-ink` (new) | `#486bd1` | 4.52 (card) | `#8668ff` | 4.54 (card) | none |
| `mark` | `#dbe3f7` | ink 14.19 | `#261d43` | ink 14.15 | `#d9dff8` / `#2a2442` |
| `sel` (unchanged) | `#e6e9f1` | ink 15.01 | `#2a2a31` | ink 12.86 | same |

Gradient tags (`g1`–`g6`, text `on-g`):

| Theme | text | g1 剧情 | g2 角色 | g3 场景 | g4 配乐 | g5 字幕 | g6 特效 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Prism | `#14151a` | `#6276e0` 4.50 | `#8d72c1` 4.61 | `#c075aa` 5.53 | `#da7e91` 6.40 | `#dd8b76` 6.97 | `#e0985a` 7.65 |
| Aurora | `#0b0b0d` | `#7f5aff` 4.50 | `#af5fe3` 5.21 | `#e471c6` 7.00 | `#de8ac6` 8.01 | `#9ca9e3` 8.61 | `#5ac8ff` 10.43 |

No final value is muddy. Aurora's accent is the round-4 default, the lower-left pool of its Volume card `#7a4dff`, which carries white text at 4.85:1. Prism's is derived from its first gradient tag (Decision 1). Prism's fill contrasts: ground 3.88, app 4.51, card 4.17, sunk 3.68, raise 4.51.

**Only Prism and Aurora carry gradient tags.** Their swatches are three-stop gradients. The other four themes have a flat or split swatch (Pure `#111110`, Neon `#84cc16`, Paper a hard 50 % split of `#e8e6e1` and `#e0641f`, Ember a radial to the dark brown `#3a2a1c`), so sampling them gives one colour or a muddy one. In those themes a gradient tag renders as a plain tag.

## Why the multi-accent work was dropped

The owner ruled on 2026-11-13 that the accent is fixed (record above), after rounds 5 and 6 had grown less attractive with each revision. Rotating every gradient of the theme to a chosen hue needed guards against olive, rust and cobalt colours, and a hue-path rule, and still changed the theme's character. The fixed accent comes from the theme's own gradient and needs none of that. Removed from the proposal in round 7:
- the accent options (shadcn's colour themes in the pair's style), the picker and the overview grid;
- the hue-rotation recipe of the Volume card, swatch and `sel`, with its gamut repairs and path rule;
- the per-accent CSS (`accents.css`), the shadcn and Tailwind reference values (`reference.json`) and the option data (`variants.json`);
- the cobalt, error-colour, distinctness and Volume-text comparisons, which only applied to generated options.

Rounds:
- Round 1 (`734a881`): eight-hue, peak-chroma and swatch-derived accents with a page wash. Too vivid.
- Round 2 (`0a916fa`): Tailwind-ramp accents after shadcn. Looked unchanged.
- Round 3 (`a4e5573`): the category colours as equal accents; the adjusted apricot `#ba7536` was the "shit-yellow".
- Round 4 (`9a0225e`): one accent from the Volume card and a row of swatch samples; the source of this decision's final values.
- Round 5 (`b60c933`): shadcn-style options that regenerate every gradient. The calling session's review found the green olive and the orange swatch passing through yellow-green.
- Round 6 (`4e12cca`): an olive rule, a rust band and a hue-path rule for the generated gradients.

## Adoption

The adoption step starts after decision 0019's tag and badge work is committed, because both change `core/styles/base.css`, `core/rules/UI-RULES.md`, `core/VERSION` and the content files. It reconciles the gradient tag with the tag component as 0019 leaves it.

1. **Data.** In `core/tokens/themes.json`, Prism and Aurora declare `signal`, `on-signal` and the new `signal-ink` as above; the other four themes gain `signal-ink` equal to their `signal`. The highlight proportion, the tag count, the tag text token, the thresholds and the muddy rule move into versioned core data with a schema.
2. **Derived tokens.** `core/build.py` derives `mark` (the accent mixed into `app` at the declared proportion) and, for themes whose swatch is a gradient of three or more hex stops, `g1`–`g6` and `on-g`. It fails when a value misses a contrast threshold or is muddy. No hex value of `mark` or of a tag is written by hand.
3. **Styles.** The nine line declarations listed under "Current state" read `signal-ink`. Core gains the gradient tag style: core `.tag` geometry with fill `g1`–`g6` and text `on-g`, falling back to the plain tag where a theme has no `g` tokens.
4. **Rules and terms.** `core/rules/TERMS.md` gains Gradient tag and the link and line colour; `core/rules/UI-RULES.md` states that Prism and Aurora carry a fixed theme accent and that gradient tags label properties.

## Acceptance criteria for the adoption step

1. `core/tokens/themes.json`: Prism and Aurora carry the `signal`, `on-signal` and `signal-ink` values above; `vol`, `swatch` and `sel` are byte-identical to today; the other four themes differ only by `signal-ink` equal to `signal`.
2. `python3 core/build.py --check` passes. The derived `mark`, `g1`–`g6` and `on-g` equal the tables above; the build fails on a contrast or muddy violation, which is shown by one deliberately failing value in a test.
3. In a browser, the computed tokens of Pure, Neon, Paper and Ember equal today's, and a gradient tag there renders as a plain tag.
4. The handbook shows the Prism and Aurora accents and a gradient tag sample with its rule. The generated handbook is rebuilt with `python3 -I templates/html/src/build.py`.
5. The React template renders the same through core: `npm run build` passes and `npm run parity` shows no new differences, with Prism and Aurora checked.
6. `core/VERSION` is raised. `core/proposals/0020-accents/` and `templates/html/proposals/theme-accents.html` are deleted in the same change.

## Open item

The Volume card's white text sits over light pools. The contrast of `vol-ink` `#fff` against the card under its text (the 10th percentile of the pixels in the text region, x 5–70 %, y 5–27 %, measured in round 5) is 2.04:1 on Prism and 3.25:1 on Aurora. The 30px figure needs 3:1 and the 11.5px label 4.5:1, so Prism fails both and Aurora's label fails. This decision keeps the Volume card unchanged, so the defect stays; fixing it changes today's look and needs its own decision.

## Evidence

- Presentation page `templates/html/proposals/theme-accents.html`, served from the repository root (`python3 -m http.server 8793 --bind 127.0.0.1`, then `/templates/html/proposals/theme-accents.html`). It shows one panel per theme (the Volume card beside the accent, the gradient tags under the swatch line, and the buttons, segmented control and status tags, inputs with the focus line, switch, checkbox and slider, link and keyboard focus ring, and a scene card with the reading highlight and progress), today against the final design in four small panels, and the values with their contrast at the bottom.
- Values: `core/proposals/0020-accents/values.md` and `values.json`, generated with `final.css` by `build.py` from `design.json` and `core/tokens/themes.json`.
- Screenshots in `/tmp/theme-accent-proposals-7/` (not kept in git), taken 2026-11-13 with Playwright Chromium 156.0.8078.4 (`chromium-1248`, decision 0018): `page-1440.png` (the full page at 1440 wide), `panel-prism-1440.png`, `panel-aurora-1440.png`, `today-vs-final.png`, `values.png` and `page-390.png` (the full page at 390 wide). The page logged no console errors and has no horizontal overflow at 390 wide.
- Round 8 (Prism's accent from its first gradient tag): the page adds a strip under the panels with three primary buttons, the previous `#6572b9`, the 剧情 tag `#6276e0` and the final `#4d71d7`. Screenshots in `/tmp/theme-accent-proposals-8/` at 1440 wide and device scale 2: `panel-prism-1440.png`, `button-over-tags.png` (the primary button above the tag row, like the owner's crop) and `prism-accent-step.png`. No console errors; no horizontal overflow at 390 wide. Aurora's computed button colour stays `rgb(122, 77, 255)`.
- Earlier rounds: this file and the proposal folder at the commits listed under "Why the multi-accent work was dropped", and screenshots in `/tmp/theme-accent-proposals/` to `/tmp/theme-accent-proposals-6/`.

## Adoption record

2026-11-27, applied after decision 0019 was committed (`9a600d3`). Executed by Prime (`openai-codex/gpt-6.2-sol`) from the caller's brief; checked by the caller.

- Data: `core/tokens/themes.json` gives Prism `signal #4d71d7`, `on-signal #fff`, `signal-ink #486bd1` and Aurora `signal #7a4dff`, `on-signal #fff`, `signal-ink #8668ff`; their hand-written `mark` is removed. Pure, Neon, Paper and Ember gain only `signal-ink` equal to their `signal`. The derivation policy (thresholds, surfaces, highlight mix, tag sampling, text tokens, muddy rule) is `core/tokens/derive.json`, described by `core/tokens/derive.schema.json`; `core/build.py` reads it through `core/derive.py` and fails on a missing key, a contrast miss or a muddy value.
- Derived tokens in `core/dist/tokens.css` equal "Final values": Prism `mark #dbe3f7`, `g1`–`g6` `#6276e0 #8d72c1 #c075aa #da7e91 #dd8b76 #e0985a`, `on-g #14151a`; Aurora `mark #261d43`, `g1`–`g6` `#7f5aff #af5fe3 #e471c6 #de8ac6 #9ca9e3 #5ac8ff`, `on-g #0b0b0d`. Compared with the previous `tokens.css`, the four other themes differ only by `signal-ink`.
- Styles: the nine line declarations read `--signal-ink`; `.tag.g1`–`.tag.g6` fill from `--g1`–`--g6` with text `--on-g` and fall back to the plain tag. The handbook and the React template render a gradient tag row (剧情 角色 场景 配乐 字幕 特效) in the card 「标签 · 筛选与移除」; English reuses the existing dictionary entries Characters, Scenes and Subtitle, so that each Chinese word keeps one translation. Terms Gradient tag and Link and line colour; rule 1 extended and rule 29 added (rules v0.10). `core/VERSION` and the React package 1.6.0. The proposal folder and page are deleted.
- Checks: `python core/build.py --check` reports `core/dist is current`; `python -I -m unittest discover -s core/tests` ran 4 tests OK (exact derived values, a contrast failure for Prism `signal #9aa6e0`, a muddy failure for `#ba7536`, a missing policy key); the HTML build and `npm run build` succeed. In pinned Chromium 156.0.8078.4 the computed tokens of all six themes match the values above, and in the four other themes `.tag.g1` computes to the plain tag.
- Parity, full run `2026-11-27T09-39-36-120Z`: 384/384 section cases, 72/72 chrome cases, 48/48 interaction sets, zero computed-style, structure, meaningful DOM and case errors. The strict screenshot verdict stays false as in the committed baseline: 82 unequal raw pairs, 80 after nearest-neighbour sampling (baseline 79 and 77). The unequal pairs lie in `#agents`, `#canvas`, `#more`, `#shape`, `#workspace`, `#gallery` and one `#daily` pair, and occur in the unchanged themes as in Prism and Aurora; the changed section `#controls` has no unequal pair in any of its 24 cases. The run therefore shows no difference attributable to this decision; the rise from 77 to 80 is not explained by it and is not otherwise established.
- Acceptance criterion 5 ("no new differences") is met for style, structure, DOM and interaction, and for screenshots in the changed section; the screenshot count elsewhere is recorded above as found.

