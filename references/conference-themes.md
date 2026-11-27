# Multi-Conference & Journal Themes & Exact Print Geometry

Every venue theme in `scripts/themes.py` locks exact physical LaTeX text/column widths at a fixed coordinate ratio of **`2 SVG units = 1 CSS/PDF pt`** (`1 in = 72 pt`, `1 cm = 28.3465 pt`) and enforces a **hand-crafted Illustrator/PPT academic aesthetic** across all **8 venues** (**CVPR, ICCV, ECCV, NeurIPS, ICML, ICLR, IEEE TPAMI, IEEE TGRS**).

---

## 1. Exact Physical Print Geometry (8 Venues)

Never approximate column widths or substitute CVPR (`495 pt`) for ICML (`486 pt`) or IEEE Transactions (`515.5 pt`). Set `venue` and `layout` directly on `ArchCanvas(venue=..., layout=..., height_pt=...)`.

| `venue` | Supported `layout` Keys | Exact Print Width (`pt`) | Physical Width | SVG `viewBox` Width (`2×pt`) | Default `layout` | Accepted Aliases |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **`cvpr`** | `double` / `single` | `495.0` / `236.25` | `6.875 in` / `3.281 in` | `990.0` / `472.5` | `double` | `full→double`, `half→single` |
| **`iccv`** | `double` / `single` | `495.0` / `236.25` | `6.875 in` / `3.281 in` | `990.0` / `472.5` | `double` | `full→double`, `half→single` |
| **`eccv`** | `full` / `half` | `345.8` / `168.0` | `12.2 cm` / `5.93 cm` | `691.6` / `336.0` | `full` | `double→full`, `single→half` |
| **`neurips`** | `full` / `half` | `396.0` / `190.8` | `5.5 in` / `2.65 in` | `792.0` / `381.6` | `full` | `double→full`, `single→half` |
| **`icml`** | `double` / `single` | `486.0` / `234.0` | `6.75 in` / `3.25 in` | `972.0` / `468.0` | `double` | `full→double`, `half→single` |
| **`iclr`** | `full` / `half` | `396.0` / `190.8` | `5.5 in` / `2.65 in` | `792.0` / `381.6` | `full` | `double→full`, `single→half` |
| **`tpami`** | `double` / `single` | `515.5` / `252.0` | `7.16 in` / `3.50 in` | `1031.0` / `504.0` | `double` | `full→double`, `half→single` |
| **`tgrs`** | `double` / `single` | `515.5` / `252.0` | `7.16 in` / `3.50 in` | `1031.0` / `504.0` | `double` | `full→double`, `half→single` |

*(For **IEEE TIP**, **IJCV**, or **Information Fusion**, use `tpami` for IEEE 2-column `515.5 pt` print layouts or `cvpr`/`tgrs` when matching soft pastel fusion aesthetics.)*

---

## 2. Hand-Crafted Academic Baseline (All 8 Venues)

Calibrated directly against top 2022–2026 author-drawn figures in `references/examples/PAPERS_GALLERY.md`:
- **Pure-White Canvas & Flat Shadows Off by Default (`shadow_enabled=False`):** Avoids Tailwind/Figma floating dashboard cards; use subtle shadows only when explicitly warranted on a single focal card (`white_card=True` or `shadow=True`).
- **95% Dark Charcoal Ink (`#1F2328`) + ≤ 2 Muted Accents:** All text, equations, and flow arrows default to `#1F2328` (`stroke_width=1.25`, `marker_size=7.2`). Bright Tailwind neon blues/oranges/purples are replaced with restrained academic ink tones (`#335C81`, `#B83B3A`, `#2B628C`, `#3F4B8E`).
- **Crisp Illustrator/PPT Corner Geometry (`module_rx = 4.5–6.0`):** Tight academic rounding (`4.5–6.0` SVG units = `2.25–3.0 pt`; `stage_group` `rx=7.0`, `fill="none"`).
- **Zero Pure-Black `#000000` Card Outlines:** Large filled module cards NEVER take heavy pure-black solid strokes (flagged by `render_and_audit.py --strict`).

---

## 3. Per-Venue Visual Identity & Hex Palettes

### `cvpr` — Soft Morandi Borderless
- **Geometry & Border:** `module_rx=6.0`, `module_stroke_mode="none"`, `module_stroke_width=0.0`, `shadow_enabled=False`.
- **Visual Character:** Borderless soft pastel pills on crisp white background (`ScaleFormer`, `Pan-Mamba` style); dashed `#525B66` outer stage groups (`fill="none"`, inline crimson `×N`). Supports `white_card=True` for `ARNet`-style white cards with tinted strokes.
- **Core Palette:**
  - `sky #DCEAF7` | `butter #FDF2D0` | `mint #E1F1E4` | `blush #FBE8ED` | `lavender #ECE7F8` | `peach #FCE8D5` | `mist #F2F4F7` | `surface #F8F9FB`
  - `ink #1F2328` | `muted #5C6470` | `accent #335C81` | `accent2 #B83B3A`

### `iccv` — Crisp Tinted-Border Multi-Stream
- **Geometry & Border:** `module_rx=5.5`, `module_stroke_mode="tinted"`, `module_stroke_width=1.05`, `shadow_enabled=False`.
- **Visual Character:** Restrained tone-on-tone tinted borders separating dual-stream spatial/frequency branches (`SAM`, `ControlNet`, `OTFM`, `PAN-Crafter` clarity).
- **Core Palette (`fill / stroke`):**
  - `sky #EAF3FC / #6B9BD2` | `peach #FDF1E6 / #D48455` | `mint #E9F5EE / #5CA37E` | `lavender #F1ECFA / #8E7CC3` | `blush #FBF0F4 / #C87A98` | `butter #FDF7E2 / #C7A144` | `mist #F2F4F7 / #9CA5B1`
  - `ink #1F2328` | `muted #5C6470` | `accent #2E5B88` | `accent2 #B84A2E`

### `eccv` — Compact LNCS Editorial
- **Geometry & Border:** `module_rx=5.0`, `module_stroke_mode="tinted"`, `module_stroke_width=0.95`, `shadow_enabled=False`.
- **Visual Character:** Calibrated for LNCS's narrower `345.8 pt` full-page width (`MambaIR` style). Favors compact rotated capsules (`vertical=True`) and clean top/bottom splits.
- **Core Palette (`fill / stroke`):**
  - `sky #E3EEF9 / #79A3CC` | `butter #FBF3DC / #CCA958` | `mint #E4F2EB / #6CAD8E` | `lavender #EEEAF6 / #9C8BC0` | `peach #F9EAE0 / #CC8E68` | `blush #F8E6EC / #C88299` | `mist #F1F5F8 / #9AA8B8`
  - `ink #1F2328` | `muted #5A6577` | `accent #2B608C` | `accent2 #B5522B`

### `neurips` — Modern Neutral Canvas + Hero Accent
- **Geometry & Border:** `module_rx=5.5`, `module_stroke_mode="neutral_hero"`, `module_stroke_width=1.0`, `shadow_enabled=False`.
- **Visual Character:** High-contrast storytelling (`OSEDiff`, `VAR` style). Standard baseline modules automatically render as crisp neutral off-white cards (`#F8FAFC` / `#C4CBD4`), while proposed core modules (`hero=True` or `role in ("primary", "accent", "accent2")`) stand out in restrained academic indigo or warm terracotta.
- **Core Palette (`fill / stroke`):**
  - Neutral baseline: `neutral #F8FAFC / #C4CBD4`
  - `primary #E0E7FF / #4A5899` | `peach #FFEDD5 / #C05A2B` | `mint #E4F4EA / #468362` | `sky #E3F0FA / #3E7BA8` | `lavender #ECE8F9 / #6F59A8` | `blush #F9E8F0 / #AE4B73` | `butter #FCF6D8 / #B58E2D`
  - `ink #1F2328` | `muted #5C6470` | `accent #3F4B8E` | `accent2 #C05A2B`

### `icml` — Modern Scientific Cool-Slate
- **Geometry & Border:** `module_rx=5.0`, `module_stroke_mode="tinted"`, `module_stroke_width=1.05`, `shadow_enabled=False`.
- **Visual Character:** Serene ice-blue, sage-mint, soft lavender, and slate-mist cards (`BLIP-2`, `SD3/MM-DiT`, `Vim` clarity) with `1.05px` tone-on-tone borders and **Okabe-Ito colorblind-safe accents** (`#0072B2`, `#D55E00`).
- **Core Palette (`fill / stroke`):**
  - `sky #E6F2FA / #3B82B6` | `mint #E3F6F1 / #2A857C` | `lavender #EFEBFD / #785FB5` | `peach #FFF1E6 / #C96A2A` | `butter #FDF6E3 / #B88C22` | `blush #FCECF0 / #BD719A` | `mist #F1F5F9 / #94A3B8`
  - `ink #1F2328` | `muted #57606A` | `accent #0072B2` | `accent2 #D55E00`

### `iclr` — Modern Airy Representation
- **Geometry & Border:** `module_rx=5.5`, `module_stroke_mode="tinted"`, `module_stroke_width=0.95`, `shadow_enabled=False`.
- **Visual Character:** Light-tinted cards paired with crisp sequence/token strips (`SAM 2`, `PixArt-α` style) on `396 pt` single-column canvas.
- **Core Palette (`fill / stroke`):**
  - `sky #E8F1FB / #668EC9` | `mint #E7F5EE / #4F9977` | `lavender #F0EBFA / #856EC4` | `butter #FCF4DC / #C4953A` | `blush #FAECF0 / #BD5E76` | `peach #FCEEE5 / #CC7D52` | `mist #F2F4F7 / #9CA5B1`
  - `ink #1F2328` | `muted #5C6470` | `accent #3B66A8` | `accent2 #BD4E68`

### `tpami` — IEEE TPAMI Crisp White/Ultra-Pale Editorial
- **Geometry & Border:** `module_rx=4.5`, `module_stroke_mode="tinted"`, `module_stroke_width=1.0`, `shadow_enabled=False`.
- **Visual Character:** Engineered for IEEE Transactions wide `515.5 pt` (`7.16 in`) two-column layouts (`ATD-TPAMI`, `ResShift`, `NDR` precision). Ultra-pale/white academic cards (`neutral #FFFFFF`, `sky #F2F7FD`) with authoritative muted borders.
- **Core Palette (`fill / stroke`):**
  - `sky #F2F7FD / #4F7EAD` | `mint #F2FBF6 / #3E8662` | `lavender #F6F3FD / #735CA8` | `peach #FFF6EE / #BE6E38` | `butter #FEFBE8 / #AE832B` | `blush #FDF2F5 / #B05574` | `mist #F5F7FA / #9CA5B1` | `neutral #FFFFFF / #C4CBD4`
  - `ink #1F2328` | `muted #5A6577` | `accent #2D5586` | `accent2 #A9442A`

### `tgrs` — IEEE TGRS Remote-Sensing Spatial–Spectral
- **Geometry & Border:** `module_rx=5.0`, `module_stroke_mode="tinted"`, `module_stroke_width=1.0`, `shadow_enabled=False`.
- **Visual Character:** Built for `515.5 pt` IEEE TGRS Pansharpening, MTF deep-unfolding, and hyperspectral fusion diagrams (`FDMamba`, `S2WMamba`, `LGTEUN`). Calm sky/mint/peach spatial-spectral separation with restrained `1.0px` strokes.
- **Core Palette (`fill / stroke`):**
  - `sky #E7F1FA / #4C7FA8` | `mint #E5F3EC / #468362` | `peach #FCF0E4 / #C77C3A` | `lavender #EFEBF9 / #7563A8` | `butter #FDF5DC / #B89438` | `blush #FAECF0 / #B8657F` | `mist #F2F4F7 / #9CA5B1`
  - `ink #1F2328` | `muted #57606A` | `accent #2B628C` | `accent2 #B04632`

---

## 4. Typography & Print Font Floor Rules

- **Titles, Headings & Math (`fonts["title"]`, `fonts["math"]`):** `'STIXGeneral', 'Times New Roman', Georgia, serif` (matches LaTeX body text seamlessly).
- **Compact Module Labels (`fonts["ui"]`):** `'Helvetica Neue', Arial, sans-serif` (clean, compact legibility inside narrow vertical pills; zero Apple Keynote/SaaS `Avenir Next`).

| Semantic Level | Target Print Size (`pt`) | SVG `font-size` (`2×pt`) | Examples |
| :--- | :---: | :---: | :--- |
| **Hard Print Floor** *(auditor error below)* | `>= 6.0 pt` | `>= 12.0` | Never emit any text or subscript `< 12.0` |
| **Operator / Dimension / Subscript Labels** | `6.5 – 7.5 pt` | `13.0 – 15.0` | `LN`, `H×W×C`, `↑4`, `Φ_θ`, `×N` |
| **Module Labels** | `7.5 – 8.5 pt` | `15.0 – 17.0` | `Spatial-Spectral Attn`, `Detail Injection` |
| **Panel / Stage Headings** | `9.0 – 10.5 pt` | `18.0 – 21.0` | `(a) Dual-Stream Fusion Pipeline` |
