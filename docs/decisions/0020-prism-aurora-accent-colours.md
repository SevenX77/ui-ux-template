# 0020 A saturated, selectable accent for Prism and Aurora

Purpose: the Prism and Aurora themes read as multicoloured, and a person using a product built on this template can choose that product's accent from a set of highly saturated colours, while every text and state the accent carries stays readable.

Status: open. Missing: the owner's choice of variant, and the owner's ruling on the principle question in "Surface wash" below. Application state: proposal only. The candidate values, the comparison page and its screenshots exist on branch `theme-accent-proposals`; `core/tokens/themes.json`, `core/dist/` and both templates are unchanged.

## Owner record

2026-11-12, relayed by the calling session's brief (the owner's own words were not passed on): the owner asked for several proposal variants of a highly saturated, user-selectable accent for Prism and Aurora, to look at before one is adopted, because both themes currently use a black or white accent that contradicts their character.

## Terms

- **Accent** (主题色): the colour a theme gives to Signal, the small solid colour meaning "this is the current one" (`core/rules/TERMS.md`). In tokens it is `--signal`; the text drawn on it is `--on-signal`.
- **Accent option**: one selectable accent, identified by an id shared by both themes of the pair, for example `violet`. Each theme gives the id its own values.
- **signal-ink**: the shade of the accent used where the accent is itself text or a thin line on a surface (a link, a focus ring, an active input's line). It equals `--signal` whenever `--signal` already reads on the theme's surfaces.
- **Wash**: a faint multicolour gradient laid over a theme's ground (`--ground`), proposed only in variant C.
- **Contrast** is the WCAG 2 contrast ratio. "Text" means 13px body text, so 4.5:1 applies; "non-text" means a state shown by a fill or line, for which WCAG 1.4.11 asks 3:1.

## Current state

`core/tokens/themes.json` line 12 (Prism) and line 17 (Aurora) set the accent to the theme's ink colour:

```text
line 12  prism:  "signal":"#14151a","on-signal":"#fff","sel":"#e6e9f1","mark":"#d9dff8"
line 17  aurora: "signal":"#f3f3f5","on-signal":"#0b0b0d","sel":"#2a2a31","mark":"#2a2442"
```

`core/build.py` turns them into `[data-scheme=prism]{…--signal:#14151a;--on-signal:#fff;…}` in `core/dist/tokens.css`. The two themes' colour lives only in their swatches (`linear-gradient(135deg,#5b6fd8,#d9779f,#e0985a)` and `linear-gradient(135deg,#7a4dff,#ff7ab8,#5ac8ff)`), their Volume gradients and their muted category colours `c1`–`c5`; everything that marks "current" is black in Prism and white in Aurora.

37 lines in `core/styles/` read `var(--signal)` (base.css 11, scenes.css 8, more.css 7, data.css 5, sf.css 6), and further lines read `--on-signal`. They fall into four uses:

| Use | Declarations (examples) |
| --- | --- |
| Fill with text on it | `.btn` (primary button), `.raised`, `.seg-ind` (segmented and tab indicator, with `.seg button.on{color:var(--on-signal)}`), `.tag.on`, `.check[aria-checked=true]`, `.cal button.on`, `.pin.on`, `.sf .transport[aria-pressed=true]`, `.sf .cbar .send`, `.mg-like[aria-pressed=true]` |
| Fill without text | `.switch[aria-checked=true]`, slider thumb, `.rail a.on::before`, `.ag-prog i`, `.bars i.hot`, `.scrub-b i.on`, `.dt-rz.on::after` |
| Line | `html body :focus-visible:focus-visible{outline:2px solid var(--signal)}`, `.input:focus{box-shadow:inset 0 0 0 1.5px var(--signal)}`, `.kcol.ux-over`, `.drop.over`, `.notes div:focus`, `.dt-nm input` |
| Highlight | `--mark`, the "being read" background in the Story Forge script (`sf.css` line 91) |

Story Forge's watching mode (`sf.css` line 64) remaps `--signal` to `--strip-head` (white in both themes) over the black strip; this proposal leaves that remap and `strip-head` unchanged.

## Constraints each variant is checked against

Each constraint states which part of the purpose it serves. `build.py` checks constraints 1–5 for every value; a value that misses one is reported in the tables, not dropped.

1. **Text on the accent reaches 4.5:1** (readable). Checked for every option in both themes.
2. **The accent as a fill reaches 3:1 against ground, app, card, sunk and raise** (a switch, checkbox, indicator or progress state is visible). Variant B does not meet this for seven values; it is reported, not hidden.
3. **The accent as text or line reaches 4.5:1 against app and card** (links and focus lines readable). Where the fill does not, the option carries a separate `signal-ink`.
4. **The theme's ink on `--mark` reaches 7:1** (the script line being read stays comfortable to read).
5. **No cobalt on black** (UI rule 1; decision 0001 decision 2: cobalt on black reads corporate). Operationalised in `variants.json` as: on Aurora, no accent with OKLCH hue 245–275 is darker than lightness 0.62. No option is flagged.
6. **Grey `--sel` still means selected** (UI rule 6); the accent does not replace it. Only Signal and `--mark` change colour, so UI rule 2's "one Signal per region" still limits how much accent appears.
7. **The pair shares option ids** (UI rule 1: the light/dark switch moves within the pair), so switching Prism to Aurora keeps the chosen hue.

One conflict is reported per option rather than excluded: an accent within 30° of OKLCH hue of the theme's error colour `bad` (Prism `#d9536f`, hue 11; Aurora `#f06fb0`, hue 351) makes an input's focus line look like its error line, as the screenshot `spectrum-red.png` shows. The tables mark these options "near bad".

## How the choice is exposed (common to all variants)

1. **Data.** The Prism and Aurora entries in `core/tokens/themes.json` gain an `accents` object; the other four themes have none. Constructed example for variant C's default:

   ```json
   "accents":{"default":"violet","options":[
     {"id":"violet","name":{"zh":"紫","en":"Violet"},
      "tokens":{"signal":"#7f46ff","on-signal":"#ffffff","mark":"#e8deff"}}
   ]}
   ```

   The theme's own `tokens.signal`, `tokens.on-signal` and `tokens.mark` equal its default option's values, so a page without a choice shows the default accent.
2. **Generated CSS.** `core/build.py` writes one rule per option after the theme rules: `[data-scheme=prism][data-accent=violet]{--signal:#7f46ff;--on-signal:#ffffff;--mark:#e8deff}`. Components keep reading `var(--signal)`; no component names an accent.
3. **Selection.** The page sets `data-accent="<id>"` on `<html>` next to `data-scheme`. An unknown id, or a theme without `accents`, matches no rule and leaves the theme's default; the attribute is kept, so switching back to Prism restores the choice.
4. **Persistence.** The handbook stores the id under `localStorage` key `accent` and accepts `#accent=<id>` in the URL, as it already does for `scheme`, `lang` and `device`, and passes it to the phone frame with the scheme. A product stores the id in its own user settings and writes the attribute; the template does not own user data.
5. **Picker.** The handbook top bar shows the options as compact dots after the theme dots, only while the scheme has `accents`, with one sliding indicator (UI rule 19).
6. **Names.** Option names enter the dictionary the way theme names do (`core/build.py` `dictionary()`).
7. **signal-ink**, where the adopted variant needs it, becomes a token of every theme (equal to `signal` in the four themes without accents), and the line declarations in the table above read `var(--signal-ink)` instead of `var(--signal)`.

## Variants

All values are derived by `core/proposals/0020-accents/build.py` from the parameters in `core/proposals/0020-accents/variants.json` and the production surfaces in `core/tokens/themes.json`; the tables below are its `values.md` output at the time of writing. In each table, the columns per theme are: `signal` (fill), `on-signal` (text on the fill) with its contrast, the lowest contrast of the fill against the theme's ground, app, card, sunk and raise surfaces, `signal-ink` (accent as text or line) with its lowest contrast against app and card, and `mark` with the theme's ink on it. Thresholds: on 4.5, fill 3.0, ink 4.5, mark 7.0; a value below its threshold is marked ✗. `near bad` marks an accent within 30° of OKLCH hue of the theme's `bad` colour. Colours are chosen in OKLCH, a colour space in which equal lightness looks equally light across hues; L is lightness (0–1), C is chroma (saturation), h is hue in degrees.

### Variant A: Spectrum (光谱)

Character: the whole colour wheel, eight hues at one lightness per theme, so every option weighs the same and each theme uses one text colour (white on Prism, near-black on Aurora). Method: `equal-lightness`, L 0.54 on Prism and 0.70 on Aurora, chroma as high as sRGB allows up to 0.26. Surfaces unchanged.

| Accent | Theme | signal | OKLCH L C h | on-signal | on | fill | signal-ink | ink | mark | ink on mark | near bad |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 红 Red `red` | prism | `#d00016` | 0.54 0.220 27 | `#ffffff` | 5.69 | 4.64 | `#d00016` | 5.26 | `#f7d1d5` | 13.05 | yes |
| 红 Red `red` | aurora | `#ff645a` | 0.70 0.191 27 | `#0b0b0d` | 6.76 | 5.45 | `#ff645a` | 6.03 | `#4a2525` | 11.97 |  |
| 橙 Orange `orange` | prism | `#ab5200` | 0.54 0.139 52 | `#ffffff` | 5.33 | 4.35 | `#ab5200` | 4.93 | `#f0e0d1` | 14.14 |  |
| 橙 Orange `orange` | aurora | `#f27700` | 0.70 0.180 52 | `#0b0b0d` | 6.94 | 5.59 | `#f27700` | 6.19 | `#47290f` | 11.90 |  |
| 琥珀 Amber `amber` | prism | `#926500` | 0.54 0.113 78 | `#ffffff` | 5.14 | 4.20 | `#926500` | 4.76 | `#ebe3d1` | 14.27 |  |
| 琥珀 Amber `amber` | aurora | `#cf9100` | 0.70 0.146 78 | `#0b0b0d` | 7.21 | 5.81 | `#cf9100` | 6.43 | `#3f300f` | 11.55 |  |
| 绿 Green `green` | prism | `#00853c` | 0.54 0.148 150 | `#ffffff` | 4.75 | 3.88 | `#00833b` | 4.51 | `#d1e9dc` | 14.24 |  |
| 绿 Green `green` | aurora | `#00be58` | 0.70 0.193 150 | `#0b0b0d` | 7.97 | 6.41 | `#00be58` | 7.10 | `#0d3b24` | 11.36 |  |
| 青 Teal `teal` | prism | `#007f7f` | 0.54 0.092 195 | `#ffffff` | 4.84 | 3.95 | `#007d7d` | 4.59 | `#d1e8e8` | 14.25 |  |
| 青 Teal `teal` | aurora | `#00b5b5` | 0.70 0.119 195 | `#0b0b0d` | 7.75 | 6.24 | `#00b5b5` | 6.91 | `#0d383b` | 11.51 |  |
| 蓝 Blue `blue` | prism | `#006cd2` | 0.54 0.178 255 | `#ffffff` | 5.15 | 4.21 | `#006cd2` | 4.77 | `#d1e5f7` | 14.12 |  |
| 蓝 Blue `blue` | aurora | `#53a0ff` | 0.70 0.160 255 | `#0b0b0d` | 7.34 | 5.91 | `#53a0ff` | 6.54 | `#21334c` | 11.54 |  |
| 紫 Violet `violet` | prism | `#7d32f3` | 0.54 0.260 293 | `#ffffff` | 5.80 | 4.73 | `#7d32f3` | 5.36 | `#e8dafd` | 13.78 |  |
| 紫 Violet `violet` | aurora | `#a486ff` | 0.70 0.173 293 | `#0b0b0d` | 6.96 | 5.60 | `#a486ff` | 6.20 | `#342d4c` | 11.66 |  |
| 品红 Magenta `magenta` | prism | `#ba00a4` | 0.54 0.240 335 | `#ffffff` | 5.79 | 4.73 | `#ba00a4` | 5.36 | `#f3d1ef` | 13.18 |  |
| 品红 Magenta `magenta` | aurora | `#f846dc` | 0.70 0.260 335 | `#0b0b0d` | 6.46 | 5.20 | `#f846dc` | 5.76 | `#481e44` | 12.27 | yes |

Trade-offs. Every value meets all four thresholds; only Prism green and teal need a `signal-ink` one step darker (`#00833b`, `#007d7d`). It offers the widest choice. On Prism, white text forces the naturally light hues dark: amber `#926500` and orange `#ab5200` read as ochre and brown rather than saturated (`spectrum-amber.png`). Red on Prism and magenta on Aurora sit near the error colour. Its hues are unrelated to the themes' own swatch and Volume hues, so amber or teal sits beside an indigo-pink Volume.

### Variant B: Electric (电光)

Character: each hue at the highest chroma a screen can show (its sRGB cusp), the same neon value in both themes; the text colour switches between white and near-black per option. Method: `peak-chroma`. Surfaces unchanged.

| Accent | Theme | signal | OKLCH L C h | on-signal | on | fill | signal-ink | ink | mark | ink on mark | near bad |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 红 Red `red` | prism | `#ff003b` | 0.63 0.254 22 | `#0b0b0d` | 4.98 | 3.23 | `#e20033` | 4.54 | `#ffd1dc` | 13.37 | yes |
| 红 Red `red` | aurora | `#ff003b` | 0.63 0.254 22 | `#0b0b0d` | 4.98 | 4.01 | `#ff163f` | 4.54 | `#4a0d1d` | 13.87 |  |
| 橙 Orange `orange` | prism | `#ff6a00` | 0.70 0.201 45 | `#0b0b0d` | 6.85 | 2.34 ✗ | `#be4d00` | 4.57 | `#ffe4d1` | 14.99 |  |
| 橙 Orange `orange` | aurora | `#ff6a00` | 0.70 0.201 45 | `#0b0b0d` | 6.85 | 5.52 | `#ff6a00` | 6.10 | `#4a260f` | 12.03 |  |
| 黄 Yellow `yellow` | prism | `#ffd600` | 0.89 0.182 95 | `#0b0b0d` | 13.92 | 1.15 ✗ | `#856e00` | 4.60 | `#fff8d1` | 17.01 |  |
| 黄 Yellow `yellow` | aurora | `#ffd600` | 0.89 0.182 95 | `#0b0b0d` | 13.92 | 11.21 | `#ffd600` | 12.41 | `#4a400f` | 9.33 |  |
| 绿 Green `green` | prism | `#00ff78` | 0.87 0.241 150 | `#0b0b0d` | 14.58 | 1.10 ✗ | `#00833a` | 4.51 | `#d1ffe7` | 16.64 |  |
| 绿 Green `green` | aurora | `#00ff78` | 0.87 0.241 150 | `#0b0b0d` | 14.58 | 11.74 | `#00ff78` | 13.00 | `#0d4a2c` | 9.32 |  |
| 青 Cyan `cyan` | prism | `#00e4ff` | 0.84 0.146 210 | `#0b0b0d` | 12.68 | 1.27 ✗ | `#007c8b` | 4.57 | `#d1faff` | 16.35 |  |
| 青 Cyan `cyan` | aurora | `#00e4ff` | 0.84 0.146 210 | `#0b0b0d` | 12.68 | 10.21 | `#00e4ff` | 11.30 | `#0d444c` | 9.73 |  |
| 天蓝 Azure `azure` | prism | `#00aeff` | 0.72 0.165 240 | `#0b0b0d` | 7.96 | 2.02 ✗ | `#0076b0` | 4.61 | `#d1f0ff` | 15.30 |  |
| 天蓝 Azure `azure` | aurora | `#00aeff` | 0.72 0.165 240 | `#0b0b0d` | 7.96 | 6.41 | `#00aeff` | 7.09 | `#0d374c` | 11.36 |  |
| 紫 Violet `violet` | prism | `#7a00ff` | 0.52 0.293 292 | `#ffffff` | 6.42 | 5.24 | `#7a00ff` | 5.94 | `#e7d1ff` | 12.99 |  |
| 紫 Violet `violet` | aurora | `#7a00ff` | 0.52 0.293 292 | `#ffffff` | 6.42 | 2.47 ✗ | `#9064ff` | 4.55 | `#2a0d4c` | 15.03 |  |
| 品红 Magenta `magenta` | prism | `#ff00e1` | 0.69 0.304 335 | `#0b0b0d` | 5.94 | 2.70 ✗ | `#cd00b4` | 4.57 | `#ffd1fa` | 13.68 |  |
| 品红 Magenta `magenta` | aurora | `#ff00e1` | 0.69 0.304 335 | `#0b0b0d` | 5.94 | 4.78 | `#ff00e1` | 5.29 | `#4a0d45` | 13.21 | yes |

Trade-offs. It is the most vivid and the most obviously multicoloured, and it glows on Aurora. Seven of sixteen fills fall below 3:1 against their surfaces: on Prism orange, yellow, green, cyan, azure and magenta (yellow `#ffd600` reaches 1.15:1 on the ground), on Aurora violet (2.47:1). There a switch's on state, a checked box, the segmented indicator and the progress bar are hard to see (`electric-yellow.png`). Nine values need a separate `signal-ink`, so the current item's fill and its focus line differ in colour, which breaks the reasoning of UI rule 15, where a core, its link and its detail share one colour so they read as one thing. Text on the accent changes between black and white from option to option. Its loudness works against the established purpose of the UI rules ("cool accents used sparingly") and against the owner's record in decision 0012 that a loud accent, especially on lines, looked ugly.

### Variant C: Iridescent (虹彩)

Character: only the hues the two themes already show in their swatches, Volume and categories — mint (hue 166, from `c4`), sky (233, Aurora swatch), iris (272, Prism swatch and `c1`), violet (290, Aurora swatch), orchid (322, between violet and rose), rose (354, both swatches) and apricot (58, Prism swatch). Jewel tones on Prism, glowing tones on Aurora, at one luminance per theme so every option has the same contrast. Method: `equal-luminance`, WCAG luminance 0.16 on Prism and 0.34 on Aurora, chroma up to 0.30. It also proposes the wash (next section).

| Accent | Theme | signal | OKLCH L C h | on-signal | on | fill | signal-ink | ink | mark | ink on mark | near bad |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 薄荷 Mint `mint` | prism | `#007f5d` | 0.53 0.109 166 | `#ffffff` | 5.01 | 4.09 | `#007f5d` | 4.63 | `#d1e8e2` | 14.20 |  |
| 薄荷 Mint `mint` | aurora | `#00b484` | 0.68 0.142 166 | `#0b0b0d` | 7.36 | 5.93 | `#00b484` | 6.56 | `#0d382f` | 11.67 |  |
| 天青 Sky `sky` | prism | `#0078a3` | 0.54 0.110 232 | `#ffffff` | 4.98 | 4.07 | `#0078a3` | 4.61 | `#d1e7ee` | 14.22 |  |
| 天青 Sky `sky` | aurora | `#00a9e5` | 0.69 0.143 233 | `#0b0b0d` | 7.31 | 5.89 | `#00a9e5` | 6.52 | `#0d3546` | 11.74 |  |
| 鸢尾 Iris `iris` | prism | `#4b5aff` | 0.56 0.241 272 | `#ffffff` | 4.99 | 4.08 | `#4b5aff` | 4.62 | `#dfe1ff` | 14.20 |  |
| 鸢尾 Iris `iris` | aurora | `#7f98ff` | 0.71 0.153 272 | `#0b0b0d` | 7.34 | 5.91 | `#7f98ff` | 6.54 | `#2b314c` | 11.51 |  |
| 紫 Violet `violet` | prism | `#7f46ff` | 0.57 0.254 290 | `#ffffff` | 4.97 | 4.06 | `#7f46ff` | 4.60 | `#e8deff` | 14.17 |  |
| 紫 Violet `violet` | aurora | `#a28eff` | 0.71 0.161 290 | `#0b0b0d` | 7.35 | 5.92 | `#a28eff` | 6.55 | `#342f4c` | 11.44 |  |
| 兰紫 Orchid `orchid` | prism | `#bf00d8` | 0.58 0.276 322 | `#ffffff` | 4.99 | 4.07 | `#bf00d8` | 4.62 | `#f3d1f8` | 13.27 |  |
| 兰紫 Orchid `orchid` | aurora | `#ea65ff` | 0.73 0.242 322 | `#0b0b0d` | 7.31 | 5.88 | `#ea65ff` | 6.51 | `#45254c` | 11.68 | yes |
| 玫红 Rose `rose` | prism | `#d70082` | 0.57 0.237 354 | `#ffffff` | 4.99 | 4.07 | `#d70082` | 4.61 | `#f8d1e9` | 13.27 | yes |
| 玫红 Rose `rose` | aurora | `#ff66ae` | 0.72 0.198 354 | `#0b0b0d` | 7.27 | 5.85 | `#ff66ae` | 6.48 | `#4a2539` | 11.73 | yes |
| 杏 Apricot `apricot` | prism | `#aa5b00` | 0.55 0.132 58 | `#ffffff` | 4.99 | 4.08 | `#aa5b00` | 4.62 | `#f0e1d1` | 14.23 |  |
| 杏 Apricot `apricot` | aurora | `#ee8200` | 0.71 0.170 58 | `#0b0b0d` | 7.33 | 5.90 | `#ee8200` | 6.53 | `#462c0f` | 11.64 |  |

Trade-offs. Every value meets all four thresholds, and no option needs a separate `signal-ink`: the same colour is the fill, the line and the link text. Choice is narrower (seven, with no yellow, red or lime). On Prism, white text makes mint, sky and apricot deep jewel tones rather than bright; on Aurora, iris and violet are luminous (`#7f98ff`, `#a28eff`) rather than deep, because a deep violet on black falls below 3:1 (variant B's `#7a00ff` shows this). Rose (both themes) and orchid (Aurora) sit near the error colour.

## Surface wash

Variant C lays a faint three-colour gradient over the ground, built from each theme's own swatch colours at 12–20% opacity (values in `variants.json`), for example on Prism:

```text
radial-gradient(55% 45% at 0 0,rgba(91,111,216,.16),transparent 70%),
radial-gradient(50% 40% at 100% 0,rgba(217,119,159,.14),transparent 70%),
radial-gradient(60% 45% at 60% 100%,rgba(224,152,90,.12),transparent 72%)
```

Reason: UI rule 2 allows one Signal per region, so the accent alone covers a small area, and a screen with few current items still reads neutral; the wash makes the theme read multicoloured at rest. Cards, panels and every text surface stay neutral, so no contrast value above changes. The comparison page has a switch to turn the wash off.

Principle question for the owner: UI rule 2 says "Keep the base neutral. Only Signal, Volume and Pattern carry colour or material." The wash puts colour on the base. Adopting it means the principle becomes "a coloured theme's identity may also appear as a faint wash on the ground". Whether a theme's multicolour identity may reach the ground, or must stay within Signal, Volume and Pattern, is the owner's principle to set; variant C stands with or without the wash.

## Recommendation

Variant C, Iridescent, with the wash if the owner extends UI rule 2 as stated above. Reasons, each from the purpose:

1. **It makes the themes read multicoloured as one family.** Its hues are the themes' own swatch, Volume and category hues, so the accent, the Volume card and the categories form one iridescent set, matching Aurora's note "iridescent light; the same glass as Prism". With the wash, the theme reads multicoloured even where no accent element is in view.
2. **Every option is saturated within what readability allows, and every option behaves the same.** All 28 checks per theme pass; equal luminance gives every option the same text colour and the same contrast, so a user's choice never changes legibility.
3. **One colour per meaning.** Fill, line and link text are the same colour in every option (no `signal-ink` needed), so the current item, its focus line and its link read as one thing, the reasoning UI rule 15 applies to category colours.

Against A: A offers more hues, and is the choice if the owner values a full colour wheel above the themes' identity; its warm options on Prism read brown, and its hue set does not relate to the themes' own colours. Against B: B's vividness costs visible state on light surfaces for six of eight options and a second colour for lines, and it is the loud accent that decision 0012 records the owner disliking.

The default option is `violet` (hue 290–293) in every variant: it is the option nearest Aurora's leading swatch colour (`#7a4dff`, hue 288) and within about 20° of Prism's (`#5b6fd8`, hue 272), so one default id keeps both themes of the pair close to their own colours.

## Acceptance criteria for the adoption step

The adoption step starts after the owner's choice and implements the common exposure above with the chosen variant.

1. `core/tokens/themes.json`: Prism and Aurora carry `accents` with the chosen values; each theme's `tokens.signal`, `tokens.on-signal` and `tokens.mark` equal its default option. The other four themes are unchanged except for `signal-ink` if criterion 6 applies.
2. `core/build.py` generates the per-option rules into `core/dist/tokens.css` and the option names into `core/dist/dictionary.json`, and fails when an option is below a threshold (4.5 text, 3 fill, 4.5 ink, 7 mark) or in the Aurora cobalt band. The thresholds and the band are data in a versioned file, not literals in code. `python3 core/build.py --check` passes.
3. With `data-accent` absent, unknown, or set on Pure, Neon, Paper or Ember, the computed `--signal` equals that theme's default (browser-checked).
4. The handbook top bar shows the option dots only on Prism and Aurora, slides one indicator (UI rule 19), keeps the option across a Prism–Aurora switch, restores it from `localStorage` key `accent` and from `#accent=`, and passes it to the phone frame.
5. `core/rules/UI-RULES.md` rules 1 and 2 and `core/rules/TERMS.md` (Signal; new term Accent) state the selectable accent; the handbook has its working sample (the scheme section). If the wash is adopted, rule 2 states the owner's extended principle and the wash is a `--wash` token applied to the page ground only.
6. If the chosen variant needs `signal-ink`, every theme defines it and the line declarations listed under "Current state" read it.
7. An input in error shows its message text, so an option marked "near bad" never leaves the error state shown by colour alone (checked in the handbook controls sample with that option selected).
8. The React template renders the same picker through core; `npm run build` passes and `npm run parity` shows no new computed-style, structure or interaction differences, with the default option and one other option checked in both themes.
9. `core/VERSION` is raised; `core/proposals/0020-accents/` and `templates/html/proposals/theme-accents.html` are deleted in the same change.

## Evidence

- Comparison page: `templates/html/proposals/theme-accents.html`, served from the repository root, for example `python3 -m http.server 8793 --bind 127.0.0.1` and `http://127.0.0.1:8793/templates/html/proposals/theme-accents.html`. It renders the production Prism and Aurora first, then each variant in both themes with a live picker, on core components and core tokens, with the proposed values read from `core/proposals/0020-accents/accents.css` and `values.json`.
- Screenshots, 2026-11-12, Playwright Chromium 156.0.8078.4 (`chromium-1248`, decision 0018), 1440×1080 and 390×844: one per section and one per option in both themes, in `/tmp/theme-accent-proposals/` (not kept in git). The page logged no console errors and has no horizontal overflow at 390 wide.
