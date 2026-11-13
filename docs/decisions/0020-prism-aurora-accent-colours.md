# 0020 A selectable accent for Prism and Aurora

Purpose: the Prism and Aurora themes read as coloured themes in the character they already have, and a person using a product built on this template can choose that product's accent from a set of colours, while every text and state the accent carries stays readable.

Status: open. Missing: the owner's review of the round-4 proposal on its screenshots. Application state: proposal only, round 4. The candidate values, the comparison page and its screenshots exist on branch `theme-accent-proposals`; `core/tokens/themes.json`, `core/dist/` and both templates are unchanged.

## Owner record

- 2026-11-12 (relayed as a paraphrase by the calling session's brief): the owner asked for several variants of a saturated, user-selectable accent for Prism and Aurora, because both themes use a black or white accent that contradicts their character.
- 2026-11-13, after the round-1 screenshots (relayed as a paraphrase): the colours are far too vivid ("过于艳丽", gloss: "too gaudy") and do not match the original themes; take shadcn/ui as the reference for the feel of the colours.
- 2026-11-13, after the round-2 screenshots: 「没什么改变啊 / 你能不能结合原来这两个主题上面的颜色来设计啊」 (gloss: "Nothing really changed. Can't you design it using the colours that are already on these two themes?").
- 2026-11-13, annotating the round-3 screenshot of variant A (category colours):
  1. 「要有一个主题色，这个主题色要和你左上角这一大块渐变统一」 (gloss: "There must be one theme colour, and it must be unified with that big gradient block in the top left", the Volume card).
  2. 「给一排彩色标签badge，badge从你那条渐变色里面选」 (gloss: "Give a row of coloured badges; take the badge colours from that gradient strip of yours", the swatch gradient).
  3. 「可以选不同的主题色」 (gloss: "Different theme colours can be selected").
  4. 「不要有屎黄色」 (gloss: "No shit-yellow", the muddy caramel such as round 3's adjusted apricot `#ba7536`).

The quotations stay as records; the operative reading is the round-4 requirements below.

## Terms

- **Accent** (主题色): the colour a theme gives to Signal, the small solid colour meaning "this is the current one" (`core/rules/TERMS.md`). In tokens it is `--signal`; the text drawn on it is `--on-signal`.
- **Theme colours**: the colours a theme already carries in `core/tokens/themes.json`: the **swatch** (the three-stop gradient that represents the theme in the theme picker), the **category colours** `c1`–`c5`, the status colours `good` and `bad`, and the **Volume card** (token `vol`: radial colour pools fading to transparent over a base colour) with its text colour `vol-ink`.
- **Fade**: the run of colours a Volume pool paints as it fades into the colour beneath it. A pool of colour P at opacity a over base B shows `a·P + (1−a)·B` in sRGB; every such colour appears on the card.
- **Chroma share**: how much of the colour a viewer sees on the Volume card comes from one of its colours: that colour's chroma, weighted by its opacity at each pixel of the rendered card, summed over the card and divided by the total of all colours.
- **Accent option**: one selectable accent. Its id is shared by both themes of the pair, and each theme gives it its own value and name.
- **Badge**: a small label with a coloured fill marking a category, drawn here with core `.tag` geometry. A badge is not the accent and does not mean "current".
- **signal-ink**: the shade of the accent used where the accent is itself text or a thin line (a link, a focus ring, an active input's line). It equals `--signal` whenever `--signal` already reads on the theme's surfaces.
- **OKLCH**: a colour space in which equal lightness looks equally light across hues. L is lightness (0–1), C is chroma, the strength of colour (0 is grey), h is hue in degrees.
- **Contrast** is the WCAG 2 contrast ratio. "Text" means 11–13px text, so 4.5:1 applies, including button labels and badge labels; "non-text" means a state shown by a fill or line, for which WCAG 1.4.11 asks 3:1.

## Current state

`core/tokens/themes.json` line 12 (Prism) and line 17 (Aurora) set the accent to the theme's ink colour:

```text
line 12  prism:  "signal":"#14151a","on-signal":"#fff","sel":"#e6e9f1","mark":"#d9dff8"
line 17  aurora: "signal":"#f3f3f5","on-signal":"#0b0b0d","sel":"#2a2a31","mark":"#2a2442"
```

The two themes' colour lives only in their theme colours:

| | Prism (light) | Aurora (dark) |
| --- | --- | --- |
| Swatch | `linear-gradient(135deg,#5b6fd8,#d9779f,#e0985a)` | `linear-gradient(135deg,#7a4dff,#ff7ab8,#5ac8ff)` |
| Volume card `vol` | `radial-gradient(70% 90% at 12% 92%,#3b3f9e 0,transparent 70%),radial-gradient(70% 90% at 100% 100%,#c6e6f5 0,transparent 68%),radial-gradient(90% 80% at 40% 0,#a4c3e2 0,transparent 75%),#7c8fc9` | `radial-gradient(60% 90% at 8% 100%,#7a4dff 0,transparent 68%),radial-gradient(60% 90% at 100% 100%,#ff7ab8 0,transparent 66%),radial-gradient(70% 70% at 60% 0,#5ac8ff 0,transparent 70%),#15151c` |
| Text on the Volume card `vol-ink` | `#fff` | `#fff` |
| Category colours | `c1 #5b6fd8` `c2 #d9779f` `c3 #e0985a` `c4 #4fb892` `c5 #8f7fd6` | `c1 #8b7bff` `c2 #f06fb0` `c3 #ffab5e` `c4 #4fd6b0` `c5 #6fb7ff` |
| Text on category colours `on-c` | `#fff` | `#0b0b0d` |
| Status `good` / `bad` | `#2fa37a` / `#d9536f` | `#4fd6b0` (= `c4`) / `#f06fb0` (= `c2`) |

37 lines in `core/styles/` read `var(--signal)` (base.css 11, scenes.css 8, more.css 7, data.css 5, sf.css 6), and further lines read `--on-signal`. They fall into four uses:

| Use | Declarations (examples) |
| --- | --- |
| Fill with text on it | `.btn` (primary button), `.raised`, `.seg-ind` (with `.seg button.on{color:var(--on-signal)}`), `.tag.on`, `.check[aria-checked=true]`, `.cal button.on`, `.pin.on`, `.sf .transport[aria-pressed=true]`, `.sf .cbar .send`, `.mg-like[aria-pressed=true]` |
| Fill without text | `.switch[aria-checked=true]`, slider thumb, `.rail a.on::before`, `.ag-prog i`, `.bars i.hot`, `.scrub-b i.on`, `.dt-rz.on::after` |
| Line | `html body :focus-visible:focus-visible{outline:2px solid var(--signal)}`, `.input:focus{box-shadow:inset 0 0 0 1.5px var(--signal)}`, `.kcol.ux-over`, `.drop.over`, `.notes div:focus`, `.dt-nm input` |
| Highlight | `--mark`, the "being read" background in the Story Forge script (`sf.css` line 91) |

Story Forge's watching mode (`sf.css` line 64) remaps `--signal` to `--strip-head` over the black strip; this proposal leaves that remap unchanged. Core's only badge-like component is `.tag` (`base.css` line 124: 11px, weight 600, padding 2px 8px, radius 9px, grey `--sel` fill) with `.tag.on` (line 125) in the accent.

## Earlier rounds

- **Round 1** (commit `734a881`, screenshots `/tmp/theme-accent-proposals/`): eight-hue, peak-chroma and swatch-derived accents, plus a wash on the page ground. Rejected as too vivid and foreign to the themes. The wash stays withdrawn: UI rule 2 keeps the base neutral.
- **Round 2** (commit `0a916fa`, screenshots `/tmp/theme-accent-proposals-2/`): accents placed on Tailwind palette ramps after shadcn/ui. Rejected as unchanged: every variant defaulted to a mid violet and none used the themes' own colours. The shadcn and Tailwind values stay in `core/proposals/0020-accents/reference.json` as background; nothing reads them.
- **Round 3** (commit `a4e5573`, screenshots `/tmp/theme-accent-proposals-3/`): the themes' category colours `c1`, `c3`, `c4`, `c5` as equal accents (variant A, recommended) and the swatch gradient as a filled accent (variant B), each colour changed in lightness only. The owner's annotations above reject the structure: four equal category accents gave no single theme colour, the colourful part belonged in badges, and Prism's apricot darkened to `#ba7536` read as muddy yellow.

## Round-4 requirements

These restate the owner's round-3 annotations as operative requirements; each serves the purpose as stated.

- **R1 One default accent, painted by the Volume card.** Each theme's default accent is a colour its Volume card itself shows, so the primary button, switch, progress and focus ring look cut from the card (the accent belongs to the theme).
- **R2 A row of coloured badges from the swatch.** Category badges take their fills from the swatch gradient at evenly spaced points, so the theme's colourful signature appears as categories, not as the accent (the theme reads as coloured).
- **R3 Selectable accents remain.** Besides the default, the picker offers every other colour the theme's own colours give that is visibly a different hue, with one id per hue family shared by the pair (the person can choose).
- **R4 No brown anywhere.** No accent, link colour or badge is brown, ochre, caramel or muddy yellow; a warm colour that could pass the checks only by darkening into brown is not offered (the accent must look like it belongs to the theme).

## Checks every offered value passes

`core/proposals/0020-accents/build.py` runs every check; every number below is data in `variants.json`. `--check` fails if an offered accent or badge misses one.

1. **Text on the accent reaches 4.5:1.** The 3:1 large-text threshold is not used for labels.
2. **The accent as a fill reaches 3:1 against ground, app, card, sunk and raise** (a switch, checkbox, indicator or progress state is visible on every surface).
3. **signal-ink reaches 4.5:1 against app and card.** It is the accent moved by the smallest OKLCH lightness change that passes.
4. **The theme's ink on `--mark` reaches 7:1.** `--mark` is the accent mixed into the app surface at 20%, the proportion production marks use.
5. **No cobalt on black** (UI rule 1; decision 0001): on Aurora, nothing in hue 245–275 is darker than L 0.62.
6. **No brown (R4).** A colour with OKLCH hue 40–110° and chroma ≥ 0.03 is brown when L < 0.70. The bound is set by the themes' own colours: the darkest clean warm colour they carry is Prism `c3` `#e0985a` (L 0.739), and the colour the owner called shit-yellow, `#ba7536`, is at L 0.624. A yellow or orange darker than this loses its brightness and reads as brown. The check applies to accent fills, signal-ink, badge fills and badge text.
7. **Visibly different hue (R3).** An option's hue lies at least 30° from every option offered before it in the same theme, its chroma is at least 0.08 (below that a colour reads as grey), and one id's Prism and Aurora values lie within 30° of each other. 30° is also the collision band below, so one number marks one hue family throughout.
8. **Status colours.** An accent within 30° of the error colour `bad` is not offered: a primary action in the error colour reads as a destructive one. An accent within 30° of the success colour `good` is reported, not excluded: "current" and "done" have the same polarity, and status is also always spelled out in text ("Live", "完成").
9. **Grey `--sel` still means selected** (UI rule 6), and no surface token changes (UI rule 2).

## R1: the default accent from the Volume card

**Method.** `build.py` renders the Volume card from its `vol` token at the size it has on the proposal page (280 × 256), compositing the pools over the base in sRGB as browsers do, and measures each colour's chroma share. The colour with the largest share is the card's dominant colour. The default accent lies on a fade the card paints: from the dominant colour toward its fade partner (the base, if the dominant colour is a pool; otherwise the pool that gives `vol-ink` the most contrast). It is the point of that fade nearest the dominant colour at which the card's own text colour `vol-ink` reaches 4.5:1 and checks 2, 5 and 6 pass. The accent is therefore a colour painted on the card, and it carries the card's text colour.

The model is verified against the browser: Chromium 156.0.8078.4 rendering the same `vol` backgrounds at 280 × 256 gives a mean card colour of OKLCH 0.672 / 0.086 / 268 for Prism and 0.349 / 0.050 / 283 for Aurora; `build.py` computes the same values to three decimals.

**Prism.** Chroma share: base `#7c8fc9` 60%, deep pool `#3b3f9e` 25%, `#a4c3e2` 12%, `#c6e6f5` 3%. The dominant colour is the base `#7c8fc9` (OKLCH 0.658 / 0.090 / 270), the periwinkle that fills most of the card. It fails as an accent: white text on it reaches 3.17:1 and as a fill 2.59:1. Its fade partner is the deep pool `#3b3f9e` (white on it 8.78:1). Walking the card's own fade from the base toward the deep pool, the first point that passes is 36.1% of the way: `#6572b9` (OKLCH 0.573 / 0.110 / 275), white text 4.51:1, fill 3.68:1. That colour appears on the card where the deep pool's opacity is 0.361, in the lower left. signal-ink `#606cb3` (ΔL −0.019), 4.53:1; `--mark` `#e0e3f1`, ink on it 14.26:1.

**Aurora.** Chroma share: violet pool `#7a4dff` 38%, sky pool `#5ac8ff` 27%, pink pool `#ff7ab8` 18%, base `#15151c` 17%. The dominant colour is the violet `#7a4dff` (OKLCH 0.577 / 0.247 / 288). It passes as it is: white text 4.85:1, fill 3.27:1 against the lightest surface `raise` `#222227`. The default is `#7a4dff` unchanged (fade point 0). signal-ink `#8668ff` (ΔL +0.048), 4.54:1; `--mark` `#261d43`, ink on it 14.15:1.

Both defaults carry the white text the Volume card itself carries. They are a pair in the sense of UI rule 1 (hue 275 and 288, 13° apart).

## R3: the selectable accents

The candidates are every hue family the theme's own colours give, one shared id each, listed in `variants.json`. A candidate is fitted as in round 3: the theme colour moves in OKLCH lightness only, by the least amount that lets one of the theme's text colours (`on-c`, `ink`, `vol-ink`) reach 4.5:1 and the fill reach 3:1. It is offered only if it passes every check in both themes.

**Offered:**

| Option | Theme | source | theme colour → accent | text | on | fill | signal-ink | flag |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 长春花蓝 Periwinkle `volume` (default) | Prism | Volume fade | `#7c8fc9` → `#6572b9` (36.1% toward `#3b3f9e`) | `vol-ink` #fff | 4.51 | 3.68 | `#606cb3` 4.53 | |
| 紫 Violet `volume` (default) | Aurora | Volume pool | `#7a4dff` (unchanged) | `vol-ink` #fff | 4.85 | 3.27 | `#8668ff` 4.54 | |
| 薄荷 Mint `mint` | Prism | `c4` | `#4fb892` → `#259672` (ΔL −0.107) | `ink` #14151a | 4.93 | 3.02 | `#00815f` 4.51 | near success colour |
| 薄荷 Mint `mint` | Aurora | `c4` | `#4fd6b0` (unchanged) | `on-c` #0b0b0d | 10.84 | 8.73 | `#4fd6b0` 9.66 | equals success colour |

Prism's mint darkens because a pale green on a white page cannot show a switch state at 3:1; at L 0.602 it is a deep jade, outside the brown hue band.

**Not offered**, each with the check that stopped it (values from `values.md`):

| Candidate | Theme | check | detail |
| --- | --- | --- | --- |
| 冰蓝 / 天蓝 `sky` (Prism Volume `#c6e6f5`, Aurora Volume `#5ac8ff`) | Prism | 7, grey | fitted `#6c8997`, chroma 0.039 < 0.08; Prism has no sky colour with chroma (its Volume ice blues are 0.039 and 0.055) |
| 杏 `apricot` (`c3`) | Prism | 6, brown | fitted `#ba7536` (L 0.624, h 60), signal-ink `#a4611e` (L 0.557); clean in Aurora (`#ffab5e`), but R4 drops a shared id that is brown in either theme |
| 玫瑰 / 粉 `rose` (`c2`) | both | 8, error | Prism `#c6668e` 16° from `bad` `#d9536f`; Aurora `#f06fb0` is `bad` |
| 靛蓝 / 淡紫 `indigo` (`c1`) | both | 7, hue | Prism `#5a6ed7` 2° from the default `#6572b9`; Aurora `#8b7bff` 2° from `#7a4dff` |
| 兰紫 `orchid` (swatch at 25%) | Aurora | 7, hue | `#bc64dc` 29° from the default `#7a4dff` (Prism's `#9a73bc` passes) |

The picker therefore offers two accents. The themes' own colours give no third hue family that is clean, distinct from the default and not the error colour in both themes: Prism lacks a saturated sky, and its apricot is brown once it is dark enough to show a state. More options would need colours from outside the themes, which the round-3 direction rules out.

## R2: the badge row

**Sampling.** Six badges take their fills from the swatch at t = 0, 0.2, 0.4, 0.6, 0.8 and 1, interpolated in gamma-encoded sRGB. That is the space in which browsers draw a gradient of hex stops, so each badge has exactly the colour of the swatch strip at its marker; OKLCH sampling would give colours the strip does not show (for example Aurora's 80% point would be `#a9adff` instead of the strip's `#9ca9e3`). The page draws the swatch as a left-to-right strip with the six points marked.

**Style: solid.** The fill is the sampled colour, and one of the theme's text colours, the same for the whole row, is chosen as for a gradient: the one needing the smallest largest lightness change. The soft style (fill mixed into the card at 16%, text the sample darkened or lightened until it reads on that tint) was computed and not used. On Prism every soft text would darken by 0.07–0.21, and the apricot badge's text would become `#9b5912`, which fails the brown check. Solid keeps five of six Prism fills and five of six Aurora fills exactly as sampled.

| Theme | label | t | sample → fill | text | contrast | flag |
| --- | --- | --- | --- | --- | --- | --- |
| Prism | 剧情 Story | 0 | `#5b6fd8` → `#6276e0` (ΔL +0.024) | `ink` #14151a | 4.50 | |
| Prism | 角色 Cast | 0.2 | `#8d72c1` | `ink` #14151a | 4.61 | |
| Prism | 场景 Scene | 0.4 | `#c075aa` | `ink` #14151a | 5.53 | |
| Prism | 配乐 Music | 0.6 | `#da7e91` | `ink` #14151a | 6.40 | near error colour |
| Prism | 字幕 Subtitles | 0.8 | `#dd8b76` | `ink` #14151a | 6.97 | near error colour |
| Prism | 特效 Effects | 1 | `#e0985a` (L 0.739, not brown) | `ink` #14151a | 7.65 | |
| Aurora | 剧情 Story | 0 | `#7a4dff` → `#7f5aff` (ΔL +0.022) | `on-c` #0b0b0d | 4.50 | |
| Aurora | 角色 Cast | 0.2 | `#af5fe3` | `on-c` #0b0b0d | 5.21 | |
| Aurora | 场景 Scene | 0.4 | `#e471c6` | `on-c` #0b0b0d | 7.00 | near error colour |
| Aurora | 配乐 Music | 0.6 | `#de8ac6` | `on-c` #0b0b0d | 8.01 | near error colour |
| Aurora | 字幕 Subtitles | 0.8 | `#9ca9e3` | `on-c` #0b0b0d | 8.61 | |
| Aurora | 特效 Effects | 1 | `#5ac8ff` | `on-c` #0b0b0d | 10.43 | |

No sample is brown, so none was dropped. The pink badges near the error colour are kept: a badge is a category with its name on it, the swatch's pink is already a category colour of both themes (`c2`), and the error state is drawn differently (a grey tag with a coloured dot and the word "失败", an input's red line with its message).

**Component.** The badges use core `.tag` geometry and type unchanged (`base.css` line 124); only their colours come from the proposal (`proposal.css` `.tag.p-badge{background:var(--b);color:var(--bt)}`, the values generated into `accents.css`). Decision 0019 (badges and tags) is not in this repository's history and is not relied on.

## R4: what the brown check removed

- The apricot accent option `apricot` (`c3`) in both themes: its Prism value `#ba7536` and link colour `#a4611e` are brown.
- The soft badge style, whose Prism apricot text would be `#9b5912`.
- No badge fill: Prism's warmest sample, `#e0985a`, is at L 0.739.

## How the choice is exposed (adoption)

1. **Data.** Prism and Aurora in `core/tokens/themes.json` gain `accents`: `{"default":"volume","options":[{"id":"volume","from":"vol"},{"id":"mint","source":"c4"}]}` with per-theme names, and `badges`: the swatch sampled at six points. Values are not written by hand: `core/build.py` derives them from the theme's own `vol`, `c4` and `swatch` with the rules above, whose numbers (thresholds, card size, brown band, hue band, collision band) move from `variants.json` into a versioned core data file with a schema.
2. **Derived tokens.** Per option a rule after the theme rules, for example `[data-scheme=prism][data-accent=mint]{--signal:#259672;--on-signal:#14151a;--signal-ink:#00815f;--mark:#d3eae3}`; the theme's own tokens equal its default option. Badge colours become tokens of the two themes (for example `--badge-1` … `--badge-6` with their text colours).
3. **Selection.** `data-accent="<id>"` on `<html>` next to `data-scheme`; an unknown id or a theme without `accents` keeps the theme's default; the handbook stores the id under `localStorage` key `accent`, accepts `#accent=<id>`, passes it to the phone frame, and shows the options as dots after the theme dots only on Prism and Aurora, with one sliding indicator (UI rule 19).
4. **signal-ink** becomes a token of every theme (equal to `signal` in the four themes without accents), and the line declarations listed under "Current state" read it.

## Acceptance criteria for the adoption step

1. `core/tokens/themes.json`: Prism and Aurora carry `accents` and `badges` naming their own colours, not hex values; the other four themes gain only `signal-ink`, equal to their `signal`.
2. `core/build.py` derives the default from the Volume card and the other options and badges as above, writes them into `core/dist/tokens.css` and the option names into `core/dist/dictionary.json`, and fails when an offered value misses any check 1–8. `python3 core/build.py --check` passes, and the derived values equal the tables above.
3. With `data-accent` absent, unknown, or set on Pure, Neon, Paper or Ember, the computed `--signal` equals that theme's default (browser-checked).
4. The handbook picker shows the option dots only on Prism and Aurora, keeps the option across a Prism–Aurora switch, restores it from `localStorage` and `#accent=`, and passes it to the phone frame.
5. `core/rules/UI-RULES.md` rules 1, 2 and 15 and `core/rules/TERMS.md` (Signal; new terms Accent and Badge) state the Volume-derived accent and the swatch badges; the handbook has working samples. Surfaces stay neutral.
6. The line declarations read `--signal-ink`; a keyboard focus ring on Aurora shows `#8668ff`.
7. The badge component is decided with whatever badge decision is then in the repository; its fills and text colours are the derived badge tokens.
8. An input in error shows its message text, so no state is shown by colour alone.
9. The React template renders the same picker and badges through core; `npm run build` passes and `npm run parity` shows no new differences, with both options checked in both themes.
10. `core/VERSION` is raised; `core/proposals/0020-accents/` and `templates/html/proposals/theme-accents.html` are deleted in the same change.

## Evidence

- Comparison page: `templates/html/proposals/theme-accents.html`, served from the repository root, for example `python3 -m http.server 8793 --bind 127.0.0.1` and `http://127.0.0.1:8793/templates/html/proposals/theme-accents.html`. It lists the candidates not offered and why, then shows Prism and Aurora side by side, each with: the Volume card; the accent with the card's fade and the point taken; the swatch strip with the six sample points and the badge row; and the components that read the accent. A picker switches between the two options. The last section shows production directly above the proposal's default.
- Round-4 values: `core/proposals/0020-accents/values.md` and `values.json`, generated by `build.py` from `variants.json` and `core/tokens/themes.json`.
- Round-4 screenshots, 2026-11-13, Playwright Chromium 156.0.8078.4 (`chromium-1248`, decision 0018), 1440×1080, in `/tmp/theme-accent-proposals-4/` (not kept in git): `section-intro.png`, `section-accent.png` (the full section at the default), `accent-volume.png` and `accent-mint.png` (one per option), `closeup-prism-volume.png` and `closeup-aurora-volume.png` (Volume card, accent components and badge row per theme), `section-compare.png`. The page logged no console errors and has no horizontal overflow at 390 wide.
- Earlier rounds: `/tmp/theme-accent-proposals/`, `/tmp/theme-accent-proposals-2/`, `/tmp/theme-accent-proposals-3/`; their full analysis is in this file at commits `734a881`, `0a916fa` and `a4e5573`.
