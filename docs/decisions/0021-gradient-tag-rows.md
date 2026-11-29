# 0021 Gradient tag rows: white text on dark fills, a light row

Purpose: every tag in the owner's interfaces is readable at a glance, and a tag row in Prism and Aurora shows the theme's gradient without any muddy colour.

Status: established on 2026-11-28 for the derived content below by default consent unless the owner objects. Application state: applied on 2026-11-28; see the record.

## Owner record

2026-11-28, on the gradient tag row of decision 0020 in the React handbook: 「这里标签的字必须是白色的，不然看不清 / 标签背景色深，字就是白色，背景色浅，字就是深色的同色相颜色，加一行浅色标签」 Gloss: "The text of these tags must be white, otherwise it cannot be read clearly. When a tag's background is dark, its text is white; when the background is light, its text is a dark colour of the same hue. Add a row of light tags." (The owner wrote 「潜」 and 「自」 for 「浅」 and 「字」; read as typing slips.)

## Decisions

1. **The text colour follows the fill's lightness.** Serves: readability. A dark gradient tag carries white text at 4.5:1 or more; a light gradient tag carries a dark text of its fill's hue at 4.5:1 or more. Decision 0020's single dark text for the whole row is replaced.
2. **Two rows from one swatch.** Serves: one gradient, two weights. Both rows sample the theme swatch at six evenly spaced points, as decision 0020 did. The dark row moves each sample in OKLCH lightness only, until white text reaches 4.5:1. The light row is a pale tint of each sample (lightness 0.93, 35 % of the sample's chroma) with a text of the sample's hue at lightness 0.45, moved until it reaches 4.5:1 on its tint.
3. **No muddy colour, by the smallest correction.** Serves: the owner's 「不要有屎黄色」 (decision 0020). Prism's warm end (salmon, apricot) turns brown when darkened for white text. A muddy result first gains chroma; only if it is still muddy at the most chroma sRGB holds does its hue turn toward red, one degree at a time. In Prism the apricot tag of the dark row therefore turns from hue 60° to about 45°, a burnt orange, and its light-row text turns the same way. The deviation from "same hue" is the smallest that keeps the row clean, and the build reports it.
4. **Neighbouring tags stay distinct.** Serves: a row of labels must be told apart. Neighbouring tags of a row differ by at least 0.04 in OKLab, measured where each row carries its colour: on the fills in the dark row, on the texts in the light row. Pale fills at lightness 0.93 lie too close together for the check: in Prism's warm end no fill within sRGB reaches 0.04 from its neighbour while keeping its text at 4.5:1 (measured maximum 0.0244). The later colour of a closer pair gains chroma until they differ.
5. **Names.** The dark row keeps `.tag.g1`–`.tag.g6` and tokens `--g1`–`--g6`, now with `--on-g` white. The light row is `.tag.soft.g1`–`.tag.soft.g6` with tokens `--gN-soft` (fill) and `--gN-ink` (text). `soft` follows the existing low-emphasis modifiers; in a theme without derived tokens both rows render as the plain tag.
6. **Policy is data.** All numbers above live in `core/tokens/derive.json`; `core/build.py` derives and checks; a failure stops the build.

## Final values

From `python3 core/build.py --report`. The dark row carries `--on-g` `#fff`; contrasts are WCAG 2 ratios (white on the dark fill, the text on the light fill). A correction names the colour before it, the chroma added and any hue turn.

| Theme | k | sample | dark `gk` | white on it | dark corrections | light `gk-soft` | `gk-ink` | ink on fill | light corrections |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prism | 1 | `#5b6fd8` | `#5a6ed7` | 4.52 | none | `#e0e7ff` | `#3a47ad` | 6.35 | none |
| prism | 2 | `#8d72c1` | `#8468b7` | 4.52 | none | `#ebe3ff` | `#5f438e` | 6.33 | none |
| prism | 3 | `#c075aa` | `#a75e92` | 4.51 | none | `#fbdef1` | `#7d386b` | 6.35 | none |
| prism | 4 | `#da7e91` | `#b35b6f` | 4.52 | none | `#ffdee3` | `#88354a` | 6.33 | none |
| prism | 5 | `#dd8b76` | `#b35f4a` | 4.51 | muddy (dull) #af614e: chroma +0.008 | `#ffe0d8` | `#ad2a00` | 5.44 | text: muddy (dark) #853c2a: chroma +0.068 |
| prism | 6 | `#e0985a` | `#bd551d` | 4.69 | muddy (dark) #aa6625: chroma +0.002, hue turned 15°; distinctness #b15f38: chroma +0.030 | `#fde2cd` | `#af4500` | 4.61 | text: muddy (dark) #7e4400: chroma +0.048, hue turned 16° |
| aurora | 1 | `#7a4dff` | `#7a4dff` | 4.85 | none | `#e6e5ff` | `#5a14d2` | 6.90 | none |
| aurora | 2 | `#af5fe3` | `#a151d4` | 4.52 | none | `#f1e0ff` | `#7620a5` | 6.68 | none |
| aurora | 3 | `#e471c6` | `#bb4ca0` | 4.51 | none | `#ffdcf3` | `#8d1c75` | 6.57 | none |
| aurora | 4 | `#de8ac6` | `#ab5b95` | 4.50 | none | `#fdddf2` | `#80346d` | 6.39 | none |
| aurora | 5 | `#9ca9e3` | `#6873aa` | 4.54 | none | `#e1e7fc` | `#475184` | 6.13 | none |
| aurora | 6 | `#5ac8ff` | `#007faf` | 4.51 | none | `#cfedff` | `#005d81` | 5.97 | none |

Neighbour distances (OKLab), k = 2..6. Dark fills: Prism 0.076 0.081 0.056 0.056 0.042, Aurora 0.099 0.095 0.046 0.119 0.077. Light texts: Prism 0.076 0.080 0.058 0.098 0.048, Aurora 0.097 0.096 0.047 0.118 0.062. Prism's sixth dark fill ends at hue 44.8°. No final value is muddy.

## Acceptance

- C1: `python core/build.py --check`, the unit tests, the HTML build and the React build pass.
- C2: React parity shows zero computed-style, structure and DOM differences.
- C3: in both stacks, Prism and Aurora show the dark row with white text and the light row with same-hue dark text; every pair passes 4.5:1; no tag is muddy by the rule in `derive.json`.

## Record

2026-11-28: applied together with a fix of the segmented-control indicator in `core/behavior/ux.js`, whose first-load placement failed for hosts whose indicator a template renders itself (Story Forge in React).

2026-11-28: the first application stopped at Prism's sixth light fill under a distinctness rule on the light fills; the rule was moved to the light row's texts.

2026-11-28: verified on the ThinkBook before the merge: `npm run parity -- --sections terms,controls,workspace,values` (run 2026-11-29T00-45-27-750Z) showed zero style, structure and DOM differences, 48/48 interaction checks and 864/864 workspace motion checks; 12 workspace screenshot pairs differed by at most 0.0038% of pixels and one channel step. On a fresh load the five Story Forge indicators equal their selected buttons (83, 34, 44, 27, 44 px). The full runs on Mac Intel were stopped by hover-timing and screenshot timeouts that the unchanged base 9cfc3af also showed; they are not evidence about this change.
