# 0020 A selectable accent for Prism and Aurora

Purpose: the Prism and Aurora themes read as coloured themes in the character they already have, and a person using a product built on this template can choose that product's accent from a set of colours, while every text and state the accent carries stays readable.

Status: open. Missing: the owner's choice of variant. Application state: proposal only, round 3. The candidate values, the comparison page and its screenshots exist on branch `theme-accent-proposals`; `core/tokens/themes.json`, `core/dist/` and both templates are unchanged.

## Owner record

- 2026-11-12 (relayed as a paraphrase by the calling session's brief): the owner asked for several variants of a saturated, user-selectable accent for Prism and Aurora, because both themes use a black or white accent that contradicts their character.
- 2026-11-13, after the round-1 screenshots (relayed as a paraphrase): the colours are far too vivid ("过于艳丽", gloss: "too gaudy") and do not match the original themes; take shadcn/ui as the reference for the feel of the colours. All three round-1 variants were rejected in their round-1 form.
- 2026-11-13, after the round-2 screenshots, the owner's words: 「没什么改变啊 / 你能不能结合原来这两个主题上面的颜色来设计啊」 (gloss: "Nothing really changed. Can't you design it using the colours that are already on these two themes?"). All three round-2 variants are rejected.

The operative reading of these records is the round-3 principle below; the quotations stay as records.

## Terms

- **Accent** (主题色): the colour a theme gives to Signal, the small solid colour meaning "this is the current one" (`core/rules/TERMS.md`). In tokens it is `--signal`; the text drawn on it is `--on-signal`.
- **Theme colours**: the colours a theme already carries in `core/tokens/themes.json`. For Prism and Aurora these are the **swatch** (the three-stop gradient that represents the theme in the theme picker), the **category colours** `c1`–`c5` (the muted colours UI rule 15 gives categories in coloured themes) and the **Volume colours** (the stops of the theme's Volume card gradient).
- **Accent option**: one selectable accent. Its id is shared by both themes of the pair, and each theme gives it its own value and its own name; for example the option `c1` is Prism's indigo `c1` and Aurora's violet `c1`.
- **signal-ink**: the shade of the accent used where the accent is itself text or a thin line on a surface (a link, a focus ring, an active input's line). It equals `--signal` whenever `--signal` already reads on the theme's surfaces.
- **signal-fill**: the paint of the filled accent surfaces (primary button, selected segment and tag, switch on, checkbox on, slider thumb, progress). It equals `--signal` for a solid accent and holds a gradient only in variant B.
- **OKLCH**: a colour space in which equal lightness looks equally light across hues. L is lightness (0–1), C is chroma, the strength of colour (0 is grey), h is hue in degrees. "Lightness change ΔL" below is a change of L alone, with C and h kept.
- **Contrast** is the WCAG 2 contrast ratio. "Text" means 13px body text, so 4.5:1 applies, including button labels; "non-text" means a state shown by a fill or line, for which WCAG 1.4.11 asks 3:1.

## Current state

`core/tokens/themes.json` line 12 (Prism) and line 17 (Aurora) set the accent to the theme's ink colour:

```text
line 12  prism:  "signal":"#14151a","on-signal":"#fff","sel":"#e6e9f1","mark":"#d9dff8"
line 17  aurora: "signal":"#f3f3f5","on-signal":"#0b0b0d","sel":"#2a2a31","mark":"#2a2442"
```

`core/build.py` turns them into `[data-scheme=prism]{…--signal:#14151a;--on-signal:#fff;…}` in `core/dist/tokens.css`. The two themes' colour lives only in their theme colours:

| | Prism (light) | Aurora (dark) |
| --- | --- | --- |
| Swatch | `linear-gradient(135deg,#5b6fd8,#d9779f,#e0985a)` | `linear-gradient(135deg,#7a4dff,#ff7ab8,#5ac8ff)` |
| Category colours | `c1 #5b6fd8` `c2 #d9779f` `c3 #e0985a` `c4 #4fb892` `c5 #8f7fd6` | `c1 #8b7bff` `c2 #f06fb0` `c3 #ffab5e` `c4 #4fd6b0` `c5 #6fb7ff` |
| Volume colours | `#3b3f9e`, `#c6e6f5`, `#a4c3e2` over `#7c8fc9` | `#7a4dff`, `#ff7ab8`, `#5ac8ff` over `#15151c` |
| Text on category colour `on-c` | `#fff` | `#0b0b0d` |
| Error colour `bad` | `#d9536f` | `#f06fb0` (equal to `c2`) |

Everything that marks "current" is black in Prism and white in Aurora.

37 lines in `core/styles/` read `var(--signal)` (base.css 11, scenes.css 8, more.css 7, data.css 5, sf.css 6), and further lines read `--on-signal`. They fall into four uses:

| Use | Declarations (examples) |
| --- | --- |
| Fill with text on it | `.btn` (primary button), `.raised`, `.seg-ind` (segmented and tab indicator, with `.seg button.on{color:var(--on-signal)}`), `.tag.on`, `.check[aria-checked=true]`, `.cal button.on`, `.pin.on`, `.sf .transport[aria-pressed=true]`, `.sf .cbar .send`, `.mg-like[aria-pressed=true]` |
| Fill without text | `.switch[aria-checked=true]`, slider thumb, `.rail a.on::before`, `.ag-prog i`, `.bars i.hot`, `.scrub-b i.on`, `.dt-rz.on::after` |
| Line | `html body :focus-visible:focus-visible{outline:2px solid var(--signal)}`, `.input:focus{box-shadow:inset 0 0 0 1.5px var(--signal)}`, `.kcol.ux-over`, `.drop.over`, `.notes div:focus`, `.dt-nm input` |
| Highlight | `--mark`, the "being read" background in the Story Forge script (`sf.css` line 91) |

Story Forge's watching mode (`sf.css` line 64) remaps `--signal` to `--strip-head` (white in both themes) over the black strip; this proposal leaves that remap and `strip-head` unchanged.

## Earlier rounds and why they were rejected

**Round 1** (commit `734a881`, screenshots in `/tmp/theme-accent-proposals/`) proposed Spectrum (eight hues around the colour wheel at one OKLCH lightness), Electric (each hue at its sRGB peak chroma) and Iridescent (seven hues from the swatches at one luminance, plus a three-colour wash on the page ground). They were rejected as too vivid and foreign to the themes: luminous colours glowing on Aurora's black, neon hues, and a wash that tinted the neutral base.

**The wash stays withdrawn.** UI rule 2 keeps the base neutral ("Only Signal, Volume and Pattern carry colour or material"); no variant of round 2 or 3 changes a surface token.

**Round 2** (commit `0a916fa`, screenshots in `/tmp/theme-accent-proposals-2/`) took shadcn/ui's colour themes as reference: shadcn uses one mid-tone Tailwind palette step as primary, near-white text of the same hue, and neutral surroundings. Its variants (shadcn steps, Native, Soft native) placed Tailwind hue families on their palette ramps at the lightest point that passed the checks. The values read from shadcn and Tailwind on 2026-11-13 stay in `core/proposals/0020-accents/reference.json` as background; no round-3 variant reads them.

**Why round 2 looked unchanged** (diagnosis by the calling session, confirmed against the round-2 values): every variant defaulted to violet, and every value was re-derived from a Tailwind ramp at one fixed lightness, so all variants rendered as near-identical mid-violet buttons, for example variant C's `#7c55d7` beside shadcn's `#7f22fe`. None of the themes' own colours reached the accent: Prism's indigo `#5b6fd8`, apricot `#e0985a` and mint `#4fb892`, and Aurora's periwinkle `#8b7bff` and sky `#6fb7ff`, appeared nowhere in round 2.

## Round-3 principle

The accent options are the themes' own colours. Each option names a theme colour by its token (`c1`, `c3`, …) or by the swatch, and its value is that colour. A theme colour that fails a check is changed in OKLCH lightness only, by the smallest change that passes; chroma and hue are kept, and no colour passes through a Tailwind ramp, a common lightness or a chroma reduction. Where the text on the fill can be one of the theme's own text colours instead, the text colour is chosen so that the fill moves least. The page shows each original value beside its adjusted value.

Each part serves the purpose: taking the values from the theme makes the accent belong to the theme by construction (the owner's round-3 direction); moving lightness only keeps the colour's identity, its hue and strength, while making it readable; preferring a text-colour change keeps more fills at their original value.

## Checks every option passes

Each check states which part of the purpose it serves. `core/proposals/0020-accents/build.py` checks 1–5 for every value and reports any miss in its tables; all thresholds and bands are data in `variants.json`.

1. **Text on the fill reaches 4.5:1** (a button label is readable). For a gradient, the lowest contrast along the whole gradient counts, sampled at 21 points. The 3:1 large-text threshold is not used for button labels.
2. **The fill reaches 3:1 against ground, app, card, sunk and raise** (a switch, checkbox, indicator or progress state is visible on every surface it sits on).
3. **signal-ink reaches 4.5:1 against app and card** (a link and a focus line are readable). signal-ink is the option's colour (for a gradient, its first stop) moved by the smallest lightness change that passes.
4. **The theme's ink on `--mark` reaches 7:1** (the script line being read stays comfortable to read). `--mark` is the option's colour mixed into the theme's app surface at 20%, the proportion production marks already use for `c1`.
5. **No cobalt on black** (UI rule 1; decision 0001). On Aurora, no accent with OKLCH hue 245–275 may be darker than lightness 0.62.
6. **Grey `--sel` still means selected** (UI rule 6): only Signal and `--mark` change.
7. **The pair shares option ids** (UI rule 1), so switching Prism to Aurora keeps the chosen option.

## How a theme colour is fitted

For each option and theme, `build.py` tries each of the theme's own text colours (`on-c`, then `ink`). For each, it moves each fill colour by the smallest lightness change, in steps of 0.001 and at most 0.45, that passes checks 1, 2 and 5. The text colour whose largest move is smaller wins; a tie goes to `on-c`. A gradient must also pass between its stops, where sRGB mixing can darken it; if it does not, its stops are fitted again against a text threshold raised by 0.05 at a time until the whole gradient passes.

Worked example 1, Prism `c3` apricot `#e0985a` (OKLCH L 0.739, C 0.117, h 60). As a fill it reaches only 1.95:1 against Prism's darkest surface `sunk` `#e6e8ee`, so it must darken whatever text it carries. With Prism's `on-c` `#fff` as text it would have to darken until white reaches 4.5:1; with Prism's `ink` `#14151a` it only has to reach the fill check. The `ink` route wins: L 0.739 → 0.624 (ΔL −0.113), value `#ba7536`, fill 3.01:1, `ink` text on it 4.94:1, C still 0.117. As link text on white `#ba7536` reaches only 3.42:1, so signal-ink moves further, to `#a4611e` (ΔL −0.181), 4.51:1.

Worked example 2, Prism `c1` indigo `#5b6fd8`. White text on it reaches 4.46:1, just below 4.5. Darkening by ΔL −0.002 gives `#5a6ed7` with white text at 4.52:1 and fill 3.69:1; the colour is visibly unchanged. On the card `#f5f6f9` it reaches 4.18:1 as link text, so signal-ink is `#5568d1` (ΔL −0.022), 4.53:1.

Worked example 3, Aurora `c1` violet `#8b7bff`. Aurora's `on-c` `#0b0b0d` on it reaches 5.97:1, the fill reaches 4.81:1 against Aurora's lightest surface `raise` `#222227`, and as link text 5.32:1. Nothing moves. All four Aurora category options pass unchanged in the same way.

Worked example 4, Aurora's swatch as a gradient. Its first stop `#7a4dff` carries `#0b0b0d` at only 4.06:1, so it lightens by ΔL +0.022 to `#7f5aff` (4.50:1). sRGB cannot hold its original chroma at that lightness, so C falls from 0.247 to 0.232, the only chroma change in round 3. The pink `#ff7ab8` and sky `#5ac8ff` stops pass unchanged.

## The error-colour clash

Aurora's `c2` `#f06fb0` is its error colour `bad`, and Prism's `c2` `#d9779f` (hue 355) is 16° from Prism's `bad` `#d9536f` (hue 11). With `c2` as accent, a confirm button and a delete action, or an input's focus line and its error line, would be the same colour.

Decision: **`c2` is offered in neither theme.** Aurora's case is an identity, not a resemblance, so `c2` cannot be an Aurora accent; because the pair shares option ids (check 7), an id offered only in Prism would leave Aurora without a value for it, so it is withdrawn from both. Keeping `c2` with the rule "an error state always shows its message text" was rejected for Aurora: that rule keeps the error readable but cannot stop a pink primary button from reading as a destructive one.

Variant B's default gradient keeps the swatch's pink middle stop, which the build flags "near bad". It is kept because the pink is the centre of each theme's signature gradient and appears only inside filled surfaces: every line and link uses signal-ink, which is the first stop's indigo or violet, so an input's focus line never looks like its error line. Acceptance criterion 8 makes the error message text mandatory as well.

## Why there is no Volume variant

Brief 3 allowed a variant drawn from the Volume colours if it gave a distinctly different character. It does not:

- Prism's Volume colours are one blue family: `#3b3f9e` (h 276), `#7c8fc9` (h 270), `#a4c3e2` (h 249) and `#c6e6f5` (h 228). The deep indigo `#3b3f9e` is `c1`'s hue (h 272) at lower lightness, so as an accent it would read as a darker `c1`; the two light stops reach only 1.07:1 and 1.49:1 as fills and would have to darken into the same blue.
- Aurora's Volume colours are exactly its swatch colours, so an Aurora Volume variant is variant B.

## Variants

All values are derived by `core/proposals/0020-accents/build.py` from `variants.json` and the production values in `core/tokens/themes.json`; the tables below are its `values.md` output. Per theme: the theme colour; the fitted fill and its lightness change (0 = unchanged); the text colour on the fill, named by the theme token it comes from, and its lowest contrast; the fill's lowest contrast against ground, app, card, sunk and raise; signal-ink with its change and lowest contrast against app and card; `mark` and the theme's ink on it. Thresholds: text 4.5, fill 3.0, ink 4.5, mark 7.0. Every value passes; no value is cobalt.

### Variant A: Category colours (分类色), recommended

The theme's own category colours are the selectable accents, as solid fills; Prism and Aurora each use their own value. Options `c1`, `c3`, `c4`, `c5`; the default is `c1`, each theme's first category colour and the first stop of its swatch.

| Option | Theme | theme colour | fitted fill | ΔL | text | on | fill | signal-ink (ΔL) | ink | mark | ink on mark |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 靛蓝 Indigo `c1` | prism | `#5b6fd8` | `#5a6ed7` | -0.002 | `on-c` #fff | 4.52 | 3.69 | `#5568d1` (-0.022) | 4.53 | `#dee2f7` | 14.17 |
| 紫 Violet `c1` | aurora | `#8b7bff` | `#8b7bff` | +0.000 | `on-c` #0b0b0d | 5.97 | 4.81 | `#8b7bff` (+0.000) | 5.32 | `#292643` | 13.05 |
| 杏 Apricot `c3` | prism | `#e0985a` | `#ba7536` | -0.113 | `ink` #14151a | 4.94 | 3.01 | `#a4611e` (-0.181) | 4.51 | `#f9eade` | 15.50 |
| 杏 Apricot `c3` | aurora | `#ffab5e` | `#ffab5e` | +0.000 | `on-c` #0b0b0d | 10.52 | 8.47 | `#ffab5e` (+0.000) | 9.38 | `#413023` | 11.33 |
| 薄荷 Mint `c4` | prism | `#4fb892` | `#259672` | -0.107 | `ink` #14151a | 4.93 | 3.02 | `#00815f` (-0.174) | 4.51 | `#dcf1e9` | 15.45 |
| 薄荷 Mint `c4` | aurora | `#4fd6b0` | `#4fd6b0` | +0.000 | `on-c` #0b0b0d | 10.84 | 8.73 | `#4fd6b0` (+0.000) | 9.66 | `#1d3833` | 11.38 |
| 薰衣草 Lavender `c5` | prism | `#8f7fd6` | `#8979d0` | -0.019 | `ink` #14151a | 4.96 | 3.00 | `#7564b9` (-0.089) | 4.54 | `#e9e5f7` | 14.77 |
| 天蓝 Sky `c5` | aurora | `#6fb7ff` | `#6fb7ff` | +0.000 | `on-c` #0b0b0d | 9.26 | 7.46 | `#6fb7ff` (+0.000) | 8.26 | `#243243` | 11.75 |

Aurora uses all four colours exactly as the theme defines them, with the theme's own dark `on-c` text. Prism keeps `c1` and `c5` almost unchanged; `c3` and `c4` darken by about 0.11 because a pale fill on a white page cannot show a switch or checkbox state at 3:1. They read as a deeper apricot (caramel) and a deeper mint, with their hue and chroma unchanged.

### Variant B: Signature gradient (色卡渐变)

The theme's swatch gradient fills the solid primary surfaces (primary button, selected segment and tag, switch on, checkbox on, slider thumb, progress); lines, focus rings and link text use signal-ink, the solid colour of the gradient's first stop. Every selectable gradient is made only of the theme's own colours. Options `swatch`, `dusk` (`c1`→`c5`), `tide` (`c4`→`c5`), `glow` (`c5`→`c3`); the default is `swatch`, the theme's swatch itself, at the swatch's angle of 135°.

| Option | Theme | theme colour | fitted fill | ΔL | text | on | fill | signal-ink (ΔL) | ink | mark | ink on mark | near bad |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 色卡 Swatch `swatch` | prism | `#5b6fd8` → `#d9779f` → `#e0985a` | `#6378e2` → `#c6668e` → `#ba7536` | +0.028 / -0.055 / -0.113 | `ink` #14151a | 4.52 | 3.01 | `#5568d1` (-0.022) | 4.53 | `#dee2f7` | 14.17 | yes |
| 色卡 Swatch `swatch` | aurora | `#7a4dff` → `#ff7ab8` → `#5ac8ff` | `#7f5aff` → `#ff7ab8` → `#5ac8ff` | +0.022 / +0.000 / +0.000 | `on-c` #0b0b0d | 4.50 | 3.63 | `#8668ff` (+0.048) | 4.54 | `#261d43` | 14.15 | yes |
| 靛蓝到薰衣草 Indigo to lavender `dusk` | prism | `#5b6fd8` → `#8f7fd6` | `#6276e0` → `#8979d0` | +0.024 / -0.019 | `ink` #14151a | 4.50 | 3.00 | `#5568d1` (-0.022) | 4.53 | `#dee2f7` | 14.17 | |
| 紫到天蓝 Violet to sky `dusk` | aurora | `#8b7bff` → `#6fb7ff` | `#8b7bff` → `#6fb7ff` | +0.000 / +0.000 | `on-c` #0b0b0d | 5.97 | 4.81 | `#8b7bff` (+0.000) | 5.32 | `#292643` | 13.05 | |
| 薄荷到薰衣草 Mint to lavender `tide` | prism | `#4fb892` → `#8f7fd6` | `#259672` → `#8979d0` | -0.107 / -0.019 | `ink` #14151a | 4.69 | 3.00 | `#00815f` (-0.174) | 4.51 | `#dcf1e9` | 15.45 | |
| 薄荷到天蓝 Mint to sky `tide` | aurora | `#4fd6b0` → `#6fb7ff` | `#4fd6b0` → `#6fb7ff` | +0.000 / +0.000 | `on-c` #0b0b0d | 9.26 | 7.46 | `#4fd6b0` (+0.000) | 9.66 | `#1d3833` | 11.38 | |
| 薰衣草到杏 Lavender to apricot `glow` | prism | `#8f7fd6` → `#e0985a` | `#8979d0` → `#ba7536` | -0.019 / -0.113 | `ink` #14151a | 4.76 | 3.00 | `#7564b9` (-0.089) | 4.54 | `#e9e5f7` | 14.77 | |
| 天蓝到杏 Sky to apricot `glow` | aurora | `#6fb7ff` → `#ffab5e` | `#6fb7ff` → `#ffab5e` | +0.000 / +0.000 | `on-c` #0b0b0d | 9.10 | 7.33 | `#6fb7ff` (+0.000) | 8.26 | `#243243` | 11.75 | |

On Prism one dark text colour has to serve the whole gradient, so the indigo end lightens slightly while the pink and apricot ends darken. Prism's primary button therefore carries dark text in this variant and white text in variant A.

## How the choice is exposed

1. **Data.** The Prism and Aurora entries in `core/tokens/themes.json` gain an `accents` object; the other four themes have none. An option names its theme colour, not a hex value, so the accent stays the theme's colour when the theme colour changes. Constructed example for variant A, Prism:

   ```json
   "accents":{"default":"c1","options":[
     {"id":"c1","source":"c1","name":{"zh":"靛蓝","en":"Indigo"}},
     {"id":"c3","source":"c3","name":{"zh":"杏","en":"Apricot"}},
     {"id":"c4","source":"c4","name":{"zh":"薄荷","en":"Mint"}},
     {"id":"c5","source":"c5","name":{"zh":"薰衣草","en":"Lavender"}}
   ]}
   ```

   Aurora carries the same ids with its own names (紫 Violet, 杏 Apricot, 薄荷 Mint, 天蓝 Sky). The fitting rule's parameters (thresholds, step, largest change, text colours in order, mark proportion, cobalt band, error-collision band) move from `variants.json` into a versioned core data file with a schema.
2. **Derived tokens.** `core/build.py` fits each option by the rule above and writes one rule per option after the theme rules, for example `[data-scheme=prism][data-accent=c3]{--signal:#ba7536;--on-signal:#14151a;--signal-ink:#a4611e;--mark:#f9eade}`. The theme's own `--signal`, `--on-signal`, `--signal-ink` and `--mark` equal its default option's derived values, so a page without a choice shows the default accent. Components keep reading tokens; no component names an accent.
3. **Selection.** The page sets `data-accent="<id>"` on `<html>` next to `data-scheme`. An unknown id, or a theme without `accents`, matches no rule and leaves the theme's default; the attribute is kept, so switching back to Prism restores the choice.
4. **Persistence.** The handbook stores the id under `localStorage` key `accent` and accepts `#accent=<id>` in the URL, as it already does for `scheme`, `lang` and `device`, and passes it to the phone frame with the scheme. A product stores the id in its own user settings and writes the attribute.
5. **Picker.** The handbook top bar shows the options as compact dots after the theme dots, only while the scheme has `accents`, with one sliding indicator (UI rule 19). Each dot shows the current theme's value and name.
6. **Names.** Option names enter the dictionary the way theme names do (`core/build.py` `dictionary()`), per theme.
7. **signal-ink** is needed in both variants (Prism `c1`, `c3`, `c4`, `c5` and Aurora's swatch). It becomes a token of every theme, equal to `signal` in the four themes without accents, and the line declarations listed under "Current state" read `var(--signal-ink)` instead of `var(--signal)`.
8. **signal-fill** is needed only by variant B. If B is chosen, it becomes a token of every theme (equal to `signal` elsewhere), the fill declarations listed under "Current state" read it, and TERMS' Signal ("a small solid colour") is redefined; the proposal page's `proposal.css` shows which declarations that is.

## Recommendation

Variant A, Category colours. Reasons, each from the purpose:

1. **It is the themes' own colours with the least change.** Aurora's four options are exactly its category colours with its own text colour; Prism's `c1` changes by ΔL −0.002 and `c5` by −0.019. Only Prism's `c3` and `c4` move visibly, and only because a state on a white page must reach 3:1.
2. **It keeps Signal's meaning.** Signal is defined as a small solid colour meaning "this is the current one" (TERMS), and UI rule 2 allows one Signal per region. A solid category colour fits that definition unchanged; variant B makes the most common component, the primary button, a three-colour gradient and needs Signal redefined and a new token.
3. **The options are distinct at a glance.** Indigo or violet, apricot, mint and lavender or sky are four different hues of equal weight, which UI rule 15 already establishes for category colours; the screenshots per option show four different products, not four shades of violet.
4. **No option is near the error colour.** Variant B's default carries the swatch's pink, flagged near `bad` in both themes.

Against B: it is the more distinctive of the two and carries each theme's full signature gradient into the interface. If the owner finds A too plain, B is the step toward stronger theme character, at the cost of points 2 and 4.

The default is `c1` in A because `c1` is each theme's first category colour and the first stop of its swatch, the colour the theme leads with; in B it is the swatch itself. The two defaults differ visibly from each other and from round 2's violet `#7c55d7` (hue 293): Prism's `c1` is an indigo of hue 272 with white text, and Aurora's is a light periwinkle `#8b7bff` with dark text.

## Acceptance criteria for the adoption step

The adoption step starts after the owner's choice and implements the exposure above with the chosen variant. Criteria for variant A; criterion 7 adds to them if B is chosen.

1. `core/tokens/themes.json`: Prism and Aurora carry `accents` naming their theme colours as above; `c2` is offered in neither. The other four themes gain only `signal-ink`, equal to their `signal`.
2. `core/build.py` derives every option's tokens by the fitting rule from the versioned data file, writes the per-option rules into `core/dist/tokens.css` and the per-theme option names into `core/dist/dictionary.json`, and fails when an option has no fit within the largest change, misses a threshold, falls in the Aurora cobalt band, or (for a solid option) lies in the error-collision band. `python3 core/build.py --check` passes, and the derived values equal the variant A table above.
3. With `data-accent` absent, unknown, or set on Pure, Neon, Paper or Ember, the computed `--signal` equals that theme's default (browser-checked).
4. The handbook top bar shows the option dots only on Prism and Aurora, slides one indicator (UI rule 19), keeps the option across a Prism–Aurora switch, restores it from `localStorage` key `accent` and from `#accent=`, and passes it to the phone frame.
5. `core/rules/UI-RULES.md` rules 1 and 2 and `core/rules/TERMS.md` (Signal; new term Accent) state the selectable accent and that it is one of the theme's own colours; the handbook has its working sample (the scheme section). Surfaces stay neutral.
6. The line declarations listed under "Current state" read `--signal-ink`; a focused input and a keyboard focus ring on Prism with `c3` show `#a4611e`.
7. (Variant B only.) `--signal-fill` exists in every theme, the fill declarations read it, and TERMS' Signal no longer says "solid".
8. An input in error shows its message text, so no option leaves the error state shown by colour alone (checked in the handbook controls sample with each option selected).
9. The React template renders the same picker through core; `npm run build` passes and `npm run parity` shows no new computed-style, structure or interaction differences, with the default option and one other option checked in both themes.
10. `core/VERSION` is raised; `core/proposals/0020-accents/` and `templates/html/proposals/theme-accents.html` are deleted in the same change.

## Evidence

- Comparison page: `templates/html/proposals/theme-accents.html`, served from the repository root, for example `python3 -m http.server 8793 --bind 127.0.0.1` and `http://127.0.0.1:8793/templates/html/proposals/theme-accents.html`. For each variant it shows Prism and Aurora side by side, each with its Volume card, its swatch, its category colours and error colour, a sentence naming the theme colour the accent comes from and how far it moved, and then the components (buttons, segmented control and tags, inputs with focus and error, switch, checkbox, slider, link, keyboard focus, progress and the script highlight), followed by each option's original and adjusted values. A last section shows production (black and white accent) directly above the recommended variant.
- Round-3 screenshots, 2026-11-13, Playwright Chromium 156.0.8078.4 (`chromium-1248`, decision 0018), 1440×1080, in `/tmp/theme-accent-proposals-3/` (not kept in git): `section-intro.png`, `section-categories.png`, `section-gradient.png` (each variant at its default), `categories-c1.png`, `categories-c3.png`, `categories-c4.png`, `categories-c5.png` (each option of the recommended variant), and `section-compare.png` (production and recommended on the same components with the Volume card). The page logged no console errors and has no horizontal overflow at 390 wide.
- Earlier rounds: `/tmp/theme-accent-proposals/` (round 1) and `/tmp/theme-accent-proposals-2/` (round 2); their full analysis is in this file at commits `734a881` and `0a916fa`.
