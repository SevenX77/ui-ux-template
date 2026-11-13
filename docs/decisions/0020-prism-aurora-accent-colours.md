# 0020 A selectable accent for Prism and Aurora

Purpose: the Prism and Aurora themes read as coloured themes in the character they already have, and a person using a product built on this template can choose that product's accent from a set of colours, while every text and state the accent carries stays readable.

Status: open. Missing: the owner's choice of variant. Application state: proposal only, round 2. The candidate values, the comparison page and its screenshots exist on branch `theme-accent-proposals`; `core/tokens/themes.json`, `core/dist/` and both templates are unchanged.

## Owner record

Both entries were relayed by the calling session's briefs; the owner's own words were not passed on, so they are paraphrases.

- 2026-11-12: the owner asked for several variants of a saturated, user-selectable accent for Prism and Aurora, because both themes use a black or white accent that contradicts their character.
- 2026-11-13, after seeing the round-1 screenshots: the colours are far too vivid ("过于艳丽", gloss: "too gaudy") and do not match the original themes; take shadcn/ui as the reference for the feel of the colours. The calling session read this as: calm, slightly muted product-UI colours, a neutral base carrying the page, and the accent used sparingly as a confident but not loud colour. All three round-1 variants are rejected in their round-1 form.

## Terms

- **Accent** (主题色): the colour a theme gives to Signal, the small solid colour meaning "this is the current one" (`core/rules/TERMS.md`). In tokens it is `--signal`; the text drawn on it is `--on-signal`.
- **Accent option**: one selectable accent, identified by an id shared by both themes of the pair, for example `violet`. Each theme gives the id its own values.
- **signal-ink**: the shade of the accent used where the accent is itself text or a thin line on a surface (a link, a focus ring, an active input's line). It equals `--signal` whenever `--signal` already reads on the theme's surfaces.
- **Tailwind palette, step**: Tailwind CSS's default colour palette has 22 hue families (blue, violet, …), each with eleven steps from 50 (lightest) to 950 (darkest). shadcn/ui's colour themes are named steps of this palette, for example `violet-600`.
- **OKLCH**: a colour space in which equal lightness looks equally light across hues. L is lightness (0–1), C is chroma, the strength of colour (0 is grey; Tailwind's strongest steps reach about 0.29), h is hue in degrees.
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

## Round 1 and why it was rejected

Round 1 (commit `734a881`, screenshots in `/tmp/theme-accent-proposals/`) proposed three variants: Spectrum (eight hues around the colour wheel at one OKLCH lightness, Prism L 0.54 with white text, Aurora L 0.70 with black text), Electric (each hue at its sRGB peak chroma, up to C 0.30) and Iridescent (seven hues from the themes' swatches at one luminance, plus a three-colour wash on the page ground). The owner rejected all three as too vivid and foreign to the original themes. The analysis of the shadcn reference below locates what made them so: on Aurora, Spectrum and Iridescent used luminous colours (L 0.68–0.73) with black text, which glow on black, and Electric reused its peak-chroma values (L up to 0.89); Electric used peak chroma and neon hues (yellow, spring green, cyan); Electric and Iridescent offered hot magenta and orchid; the wash tinted the base; and `--mark` took 18–24% of the accent.

**The wash is withdrawn.** The owner's direction is to stay with the original themes, and UI rule 2 keeps the base neutral ("Only Signal, Volume and Pattern carry colour or material"). shadcn also keeps every surface neutral. No round-2 variant changes a surface token, so the principle question round 1 raised about rule 2 no longer arises.

## Reference: shadcn/ui's theme colours

Retrieved 2026-11-13, read-only:

- `https://ui.shadcn.com/themes` now redirects to `https://ui.shadcn.com/create`. Its colour themes are the `.theme-<name>` rules of the page's stylesheet `https://ui.shadcn.com/_next/static/immutable/chunks/3jrb0dof7ejty.css`, read in headless Chromium; each rule names Tailwind palette variables, and the sheet serves those variables as hex (with `lab()` values for wide-gamut screens).
- `https://ui.shadcn.com/docs/theming` gives the default neutral theme in `oklch()`.
- `https://tailwindcss.com/docs/colors` (Tailwind CSS v4.3) gives every palette step in `oklch()`. `https://ui.shadcn.com/colors` loads its values in the browser; its fetched text held no values.

All of these values are stored verbatim in `core/proposals/0020-accents/reference.json`. The theme rules, with the Tailwind value of each primary and the hex the shadcn stylesheet serves:

| Theme | Light primary | Light text | Light ring | Dark primary | Dark text | Dark ring |
| --- | --- | --- | --- | --- | --- | --- |
| blue | `blue-700` oklch(48.8% 0.243 264.376) `#1447e6` | `blue-50` `#eff6ff` | neutral | `blue-700` oklch(48.8% 0.243 264.376) `#1447e6` | `blue-50` `#eff6ff` | neutral |
| teal | `teal-600` oklch(60% 0.118 184.704) `#009588` | `teal-50` `#f0fdfa` | neutral | `teal-500` oklch(70.4% 0.14 182.503) `#00baa7` | `teal-50` `#f0fdfa` | neutral |
| green | `lime-600` oklch(64.8% 0.2 131.684) `#62a400` | `lime-50` `#f7fee7` | `lime-400` | `lime-600` oklch(64.8% 0.2 131.684) `#62a400` | `lime-50` `#f7fee7` | `lime-900` |
| amber | `amber-600` oklch(66.6% 0.179 58.318) `#dd7400` | `amber-50` `#fffbeb` | `amber-400` | `amber-500` oklch(76.9% 0.188 70.08) `#f99c00` | `amber-50` `#fffbeb` | `amber-900` |
| orange | `orange-600` oklch(64.6% 0.222 41.116) `#f05100` | `orange-50` `#fff7ed` | `orange-400` | `orange-500` oklch(70.5% 0.213 47.604) `#fe6e00` | `orange-50` `#fff7ed` | `orange-900` |
| rose | `rose-600` oklch(58.6% 0.253 17.585) `#e70044` | `rose-50` `#fff1f2` | `rose-400` | `rose-500` oklch(64.5% 0.246 16.439) `#ff2357` | `rose-50` `#fff1f2` | `rose-900` |
| red | `red-600` oklch(57.7% 0.245 27.325) `#e40014` | `red-50` `#fef2f2` | `red-400` | `red-500` oklch(63.7% 0.237 25.331) `#fb2c36` | `red-50` `#fef2f2` | `red-900` |
| purple | `purple-600` oklch(55.8% 0.288 302.321) `#9810fa` | `purple-50` `#faf5ff` | `purple-400` | `purple-500` oklch(62.7% 0.265 303.9) `#ac4bff` | `purple-50` `#faf5ff` | `purple-900` |
| violet | `violet-600` oklch(54.1% 0.281 293.009) `#7f22fe` | `violet-50` `#f5f3ff` | `violet-400` | `violet-500` oklch(60.6% 0.25 292.717) `#8d54ff` | `violet-50` `#f5f3ff` | `violet-900` |
| yellow | `yellow-400` oklch(85.2% 0.199 91.936) `#fac800` | `yellow-900` `#733e0a` | `yellow-400` | `yellow-500` oklch(79.5% 0.184 86.047) `#edb200` | `yellow-900` `#733e0a` | `yellow-900` |

The neutral base the themes sit on (`:root` / `.dark` of the same stylesheet): background `#fff` / `#0a0a0a`, card `#fff` / `#171717`, accent (the hover and selected-row background) `#f5f5f5` / `#404040`, selection `#000` / `#e5e5e5`, ring `#a1a1a1` / `#737373`. All have chroma 0.

### What makes the shadcn feel

1. **Only the primary and the ring carry hue.** Surfaces, hover and selected-row backgrounds and text selection are neutral. The accent is the one coloured note on a grey page.
2. **Light: a mid-tone step with near-white text of the same hue.** Eight of ten themes use step 600 (blue uses 700, yellow uses 400 with dark text): OKLCH L 0.49–0.67, C 0.12 (teal) to 0.29 (purple). The text is the palette's step 50, for example `violet-50` `#f5f3ff` on `violet-600` `#7f22fe`.
3. **Dark: one step lighter, same text.** Seven of ten themes move from step 600 to 500; blue and green keep their step, and yellow goes from 400 to 500. Dark primaries span L 0.49–0.80. Because the text stays step 50, its contrast falls: on our Aurora values it is 2.07:1 (amber) to 3.95:1 (violet); only blue (6.28:1) and yellow (4.53:1, dark text) reach 4.5:1. The dark primary is still a mid-tone, not a pale glow.
4. **The ring is a softer shade:** step 400 in light, step 900 in dark; blue and teal leave the neutral ring.
5. **The hue list is the familiar product set:** blue, teal, green (Tailwind lime), amber, orange, rose, red, purple, violet, yellow. No magenta, no neon cyan, no spring green.

Comparison with round 1: shadcn's light primaries are as chromatic as round-1 Spectrum's Prism values (`violet-600` L 0.541 C 0.281; Spectrum violet L 0.54 C 0.26). shadcn's calm therefore comes from points 1, 3 and 5 (neutral surroundings, a mid-tone in dark, no neon hues), not from low chroma on a light page. A variant that only copies shadcn's chroma brings back round-1's Prism intensity, which the owner rejected; this is why variant C lowers chroma as well.

shadcn's own values on Prism and Aurora fail the checks below in many places, mostly text contrast (table "shadcn as shipped" at the end of the variants). Every round-2 variant therefore keeps shadcn's palette and placement idea but moves each accent along its Tailwind palette until all checks pass.


## Constraints each variant is checked against

Each constraint states which part of the purpose it serves. `build.py` checks constraints 1–5 for every value and reports a miss in the tables.

1. **Text on the accent reaches 4.5:1** (readable).
2. **The accent as a fill reaches 3:1 against ground, app, card, sunk and raise** (a switch, checkbox, indicator or progress state is visible).
3. **The accent as link text or focus line reaches 4.5:1 against app and card.** Where the fill does not, the option carries a lighter or darker `signal-ink` from the same palette.
4. **The theme's ink on `--mark` reaches 7:1** (the script line being read stays comfortable to read).
5. **No cobalt on black** (UI rule 1; decision 0001 decision 2: cobalt on black reads corporate). Operationalised in `variants.json`: on Aurora, no accent with OKLCH hue 245–275 is darker than lightness 0.62. This is why every Aurora "blue" below is a lighter blue with dark text; shadcn's own `blue-700` on Aurora is flagged.
6. **Grey `--sel` still means selected** (UI rule 6); only Signal and `--mark` change, and `--mark` stays a faint tint, so UI rule 2's "one Signal per region" still limits how much accent appears.
7. **The pair shares option ids** (UI rule 1), so switching Prism to Aurora keeps the chosen hue.

One conflict is reported rather than excluded: an accent within 30° of OKLCH hue of the theme's error colour `bad` (Prism `#d9536f`, hue 11; Aurora `#f06fb0`, hue 351) makes an input's focus line look like its error line. The tables mark these "near bad".

## How an accent is placed on its palette (all round-2 variants)

Each option names a Tailwind palette. The palette's eleven steps form a ramp of OKLCH lightness, chroma and hue; a point between two steps is interpolated linearly in lightness. A variant may scale the ramp's chroma. On each theme the accent is the **lightest point of the ramp** that carries the palette's step-50 text at 4.6:1 (4.5 plus a 0.1 margin), reaches 3:1 as a fill and is not cobalt; on Prism that point must also read as link text, so there `signal-ink` equals `signal`. On Aurora, if no point carries light text, the accent is the darkest point that carries the palette's step-950 text, and `signal-ink` is the darkest point at or above the accent that reads as text. `--mark` is the ramp point at L 0.94 on Prism and L 0.30 on Aurora, with chroma × 0.6 and × 0.5 of the variant's.

This keeps shadcn's idea (a mid-tone of the palette with near-white text of its own hue in both themes, a separate lighter shade for text in dark, neutral surroundings) and places each colour exactly where the checks allow instead of on a fixed step.

Worked example, violet in variant A (Tailwind chroma). The ramp's steps 500 and 600 are `oklch(60.6% 0.25 292.717)` and `oklch(54.1% 0.281 293.009)`. Scanning down from L 0.95, the first point where `violet-50` text reaches 4.6:1 is L 0.57, colour `#853eff`: text 4.64:1, fill 4.15:1 on Prism's darkest surface, link text 4.70:1. On Aurora the same point qualifies (fill 3.11:1 against `raise`), so the button is the same `#853eff`, but as link text on Aurora's card it reaches only 3.45:1, so `signal-ink` moves up the ramp to `#9262ff` (4.52:1). For comparison, shadcn ships `#7f22fe` (step 600, text 5.37:1) on light and `#8d54ff` (step 500, text 3.95:1) on dark.

Worked example, blue on Aurora. Every blue point that carries light text has L below 0.62 in hue 260–264, which is cobalt on black, so the accent falls back to dark text: `#408fff` (L 0.66) with `blue-950` `#162456` text, 4.64:1.

## How the choice is exposed (common to all variants)

1. **Data.** The Prism and Aurora entries in `core/tokens/themes.json` gain an `accents` object; the other four themes have none. Constructed example for variant C's default:

   ```json
   "accents":{"default":"violet","options":[
     {"id":"violet","name":{"zh":"紫","en":"Violet"},
      "tokens":{"signal":"#7c55d7","on-signal":"#f5f3fc","signal-ink":"#7c55d7","mark":"#ebeaf3"}}
   ]}
   ```

   (Aurora's violet option: `"signal":"#7c55d7","on-signal":"#f5f3fc","signal-ink":"#8c6ee1","mark":"#2e2946"`.) The theme's own `tokens.signal`, `tokens.on-signal`, `tokens.signal-ink` and `tokens.mark` equal its default option's values, so a page without a choice shows the default accent.
2. **Generated CSS.** `core/build.py` writes one rule per option after the theme rules: `[data-scheme=prism][data-accent=violet]{--signal:#7c55d7;--on-signal:#f5f3fc;--signal-ink:#7c55d7;--mark:#ebeaf3}`. Components keep reading the tokens; no component names an accent.
3. **Selection.** The page sets `data-accent="<id>"` on `<html>` next to `data-scheme`. An unknown id, or a theme without `accents`, matches no rule and leaves the theme's default; the attribute is kept, so switching back to Prism restores the choice.
4. **Persistence.** The handbook stores the id under `localStorage` key `accent` and accepts `#accent=<id>` in the URL, as it already does for `scheme`, `lang` and `device`, and passes it to the phone frame with the scheme. A product stores the id in its own user settings and writes the attribute.
5. **Picker.** The handbook top bar shows the options as compact dots after the theme dots, only while the scheme has `accents`, with one sliding indicator (UI rule 19).
6. **Names.** Option names enter the dictionary the way theme names do (`core/build.py` `dictionary()`).
7. **signal-ink** is needed by every round-2 variant on Aurora. It becomes a token of every theme (equal to `signal` in the four themes without accents), and the line declarations listed under "Current state" read `var(--signal-ink)` instead of `var(--signal)`.

## Variants

All values are derived by `core/proposals/0020-accents/build.py` from `variants.json`, `reference.json` and the production surfaces in `core/tokens/themes.json`; the tables are its `values.md` output at the time of writing. Columns per theme: `signal` with its OKLCH L, C and h; `on-signal` and its contrast; the fill's lowest contrast against ground, app, card, sunk and raise; `signal-ink` and its lowest contrast against app and card; `mark` and the theme's ink on it. Thresholds: on 4.5, fill 3.0, ink 4.5, mark 7.0; a miss is marked ✗.

### Variant A: shadcn steps (shadcn 色阶)

shadcn's own hue list without red (shadcn's and our error colour) and yellow (it only carries dark text, and amber covers the family): blue, teal, green (Tailwind lime, as shadcn uses), amber, orange, rose, purple, violet. Tailwind's own chroma.

| Accent | Theme | signal | OKLCH L C h | on-signal | on | fill | signal-ink | ink | mark | ink on mark | near bad |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 蓝 Blue `blue` (blue) | prism | `#1761fd` | 0.56 0.242 263 | `#eff6ff` | 4.63 | 4.12 | `#1761fd` | 4.67 | `#e4ecf7` | 15.31 |  |
| 蓝 Blue `blue` (blue) | aurora | `#408fff` | 0.66 0.184 258 | `#162456` | 4.64 | 4.97 | `#408fff` | 5.50 | `#232d47` | 12.32 |  |
| 青 Teal `teal` (teal) | prism | `#007f76` | 0.54 0.094 186 | `#f0fdfa` | 4.69 | 3.99 | `#007f76` | 4.52 | `#d0f4ec` | 15.48 |  |
| 青 Teal `teal` (teal) | aurora | `#008077` | 0.54 0.095 186 | `#f0fdfa` | 4.62 | 3.28 | `#009286` | 4.55 | `#1f3231` | 12.16 |  |
| 绿 Green `green` (lime) | prism | `#4d7e00` | 0.54 0.148 131 | `#f7fee7` | 4.72 | 3.99 | `#4d7e00` | 4.52 | `#e0f4be` | 15.50 |  |
| 绿 Green `green` (lime) | aurora | `#4d8000` | 0.54 0.150 132 | `#f7fee7` | 4.61 | 3.32 | `#579000` | 4.50 | `#27321d` | 12.15 |  |
| 琥珀 Amber `amber` (amber) | prism | `#b85400` | 0.56 0.150 49 | `#fffbeb` | 4.70 | 3.98 | `#b85400` | 4.51 | `#f6ecc1` | 15.35 |  |
| 琥珀 Amber `amber` (amber) | aurora | `#b95500` | 0.57 0.150 50 | `#fffbeb` | 4.64 | 3.29 | `#ca6600` | 4.52 | `#3f271c` | 12.48 |  |
| 橙 Orange `orange` (orange) | prism | `#ca4200` | 0.57 0.182 39 | `#fff7ed` | 4.61 | 4.00 | `#ca4200` | 4.53 | `#f7e9d7` | 15.27 | yes |
| 橙 Orange `orange` (orange) | aurora | `#ca4200` | 0.57 0.182 39 | `#fff7ed` | 4.61 | 3.24 | `#e35100` | 4.54 | `#41261e` | 12.46 |  |
| 玫红 Rose `rose` (rose) | prism | `#dd0042` | 0.57 0.228 18 | `#fff1f2` | 4.60 | 4.13 | `#dd0042` | 4.68 | `#f7e6e8` | 15.14 | yes |
| 玫红 Rose `rose` (rose) | aurora | `#dd0042` | 0.57 0.228 18 | `#fff1f2` | 4.60 | 3.13 | `#fd1753` | 4.53 | `#462026` | 12.68 | yes |
| 紫红 Purple `purple` (purple) | prism | `#9f2afe` | 0.58 0.279 303 | `#faf5ff` | 4.62 | 4.05 | `#9f2afe` | 4.59 | `#efe8f7` | 15.24 |  |
| 紫红 Purple `purple` (purple) | aurora | `#9f2afe` | 0.58 0.279 303 | `#faf5ff` | 4.62 | 3.19 | `#ac52ff` | 4.51 | `#36234d` | 12.60 |  |
| 紫 Violet `violet` (violet) | prism | `#853eff` | 0.57 0.262 293 | `#f5f3ff` | 4.64 | 4.15 | `#853eff` | 4.70 | `#ece9f7` | 15.25 |  |
| 紫 Violet `violet` (violet) | aurora | `#853eff` | 0.57 0.262 293 | `#f5f3ff` | 4.64 | 3.11 | `#9262ff` | 4.52 | `#2f2550` | 12.62 |  |

Trade-offs. All 32 checks per theme pass. It is the closest to shadcn by numbers: on Prism the cool hues sit within one step of shadcn's (`#853eff` against `#7f22fe`), while the warm hues and teal move about one step darker to carry light text (amber `#b85400` against shadcn's `#dd7400`, orange `#ca4200` against `#f05100`). By the same numbers it keeps round-1's intensity on Prism (chroma up to 0.28). Amber and orange end close to each other; orange and rose sit near the error colour.

### Variant B: Native (本色)

The hues of the themes' own swatches and category colours, each mapped to the nearest Tailwind palette, at Tailwind's own chroma:

| Option | Palette | Source in the themes |
| --- | --- | --- |
| `indigo` | indigo | Prism swatch and `c1` `#5b6fd8` (hue 272) |
| `violet` | violet | Aurora swatch `#7a4dff` (hue 288), Prism `c5` `#8f7fd6` |
| `pink` | pink | swatches `#d9779f` and `#ff7ab8` (hue 353–355) |
| `amber` | amber | Prism swatch and `c3` `#e0985a` (hue 60) |
| `emerald` | emerald | `c4` `#4fb892` and `#4fd6b0` (hue 167–171) |
| `sky` | sky | Aurora swatch `#5ac8ff` (hue 233) |
| `blue` | blue | Aurora `c5` `#6fb7ff` (hue 250) |

| Accent | Theme | signal | OKLCH L C h | on-signal | on | fill | signal-ink | ink | mark | ink on mark | near bad |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 靛蓝 Indigo `indigo` (indigo) | prism | `#5a52fd` | 0.56 0.244 277 | `#eef2ff` | 4.63 | 4.22 | `#5a52fd` | 4.79 | `#e7ebf7` | 15.30 |  |
| 靛蓝 Indigo `indigo` (indigo) | aurora | `#5a52fd` | 0.56 0.244 277 | `#eef2ff` | 4.63 | 3.06 | `#6c71ff` | 4.54 | `#292a49` | 12.45 |  |
| 紫 Violet `violet` (violet) | prism | `#853eff` | 0.57 0.262 293 | `#f5f3ff` | 4.64 | 4.15 | `#853eff` | 4.70 | `#ece9f7` | 15.25 |  |
| 紫 Violet `violet` (violet) | aurora | `#853eff` | 0.57 0.262 293 | `#f5f3ff` | 4.64 | 3.11 | `#9262ff` | 4.52 | `#2f2550` | 12.62 |  |
| 粉 Pink `pink` (pink) | prism | `#d9006e` | 0.57 0.231 2 | `#fdf2f8` | 4.61 | 4.11 | `#d9006e` | 4.65 | `#f5e6ef` | 15.15 | yes |
| 粉 Pink `pink` (pink) | aurora | `#d9006e` | 0.57 0.231 2 | `#fdf2f8` | 4.61 | 3.15 | `#f22690` | 4.55 | `#45212b` | 12.59 | yes |
| 杏 Amber `amber` (amber) | prism | `#b85400` | 0.56 0.150 49 | `#fffbeb` | 4.70 | 3.98 | `#b85400` | 4.51 | `#f6ecc1` | 15.35 |  |
| 杏 Amber `amber` (amber) | aurora | `#b95500` | 0.57 0.150 50 | `#fffbeb` | 4.64 | 3.29 | `#ca6600` | 4.52 | `#3f271c` | 12.48 |  |
| 薄荷 Emerald `emerald` (emerald) | prism | `#00815c` | 0.53 0.113 165 | `#ecfdf5` | 4.64 | 3.99 | `#00815c` | 4.52 | `#d6f3e4` | 15.45 |  |
| 薄荷 Emerald `emerald` (emerald) | aurora | `#00815c` | 0.53 0.113 165 | `#ecfdf5` | 4.64 | 3.24 | `#009468` | 4.54 | `#1e332c` | 12.11 |  |
| 天青 Sky `sky` (sky) | prism | `#0076b4` | 0.54 0.130 242 | `#f0f9ff` | 4.63 | 4.03 | `#0076b4` | 4.57 | `#dfeef7` | 15.37 |  |
| 天青 Sky `sky` (sky) | aurora | `#0076b4` | 0.54 0.130 242 | `#f0f9ff` | 4.63 | 3.21 | `#0088cc` | 4.50 | `#1f303e` | 12.22 |  |
| 蓝 Blue `blue` (blue) | prism | `#1761fd` | 0.56 0.242 263 | `#eff6ff` | 4.63 | 4.12 | `#1761fd` | 4.67 | `#e4ecf7` | 15.31 |  |
| 蓝 Blue `blue` (blue) | aurora | `#408fff` | 0.66 0.184 258 | `#162456` | 4.64 | 4.97 | `#408fff` | 5.50 | `#232d47` | 12.32 |  |

Trade-offs. All 28 checks per theme pass. The hues belong to the themes, so the accent agrees with the Volume card and the categories; the intensity is shadcn's (chroma up to 0.26). Pink sits near the error colour in both themes.

### Variant C: Soft native (柔和本色)

Variant B's hues and placement with the ramp's chroma at 70%.

| Accent | Theme | signal | OKLCH L C h | on-signal | on | fill | signal-ink | ink | mark | ink on mark | near bad |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 靛蓝 Indigo `indigo` (indigo) | prism | `#5b60d3` | 0.55 0.174 277 | `#eff2fb` | 4.62 | 4.22 | `#5b60d3` | 4.79 | `#e8ebf4` | 15.30 |  |
| 靛蓝 Indigo `indigo` (indigo) | aurora | `#5b60d3` | 0.55 0.174 277 | `#eff2fb` | 4.62 | 3.06 | `#6e78dd` | 4.50 | `#2a2c41` | 12.34 |  |
| 紫 Violet `violet` (violet) | prism | `#7c55d7` | 0.56 0.190 293 | `#f5f3fc` | 4.62 | 4.14 | `#7c55d7` | 4.70 | `#ebeaf3` | 15.28 |  |
| 紫 Violet `violet` (violet) | aurora | `#7c55d7` | 0.56 0.190 293 | `#f5f3fc` | 4.62 | 3.12 | `#8c6ee1` | 4.53 | `#2e2946` | 12.45 |  |
| 粉 Pink `pink` (pink) | prism | `#bf406e` | 0.56 0.167 2 | `#fbf3f7` | 4.62 | 4.11 | `#bf406e` | 4.66 | `#f2e8ee` | 15.24 | yes |
| 粉 Pink `pink` (pink) | aurora | `#bf406e` | 0.56 0.167 2 | `#fbf3f7` | 4.62 | 3.15 | `#d45389` | 4.51 | `#3f252c` | 12.53 | yes |
| 杏 Amber `amber` (amber) | prism | `#a85d31` | 0.56 0.114 49 | `#fefbef` | 4.74 | 4.01 | `#a85d31` | 4.55 | `#f3ecce` | 15.37 |  |
| 杏 Amber `amber` (amber) | aurora | `#aa5f31` | 0.56 0.115 50 | `#fefbef` | 4.61 | 3.31 | `#bb6e37` | 4.51 | `#3a2922` | 12.47 |  |
| 薄荷 Emerald `emerald` (emerald) | prism | `#327e61` | 0.54 0.089 165 | `#effbf6` | 4.61 | 3.99 | `#327e61` | 4.53 | `#ddf1e6` | 15.45 |  |
| 薄荷 Emerald `emerald` (emerald) | aurora | `#327e61` | 0.54 0.089 165 | `#effbf6` | 4.61 | 3.24 | `#3a916d` | 4.55 | `#23312c` | 12.25 |  |
| 天青 Sky `sky` (sky) | prism | `#3176a6` | 0.54 0.102 242 | `#f2f9fd` | 4.62 | 4.01 | `#3176a6` | 4.55 | `#e3edf3` | 15.34 |  |
| 天青 Sky `sky` (sky) | aurora | `#3176a6` | 0.54 0.102 242 | `#f2f9fd` | 4.62 | 3.22 | `#3888bc` | 4.52 | `#242f39` | 12.30 |  |
| 蓝 Blue `blue` (blue) | prism | `#386ad3` | 0.55 0.171 263 | `#f1f6fc` | 4.63 | 4.11 | `#386ad3` | 4.66 | `#e6ecf3` | 15.33 |  |
| 蓝 Blue `blue` (blue) | aurora | `#5a92e3` | 0.66 0.135 258 | `#1c2749` | 4.64 | 5.02 | `#5a92e3` | 5.55 | `#262d40` | 12.37 |  |

Trade-offs. All 28 checks per theme pass. Chroma is 0.09–0.19, the band of the themes' own category colours (Prism `c1`–`c5` 0.11–0.16, Aurora 0.13–0.19); indigo `#5b60d3` is nearly Prism's own `c1` `#5b6fd8`. The colours read as dusty rather than bright: amber becomes terracotta `#a85d31`, emerald and sky lean slate. Pink sits near the error colour.

### shadcn as shipped (reference, not a candidate)

shadcn's ten colour themes with the exact served values, placed on Prism and Aurora surfaces; `signal-ink` is the primary, as shadcn links use it, and `--mark` is shadcn's neutral accent background.

| Accent | Theme | signal | OKLCH L C h | on-signal | on | fill | signal-ink | ink | mark | ink on mark | near bad |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `blue` | prism | `#1447e6` (blue-700) | 0.49 0.243 264 | `#eff6ff` | 6.28 | 5.58 | `#1447e6` | 6.32 | `#f5f5f5` | 16.72 |  |
| `blue` | aurora | `#1447e6` (blue-700) | 0.49 0.243 264 | `#eff6ff` | 6.28 | 2.32 ✗ | `#1447e6` | 2.57 ✗ | `#404040` | 9.36 |  |
| `teal` | prism | `#009588` (teal-600) | 0.60 0.107 184 | `#f0fdfa` | 3.56 ✗ | 3.03 | `#009588` | 3.44 ✗ | `#f5f5f5` | 16.72 |  |
| `teal` | aurora | `#00baa7` (teal-500) | 0.71 0.127 182 | `#f0fdfa` | 2.35 ✗ | 6.47 | `#00baa7` | 7.16 | `#404040` | 9.36 |  |
| `green` | prism | `#62a400` (lime-600) | 0.65 0.181 132 | `#f7fee7` | 2.97 ✗ | 2.51 ✗ | `#62a400` | 2.85 ✗ | `#f5f5f5` | 16.72 |  |
| `green` | aurora | `#62a400` (lime-600) | 0.65 0.181 132 | `#f7fee7` | 2.97 ✗ | 5.15 | `#62a400` | 5.70 | `#404040` | 9.36 |  |
| `amber` | prism | `#dd7400` (amber-600) | 0.67 0.163 56 | `#fffbeb` | 3.08 ✗ | 2.61 ✗ | `#dd7400` | 2.96 ✗ | `#f5f5f5` | 16.72 |  |
| `amber` | aurora | `#f99c00` (amber-500) | 0.77 0.169 68 | `#fffbeb` | 2.07 ✗ | 7.38 | `#f99c00` | 8.17 | `#404040` | 9.36 |  |
| `orange` | prism | `#f05100` (orange-600) | 0.65 0.207 39 | `#fff7ed` | 3.36 ✗ | 2.91 ✗ | `#f05100` | 3.30 ✗ | `#f5f5f5` | 16.72 | yes |
| `orange` | aurora | `#fe6e00` (orange-500) | 0.70 0.197 46 | `#fff7ed` | 2.66 ✗ | 5.61 | `#fe6e00` | 6.21 | `#404040` | 9.36 |  |
| `rose` | prism | `#e70044` (rose-600) | 0.59 0.236 18 | `#fff1f2` | 4.27 ✗ | 3.83 | `#e70044` | 4.34 ✗ | `#f5f5f5` | 16.72 | yes |
| `rose` | aurora | `#ff2357` (rose-500) | 0.65 0.244 16 | `#fff1f2` | 3.40 ✗ | 4.25 | `#ff2357` | 4.70 | `#404040` | 9.36 | yes |
| `red` | prism | `#e40014` (red-600) | 0.58 0.236 28 | `#fef2f2` | 4.46 ✗ | 3.98 | `#e40014` | 4.51 | `#f5f5f5` | 16.72 | yes |
| `red` | aurora | `#fb2c36` (red-500) | 0.64 0.237 25 | `#fef2f2` | 3.48 ✗ | 4.16 | `#fb2c36` | 4.60 | `#404040` | 9.36 |  |
| `purple` | prism | `#9810fa` (purple-600) | 0.56 0.288 302 | `#faf5ff` | 5.16 | 4.52 | `#9810fa` | 5.13 | `#f5f5f5` | 16.72 |  |
| `purple` | aurora | `#ac4bff` (purple-500) | 0.63 0.253 305 | `#faf5ff` | 3.76 ✗ | 3.92 | `#ac4bff` | 4.34 ✗ | `#404040` | 9.36 |  |
| `violet` | prism | `#7f22fe` (violet-600) | 0.54 0.281 293 | `#f5f3ff` | 5.37 | 4.81 | `#7f22fe` | 5.45 | `#f5f5f5` | 16.72 |  |
| `violet` | aurora | `#8d54ff` (violet-500) | 0.60 0.239 293 | `#f5f3ff` | 3.95 ✗ | 3.65 | `#8d54ff` | 4.04 ✗ | `#404040` | 9.36 |  |
| `yellow` | prism | `#fac800` (yellow-400) | 0.85 0.174 90 | `#733e0a` | 5.50 | 1.29 ✗ | `#fac800` | 1.46 ✗ | `#f5f5f5` | 16.72 |  |
| `yellow` | aurora | `#edb200` (yellow-500) | 0.80 0.163 84 | `#733e0a` | 4.53 | 8.27 | `#edb200` | 9.16 | `#404040` | 9.36 |  |

On Prism six of ten fail text contrast (teal, green, amber, orange, rose, red) and four fail fill contrast (green, amber, orange, yellow); on Aurora eight of ten fail text contrast, and blue is cobalt on black and fails fill contrast.

## Recommendation

Variant C, Soft native. Reasons, each from the purpose:

1. **It is calmer than round 1 where round 1 was too loud.** The owner rejected round 1 as too vivid, and shadcn's light primaries are as chromatic as round 1's Prism values; only lowering chroma makes the result calmer than what was rejected. C's chroma sits in the band of the themes' own category colours, the weight UI rule 15 gives colour in coloured themes ("muted category colours of equal weight"), so the accent reads as part of the theme rather than on top of it.
2. **It keeps the original themes.** Its hues are the themes' own swatch and category hues, and no surface changes.
3. **It keeps shadcn's way of using colour.** A mid-tone accent with near-white text of its own hue in both themes, a lighter shade of the same hue for links on dark, neutral surroundings and a barely tinted highlight.
4. **Every option is readable.** All 28 checks per theme pass.

Against A: it is shadcn by numbers and the familiar shadcn colour list, and it carries round-1's Prism intensity and hues unrelated to the themes. Against B: it is C at shadcn's chroma; if the comparison page shows C as too grey, B is the step back toward shadcn with the same hues. The comparison section (`section-compare.png`) shows shadcn's own violet `#7f22fe` / `#8d54ff` directly above C's violet `#7c55d7`.

The default option is `violet` in every variant: it is the option nearest Aurora's leading swatch colour (`#7a4dff`, hue 288) and Prism's `c5` (`#8f7fd6`, hue 291).

## Acceptance criteria for the adoption step

The adoption step starts after the owner's choice and implements the common exposure above with the chosen variant.

1. `core/tokens/themes.json`: Prism and Aurora carry `accents` with the chosen values; each theme's `tokens.signal`, `tokens.on-signal`, `tokens.signal-ink` and `tokens.mark` equal its default option. The other four themes gain only `signal-ink`, equal to their `signal`.
2. `core/build.py` generates the per-option rules into `core/dist/tokens.css` and the option names into `core/dist/dictionary.json`, and fails when an option is below a threshold (4.5 text, 3 fill, 4.5 ink, 7 mark) or in the Aurora cobalt band. The thresholds and the band are data in a versioned file, not literals in code. `python3 core/build.py --check` passes.
3. With `data-accent` absent, unknown, or set on Pure, Neon, Paper or Ember, the computed `--signal` equals that theme's default (browser-checked).
4. The handbook top bar shows the option dots only on Prism and Aurora, slides one indicator (UI rule 19), keeps the option across a Prism–Aurora switch, restores it from `localStorage` key `accent` and from `#accent=`, and passes it to the phone frame.
5. `core/rules/UI-RULES.md` rules 1 and 2 and `core/rules/TERMS.md` (Signal; new term Accent) state the selectable accent; the handbook has its working sample (the scheme section). Surfaces stay neutral.
6. The line declarations listed under "Current state" read `--signal-ink`, and a focused input and a keyboard focus ring on Aurora show the lighter ink shade.
7. An input in error shows its message text, so an option marked "near bad" never leaves the error state shown by colour alone (checked in the handbook controls sample with that option selected).
8. The React template renders the same picker through core; `npm run build` passes and `npm run parity` shows no new computed-style, structure or interaction differences, with the default option and one other option checked in both themes.
9. `core/VERSION` is raised; `core/proposals/0020-accents/` and `templates/html/proposals/theme-accents.html` are deleted in the same change.

## Evidence

- Comparison page: `templates/html/proposals/theme-accents.html`, served from the repository root, for example `python3 -m http.server 8793 --bind 127.0.0.1` and `http://127.0.0.1:8793/templates/html/proposals/theme-accents.html`. It renders the production Prism and Aurora first, then each variant in both themes with a live picker, then shadcn's own values above the recommended variant, all on core components and core tokens.
- Round-2 screenshots, 2026-11-13, Playwright Chromium 156.0.8078.4 (`chromium-1248`, decision 0018), 1440×1080, in `/tmp/theme-accent-proposals-2/` (not kept in git): `section-intro.png`, `section-shadcn.png`, `section-native.png`, `section-soft.png`, `section-compare.png`, and one per option of each variant in both themes. The page logged no console errors and has no horizontal overflow at 390 wide. Round-1 screenshots stay in `/tmp/theme-accent-proposals/`.
