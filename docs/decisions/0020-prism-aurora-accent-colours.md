# 0020 A selectable accent for Prism and Aurora

Purpose: the Prism and Aurora themes read as coloured themes in the character they already have, and a person using a product built on this template can choose that product's accent from a set of colours, while every text and state the accent carries stays readable.

Status: open. Missing: the owner's review of the round-6 proposal on its screenshots. Application state: proposal only, round 6. The recipe, the option values, the comparison page and its screenshots exist on branch `theme-accent-proposals`; `core/tokens/themes.json`, `core/dist/` and both templates are unchanged.

## Owner record

- 2026-11-12 (relayed as a paraphrase): several variants of a saturated, user-selectable accent for Prism and Aurora, because both themes use a black or white accent that contradicts their character.
- 2026-11-13, on round 1 (paraphrase): far too vivid ("过于艳丽", gloss: "too gaudy"); take shadcn/ui as the reference for the feel.
- 2026-11-13, on round 2: 「没什么改变啊 / 你能不能结合原来这两个主题上面的颜色来设计啊」 (gloss: "Nothing really changed. Can't you design it using the colours already on these two themes?").
- 2026-11-13, on round 3: 「要有一个主题色，这个主题色要和你左上角这一大块渐变统一」「给一排彩色标签badge，badge从你那条渐变色里面选」「可以选不同的主题色」「不要有屎黄色」 (gloss: "There must be one theme colour, unified with that big gradient block in the top left"; "Give a row of coloured badges taken from that gradient strip"; "Different theme colours can be selected"; "No shit-yellow").
- 2026-11-13, on round 4: 「你没明白我的意思 / 1. 可以选主题色，就像shadcn一样，那些颜色，当然你要根据我们的风格调整具体颜色 / 2. 选中一个主题色，整个主题的渐变色要根据主题色来重新设定，包括左上角那两块大渐变」 (gloss: "You did not get what I meant. 1. The theme colour can be chosen, like shadcn — those colours, though you adjust the exact values to our style. 2. When a theme colour is selected, all of the theme's gradients are reset from that theme colour, including the two big gradients in the top left.").

The round-4 note withdraws the round-3 constraint that accents come only from the themes' own colours. The quotations stay as records; the operative reading is the round-5 and round-6 requirements below.

## Review record

- 2026-11-13, the calling session's review of the round-5 screenshots, made before they were shown to the owner (a finding of the calling session, not an owner statement): the green option, built from shadcn's green theme, which uses Tailwind lime, reads olive; the orange option's swatch runs from orange to lime, so its middle passes through yellow-green and khaki, which breaks the owner's 「不要有屎黄色」. Round 6 answers this finding with G1–G4.

## Terms

- **Accent** (主题色): the colour a theme gives to Signal, the small solid colour meaning "this is the current one" (`core/rules/TERMS.md`): `--signal`, with `--on-signal` drawn on it.
- **Accent option**: one selectable accent, with an id shared by both themes of the pair (for example `blue`) and a value per theme.
- **Theme gradients**: the colours of a theme that are gradients or tints: the **Volume card** (token `vol`: radial pools fading to transparent over a base colour, with text colour `vol-ink`), the **swatch** (the three-stop gradient that represents the theme), the **badges** sampled from the swatch, the selected-row tint `--sel` and the highlight `--mark`.
- **Recipe**: a theme's gradients written relative to its default accent: each colour keeps today's OKLCH lightness L and chroma C and takes the accent's hue plus a fixed offset dh.
- **Chroma band**: the lowest and highest OKLCH chroma among a theme's own colours (`c1`–`c5` and the swatch stops): Prism 0.113–0.161, Aurora 0.127–0.247.
- **Cusp lightness** of a hue: the lightness at which sRGB holds the most chroma for that hue (yellow about 0.87, orange 0.70, blue about 0.45).
- **OKLCH**: L lightness (0–1), C chroma (0 is grey), h hue in degrees. ΔE is the Euclidean distance in OKLab.
- **Contrast** is the WCAG 2 ratio: 4.5:1 for text (labels, links, badges), 3:1 for a state shown by a fill.

## Current state

`core/tokens/themes.json` gives Prism and Aurora the ink colour as accent (Prism `"signal":"#14151a"`, Aurora `"signal":"#f3f3f5"`). Their colour lives in two gradient tokens and their category colours:

| | Prism (light) | Aurora (dark) |
| --- | --- | --- |
| `vol` | `radial-gradient(70% 90% at 12% 92%,#3b3f9e 0,transparent 70%),radial-gradient(70% 90% at 100% 100%,#c6e6f5 0,transparent 68%),radial-gradient(90% 80% at 40% 0,#a4c3e2 0,transparent 75%),#7c8fc9` | `radial-gradient(60% 90% at 8% 100%,#7a4dff 0,transparent 68%),radial-gradient(60% 90% at 100% 100%,#ff7ab8 0,transparent 66%),radial-gradient(70% 70% at 60% 0,#5ac8ff 0,transparent 70%),#15151c` |
| `swatch` | `linear-gradient(135deg,#5b6fd8,#d9779f,#e0985a)` | `linear-gradient(135deg,#7a4dff,#ff7ab8,#5ac8ff)` |
| `sel` / `mark` | `#e6e9f1` / `#d9dff8` | `#2a2a31` / `#2a2442` |
| `c1`–`c5` | `#5b6fd8` `#d9779f` `#e0985a` `#4fb892` `#8f7fd6` | `#8b7bff` `#f06fb0` `#ffab5e` `#4fd6b0` `#6fb7ff` |
| `good` / `bad` | `#2fa37a` / `#d9536f` | `#4fd6b0` / `#f06fb0` |

No other token of the two themes is a gradient. Gradients in `core/styles` (for example the Voice glow `conic-gradient(from 200deg,var(--c1),var(--c5),var(--c2),var(--c3),var(--c1))`, the steps chart `linear-gradient(to top,var(--c1),var(--c5))`) are built from the category colours.

**A defect found in today's Prism card.** The Volume card's white text sits over light pools: the contrast of `vol-ink` `#fff` against the card under its text (the 10th percentile of the pixels in the text region, x 5–70%, y 5–27%) is 2.04:1 on Prism and 3.25:1 on Aurora. The 30px figure needs 3:1 and the 11.5px label 4.5:1, so today's Prism card fails both and Aurora's label fails. This proposal does not change it, because the default must reproduce today's look; it records the defect for its own decision.

## Earlier rounds

- Round 1 (`734a881`): eight-hue, peak-chroma and swatch-derived accents with a page wash. Too vivid.
- Round 2 (`0a916fa`): Tailwind-ramp accents after shadcn. Looked unchanged: all defaults violet, none from the themes. Its shadcn and Tailwind values stay in `reference.json` and supply round 5's hues.
- Round 3 (`a4e5573`): the category colours as equal accents, lightness-adjusted; the adjusted apricot `#ba7536` was the "shit-yellow".
- Round 4 (`9a0225e`): one accent taken from the Volume card, swatch badges, two options. Rejected: the options should be shadcn's colours, and choosing one should regenerate the gradients.
- Round 5 (`b60c933`): shadcn's colour themes in the pair's style, and a recipe that regenerates every gradient from the chosen accent. The review record above found olive green and a yellow-green passage in orange; three of Prism orange's badges were left out as brown.

## Round-5 requirements

- **R1 Options like shadcn's, in this pair's style.** The options are shadcn/ui's colour themes (blue, violet, purple, rose, red, orange, amber, yellow, green, teal), each moved into the theme's style, with ids shared by the pair; the default, `original` (本色), reproduces today's look (serves: the person can choose a familiar colour that still looks like this theme).
- **R2 The accent drives every gradient of the theme.** Choosing an option regenerates the Volume card, the swatch, the badges sampled from it, `--sel` and `--mark` (serves: the whole theme reads in the chosen colour, not only its buttons).
- **R3 Generation is a rule.** The gradients come from a recipe, data in `variants.json`, computed in OKLCH and gamut-mapped to sRGB; applied to the default accent it reproduces today's gradients (serves: every option is the same theme, and today's look is one of them).
- **R4 Guards.** No brown, ochre, caramel, tan or olive anywhere; the contrast checks; no cobalt on black; error-colour handling; the Volume card's white text no less readable than today (serves: readable, and nothing muddy).

## Round-6 requirements

Each serves R4's "nothing muddy" and the owner's 「不要有屎黄色」, and keeps R1–R3.

- **G1 A clean green.** The green option takes the Tailwind green family (hue 149°) at shadcn's usual steps, green-600 for Prism and green-500 for Aurora, instead of shadcn's green theme, which is lime (hue 132°) and reads olive once its chroma is moved into Prism's band (serves: a green that reads green).
- **G2 No olive, khaki or mustard.** Yellow-green is rejected at any lightness, unless it is a light, saturated colour the theme itself already uses; yellow-orange must stay bright and clean as before. The rule applies to every emitted colour: accents, Volume pools and base, swatch stops, every badge and every tint (serves: no muddy colour anywhere).
- **G3 Hue paths avoid the banned hues.** A generated gradient whose colours or whose drawn path would pass through yellow or yellow-green turns the other way round the hue circle; the choice is a rule written as data, and the default still reproduces today exactly (serves: the gradients stay clean without a hand-picked exception per accent).
- **G4 Six badges.** Every accent shows all six badges; none is left out (serves: the badge row the owner asked for in round 3 is complete for every choice).

Category colours `c1`–`c5`, `good` and `bad` stay fixed and do not follow the accent. Categories identify data series and statuses identify outcomes (UI rule 15: a core, its link and its detail share their category colour); if they followed the accent, a chart's series or a failure would change colour when the person changes a preference. The core-style gradients built from them therefore stay fixed as well.

## R1: options in the pair's style

For each shadcn colour theme, `build.py` reads shadcn's primary from `reference.json`: the light primary for Prism, the dark primary for Aurora, as a Tailwind step in OKLCH. An option may name its own steps in `variants.json` (`primary`); since round 6 green does (G1): `green-600` oklch(0.627 0.194 149.2) and `green-500` oklch(0.723 0.219 149.6), shadcn's usual 600/500 steps, because shadcn's green theme is lime.

1. **Hue and lightness** are shadcn's.
2. **Chroma** keeps shadcn's relative strength inside the theme's chroma band. shadcn's chroma is placed as a position between the lowest and highest chroma of the ten primaries in that mode (light 0.118–0.288, dark 0.140–0.265), and the colour takes the same position in the theme's band (Prism 0.113–0.161, Aurora 0.127–0.247). Prism's options are therefore softer than shadcn, as Prism's own colours are; Aurora's stay close to shadcn's, as Aurora's own colours are.
3. **Lightness then moves** by the smallest change that lets one of the theme's text colours (`on-c`, `ink`, `vol-ink`) reach 4.5:1, the fill reach 3:1 on every surface, and the colour pass the cobalt and muddy checks (R4).

Worked example, blue. shadcn's light primary is `blue-700`, oklch(0.488 0.243 264.4). Its chroma sits at 0.735 of the light range, so Prism's chroma is 0.113 + 0.735 × 0.048 = 0.148, giving `#3459b3`. White text on it reaches 6.51:1 and the fill 5.31:1, so nothing moves. Aurora's chroma is 0.127 + 0.824 × 0.120 = 0.226, giving `#1a4cdd` (L 0.488). That is a dark blue on black, which the cobalt rule forbids, so the lightness rises by 0.132 to `#467cff` (L 0.621). There the dark text `#0b0b0d` reaches 5.23:1 and the fill 4.21:1.

**Offered** (all checks pass; signal-ink is the link and focus-line colour):

| Option | Prism accent | text, contrast | signal-ink | Aurora accent | text, contrast | signal-ink |
| --- | --- | --- | --- | --- | --- | --- |
| 本色 `original` (default) | `#6572b9` (Volume fade) | `#fff` 4.51 | `#606cb3` | `#7a4dff` (Volume pool) | `#fff` 4.85 | `#8668ff` |
| 蓝 `blue` (blue-700) | `#3459b3` | `#fff` 6.51 | `#3459b3` | `#467cff` (L +0.132, cobalt) | `#0b0b0d` 5.23 | `#467cff` |
| 紫 `purple` (purple-600 / -500) | `#8757c1` | `#fff` 5.04 | `#8757c1` | `#aa4ffe` | `#0b0b0d` 4.92 | `#ac53ff` |
| 橙 `orange` (orange-600 / -500) | `#cf6840` (L −0.014) | `#14151a` 4.95 | `#b8532b` | `#fc7100` | `#0b0b0d` 7.02 | `#fc7100` |
| 绿 `green` (green-600 / -500) | `#399652` (L −0.025) | `#14151a` 4.91 | `#20813f` | `#00c65a` | `#0b0b0d` 8.64 | `#00c65a` |
| 青 `teal` (teal-600 / -500) | `#009488` | `#14151a` 4.85 | `#007f75` | `#00b9a6` | `#0b0b0d` 7.95 | `#00b9a6` |

The closest two offered accents differ by ΔE 0.078 in Prism and 0.086 in Aurora. Teal and green lie within 30° of the success colour in both themes and are flagged, not excluded: "current" and "done" have the same polarity, and status is always also written in text.

**Not offered:**

| Option | stopped by | detail |
| --- | --- | --- |
| 紫罗兰 `violet` | same colour as the default | Aurora `#8c58fd` is ΔE 0.039 from the default `#7a4dff` (minimum 0.04); in Aurora the default already is shadcn's violet |
| 玫瑰 `rose` | error colour | Prism `#c54f5a` 7° from `bad` `#d9536f`; Aurora `#f9345b` 25° from `bad` `#f06fb0` |
| 红 `red` | error colour | Prism `#c24f46` 17° from `bad` `#d9536f` |
| 琥珀 `amber` | no clean fit in Prism | from `#ce7e38`, no lightness passes both the 3:1 fill on Prism's white surfaces and the muddy check (R4) |
| 黄 `yellow` | no clean fit in Prism | from `#eecb5b`, the same |

Red and rose are excluded rather than flagged: a primary action in the error colour reads as a destructive one, and no text on the button can undo that reading. Amber and yellow are dropped from both themes because a shared id needs a value in both; Aurora could carry them (bright with dark text), but Prism cannot. A yellow dark enough to show a switch on white is mustard. shadcn's neutral `mono` theme is not listed because it is today's black and white accent.

## R2 and R3: the recipe

`variants.json` `recipe` holds, per theme, the default accent and every gradient colour as (L, C, dh), plus the Volume pools' geometry:

| | Prism (accent `#6572b9`, h 275.0) | Aurora (accent `#7a4dff`, h 288.0) |
| --- | --- | --- |
| Volume pool 1 | L 0.4226, C 0.1513, dh +1.44 (deep, lower left) | L 0.5768, C 0.247, dh 0 (lower left) |
| Volume pool 2 | L 0.9065, C 0.0394, dh −46.76 (ice, lower right) | L 0.7511, C 0.1742, dh +65.31 (lower right) |
| Volume pool 3 | L 0.8048, C 0.0554, dh −26.01 (top) | L 0.7908, C 0.1268, dh −54.20 (top) |
| Volume base | L 0.658, C 0.0896, dh −4.62 | L 0.199, C 0.0139, dh −2.51 |
| Swatch stops | (0.5792, 0.1611, −2.21), (0.6896, 0.1298, +80.63), (0.7386, 0.1168, +145.69) | (0.5768, 0.247, 0), (0.7511, 0.1742, +65.31), (0.7908, 0.1268, −54.20) |
| `sel` | L 0.934, C 0.0113, dh −4.98 | L 0.2879, C 0.0127, dh −2.00 |

**Reproduction.** Applied to the default accents, the recipe reproduces today's `vol`, `swatch` and `sel` exactly: `build.py` compares the generated strings with the tokens character by character, and all six are equal (difference 0). The geometry is kept. The lightness and chroma stay today's, so each option keeps the theme's light-and-soft or dark-and-luminous structure, and only the hue turns to the accent. For example, Prism blue rotates every colour by 265 − 275 = −10°: its Volume deep pool becomes `#26459f`, and its swatch `#4375d8 → #d378ad → #e59464`.

**Guards on generated colours.** sRGB gamut mapping lowers chroma where a hue cannot hold it. Then a brown colour (R4) is repaired: a dull one gets the chroma that takes it out of the dull region, and a dark one is lifted to its band's cusp factor times its hue's cusp lightness. An olive colour has no repair, because it is olive at any lightness; the path rule below keeps generated hues out of the olive band instead. A cobalt colour on black is lifted to L 0.62. Every repair is listed in `values.md`. Round 6's repairs:
- Prism orange: the deep lower-left pool lifts from the rust `#832f00` to `#ae440a`, and the base gains chroma (`#d27459`).
- Aurora orange: the lower-left pool and swatch stop 1 lift to `#e66700`.
- Aurora blue: pool 1 and stop 1 lift out of cobalt.

**The path rule (G3; data in `variants.json` `recipe.path`).** Each theme has two generated colour sets: the Volume card (three pools and the base) and the swatch (three stops). A set offends when:
- one of its colours has a hue in 70–135° (yellow and yellow-green) with chroma ≥ 0.03, or is muddy (R4);
- one of 41 even points of the swatch, mixed in sRGB as browsers draw it, has such a hue or is muddy;
- a pixel of the Volume card (every fourth pixel, at 280×256) is olive. A pool fading to Aurora's dark base is a glow, as in Ember, so dark brown pixels do not count.

Colours and points within 5° of the accent's own hue are exempt. The avoided band starts at 70°, below the olive band, because the recipe keeps today's lightness and a hue from 70° up turns olive as soon as it is not very light.

The set's offsets dh are tried in a fixed order, and the first that does not offend is used:
1. **As written.**
2. **All mirrored:** every dh becomes −dh, a mirror image of the recipe that keeps the spacing between its hues.
3. **Offending folded:** each offending colour goes to the other side of the accent, past the farthest colour already there, by its own offset (dh becomes −sign(dh) × (|dh| + the largest |dh| on that side)). A folded swatch then runs one way round the hue circle: its offsets go to the stops in order of size.

If no order passes, the build stops. Mirroring one colour alone is not an order: Aurora's offsets lie on both sides of the accent (+65.31 and −54.20), so mirroring one of them would put two colours 11° apart and the gradient would lose a hue. The default's sets pass as written, so the default still reproduces today exactly.

Worked example, orange.
- **Prism**, accent `#cf6840` at hue 41.2. As written, the swatch offsets −2.21, +80.63, +145.69 give hues 39, 122, 187. Stop 2 sits in the avoided band, and 21 of the 41 path points are yellow-green or muddy; round 5 drew this as `#c64f25 → #c3df7b → #35c2b6`. All mirrored, the offsets +2.21, −80.63, −145.69 give hues 43, 321, 255 and the swatch `#c45215 → #bf7fcc → #77adf3` (orange, orchid, blue), which passes. The badges are `#cf5c23 · #c2645e · #c076a7 · #b188d4 · #949be3 · #77adf3`. Prism orange's Volume card passes as written (hues 43, 354, 14, 37).
- **Aurora**, accent `#fc7100` at hue 47.6. As written, the swatch offsets 0, +65.31, −54.20 give 48, 113, 353: stop 2 is yellow-green, and round 5 drew it as `#e66700 → #dae446 → #fa98c1`. All mirrored gives 48, 342, 102: stop 3 is yellow-green. Folded, stop 2 goes to −(65.31 + 54.20) = −119.51, and the swatch, ordered by size, takes the offsets 0, −54.20, −119.51: hues 48, 353, 288 and the swatch `#e66700 → #ff7ab7 → #b7afff` (orange, pink, lavender). The badges are `#e66700 · #f06f49 · #fa7692 · #f185c5 · #d49ae2 · #b7afff`. Before the swatch was ordered, the folded path ran orange → lavender → pink, and its orange-to-lavender stretch was the dull salmon `#ce7d66`.

Where each option turned:

| Option | Prism Volume | Prism swatch | Aurora Volume | Aurora swatch |
| --- | --- | --- | --- | --- |
| `original`, `blue` | as written | as written | as written | as written |
| `purple` | as written | all mirrored (304 → 222 → 157) | as written | as written |
| `orange` | as written | all mirrored (43 → 321 → 255) | pool 2 folded (48, 288, 354) | folded (48 → 353 → 288) |
| `green` | all mirrored (148, 196, 175) | as written (147 → 230 → 295) | pool 3 folded (150, 215, 269) | folded (150 → 215 → 269) |
| `teal` | as written | as written | pool 3 folded (182, 247, 301) | folded (182 → 247 → 301) |

**Badges** are the generated swatch sampled at six even points in sRGB (the space browsers draw it in), as solid fills with one theme text colour for the row. Since round 6 (G4), every sample becomes a badge: a sample that is muddy moves in lightness like any other, and if one cannot be cleaned the build fails instead of leaving it out. All six options show six badges in both themes; the lowest badge-text contrast is 4.50.

**`--mark`** is the accent mixed into the app surface at 20%. In Aurora orange that mix is a dark brown, so the proportion falls to 11%, where it carries too little chroma to read as a hue.

**Volume text.** Each option's card is checked against today's card of the same theme under the text (10th-percentile contrast, tolerance 0.1). All pass:
- Prism: 1.99 (teal) to 2.11 (orange), against today's 2.04.
- Aurora: 3.20 (blue) to 3.46 (orange), against today's 3.25.

## R4: the muddy check

Rule (data in `variants.json` `brown`). A colour is **muddy** when it is olive or brown:
- **Olive** (G2). Its hue is 85–135° (yellow-green) and its chroma is ≥ 0.03, at any lightness. The only exception is a colour within ΔE 0.02 of one of the theme's own colours (`c1`–`c5`, swatch, Volume) that is itself light (L ≥ 0.85) and saturated (≥ 0.8 of the chroma sRGB holds there). Prism and Aurora carry no such colour, so every yellow-green is rejected.
- **Dark brown.** Its chroma is ≥ 0.03, it is not a pale tint (L < 0.80), and its L is below a factor times its hue's cusp lightness: 0.92 for hue 45–85° (yellow-orange) and 0.75 for hue 30–45° (orange), because a redder orange stays orange to a deeper shade.
- **Dull brown.** Its chroma is ≥ 0.03, its hue is 30–85°, it is a mid tone (L < 0.85), and its chroma is below 0.55 of the most sRGB holds at that lightness and hue.

Round 5's dark and dull ranges reached 125° and 135°; round 6 ends them at 85°, because the olive clause now covers yellow-green at every lightness.

Calibration (`build.py` gives these results):
- Olive: the round-5 offenders `#c7c379` (Prism green Volume top pool, hue 106), `#829d5b` (Prism green Volume base, hue 127), `#c4c26a` (Prism orange swatch midpoint, hue 108) and `#dae446` (Aurora orange swatch stop, hue 113, light and saturated but not a theme colour); the styled lime-600 `#639233` (hue 131.7), which sets the band's upper edge at 135 rather than 130. The light `#a7d987` (hue 133.9) falls inside the band and is rejected with it.
- Dark brown: `#ba7536` (round 3's "shit-yellow", 0.83 of cusp), amber-700 `#b45309`, `#c58947` (0.87); in the orange band, Prism orange's round-5 deep pool `#832f00` (hue 42.6, 0.61 of cusp), orange-900 `#7e2a0c` (0.61) and orange-800 `#9f2d00` (0.71).
- Dull brown: the tan `#c17e67` (chroma 0.44 of maximum) and the salmon `#ce7d66` (0.49).
- Clean: Prism's apricot `#e0985a`, orange-500 `#fe6e00`, yellow-500 `#edb200` (hue 84.5), `#e8b054` (hue 77.5, 0.96 of cusp), orange-700 `#c43e00` (0.83), Prism orange's link `#b8532b` (0.82), green-600's styled `#399652` and green-500's `#00c65a`.

The check applies to every emitted colour: accents, signal-ink, `--mark`, every Volume and swatch colour, and every badge. `build.py --check` fails if any offered value is muddy, if a chosen colour set still offends the path rule, or if a theme shows fewer than six badges.

What R4 removed:
- The amber and yellow options.
- The olive green of round 5, replaced through G1.
- The yellow-green and khaki the rotation produced, now avoided by the path rule rather than repaired, and the rust pool of Prism orange, repaired by lightness.

## How the choice is exposed (adoption)

1. **Data.** Prism and Aurora in `core/tokens/themes.json` gain `accents`: the default id, the option list (`id`, shadcn family, optional Tailwind steps, names), and the recipe with its path rule. The style band, thresholds, muddy (olive and brown), cobalt, collision and distinctness rules and the shadcn reference move into a versioned core data file with a schema; no hex value of an option is written by hand.
2. **Derived tokens.** `core/build.py` writes, per theme and option, `[data-scheme=prism][data-accent=blue]{--signal:…;--on-signal:…;--signal-ink:…;--mark:…;--sel:…;--vol:…;--swatch:…}` and the badge colours, and fails when an offered value misses a check or when the default does not reproduce today's tokens.
3. **Selection.** `data-accent="<id>"` on `<html>` next to `data-scheme`. An unknown id or a theme without `accents` keeps the default. The handbook stores the id under `localStorage` key `accent`, accepts `#accent=<id>`, passes it to the phone frame, and shows the options as dots after the theme dots, only on Prism and Aurora, with one sliding indicator (UI rule 19).
4. **signal-ink** becomes a token of every theme (equal to `signal` where there are no accents), and the line declarations (focus outline, active input line, drop and kanban targets, notes focus) read it.

## Acceptance criteria for the adoption step

1. `core/tokens/themes.json`: Prism and Aurora carry `accents` with the recipe; the other four themes gain only `signal-ink`.
2. `core/build.py` derives every option's tokens, gradients and badges as above; `--check` passes, the default reproduces today's `vol`, `swatch` and `sel` exactly, and the derived values equal the tables in `core/proposals/0020-accents/values.md` at adoption time.
3. With `data-accent` absent, unknown, or set on Pure, Neon, Paper or Ember, the computed tokens equal that theme's defaults (browser-checked).
4. The handbook picker shows the dots only on Prism and Aurora, keeps the option across a Prism–Aurora switch, restores it from `localStorage` and `#accent=`, and passes it to the phone frame; choosing an option changes the Volume card, swatch and badges.
5. `core/rules/UI-RULES.md` rules 1, 2 and 15 and `core/rules/TERMS.md` (Signal; new terms Accent and Badge) state the selectable accent, that it drives the theme's gradients, and that categories and statuses stay fixed. Surfaces stay neutral.
6. The badge component is decided with whatever badge decision is then in the repository.
7. An input in error shows its message text.
8. The React template renders the same picker through core; `npm run build` passes and `npm run parity` shows no new differences, with the default and two other options checked in both themes.
9. `core/VERSION` is raised; `core/proposals/0020-accents/` and `templates/html/proposals/theme-accents.html` are deleted in the same change.

The Prism Volume text contrast recorded under "Current state" is a separate open defect; fixing it changes today's look and needs its own decision.

## Evidence

- Comparison page `templates/html/proposals/theme-accents.html`, served from the repository root (`python3 -m http.server 8793 --bind 127.0.0.1`, then `/templates/html/proposals/theme-accents.html`). It shows:
  - the options not offered, with the reason for each;
  - an overview grid (production and every option, in both themes, each with a small Volume card, the swatch and the primary controls);
  - one picker for both theme panels, each panel holding the Volume card, the accent with its derivation, the order the path rule chose for each colour set and the repairs, the swatch strip with its six sample points, the badges and the components.
- Values: `core/proposals/0020-accents/values.md` and `values.json`, generated by `build.py` from `variants.json`, `reference.json` and `core/tokens/themes.json`.
- Screenshots in `/tmp/theme-accent-proposals-6/` (not kept in git), taken 2026-11-13 with Playwright Chromium 156.0.8078.4 (`chromium-1248`, decision 0018) at 1440×1080. Each was inspected for olive, khaki, mustard and brown; the inspection found Prism orange's rust pool `#832f00`, which led to the 30–45° dark-brown band, and the shots were taken again after the repair:
  - `overview.png`;
  - `section-accent-original.png` (the full section at the default);
  - `section-accent-blue.png`, `-purple.png`, `-orange.png`, `-green.png` and `-teal.png`;
  - `section-intro.png`.
  
  The page logged no console errors and has no horizontal overflow at 390 wide.
- Earlier rounds: `/tmp/theme-accent-proposals/` to `/tmp/theme-accent-proposals-5/`, and this file at commits `734a881`, `0a916fa`, `a4e5573`, `9a0225e` and `b60c933`.
