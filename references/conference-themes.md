# Multi-Conference & Journal Themes & Exact Print Geometry

Every venue theme in `scripts/themes.py` locks exact physical LaTeX text/column widths at a fixed coordinate ratio of **`2 SVG units = 1 CSS/PDF pt`** (`1 in = 72 pt`, `1 cm = 28.3465 pt`) and enforces a **modern, de-AI academic aesthetic** across all **8 venues** (**CVPR, ICCV, ECCV, NeurIPS, ICML, ICLR, IEEE TPAMI, IEEE TGRS**).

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

**Height Budgets (Typical Print Targets):**
- Full/double-column `Fig. 2` overview + bottom zoom-in: `220–290 pt` (`440–580` SVG units).
- Full/double-column single-tier pipeline or `Fig. 1` teaser: `140–210 pt` (`280–420` SVG units).
- Single/half-column module zoom-in: `130–200 pt` (`260–400` SVG units).

**LaTeX Inclusion:**
```latex
% Double-column (CVPR/ICCV/ICML/TPAMI/TGRS) or full-width (ECCV/NeurIPS/ICLR)
\begin{figure*}[t]
  \centering
  \includegraphics[width=\textwidth]{figures/fig2_architecture.pdf}
  \caption{...}
  \label{fig:arch}
\end{figure*}
```

---

## 2. Modern Academic Baseline (All 8 Venues)

Calibrated directly against top 2022–2026 author-drawn figures in `references/examples/PAPERS_GALLERY.md`:
- **Crisp Illustrator/PowerPoint Corner Geometry (`module_rx = 4.5–6.0`):** Tight academic rounding (`4.5–6.0` SVG units = `2.25–3.0 pt`; stage containers `rx=9.0`) avoids bloated web-UI pill curvature while staying strictly modern.
- **Zero Pure-Black Ink or Heavy Black Card Outlines:** Primary ink uses soft charcoal (`#1E293B` or `#1F2328`), never `#000000`. Large filled module cards NEVER take heavy pure-black solid strokes (flagged by `render_and_audit.py --strict`).
- **Low-Saturation Semantic Palettes:** Soft pastel, white-card (`white_card=True` like `ARNet`), or ice-tinted fills keep dense multi-stream fusion diagrams airy, restrained (2–4 semantic hues), and print-safe.
- **Unified Role Tokens:** Every theme exposes identical semantic keys (`sky`, `butter`, `mint`, `blush`, `lavender`, `peach`, `mist`, `surface`, `neutral`, `primary`, `ink`, `muted`, `accent`, `accent2`, `stage_border`, `white`) plus tone-on-tone `strokes`, so switching venues only changes `ArchCanvas(venue=...)`.

---

## 3. Per-Venue Visual Identity & Hex Palettes

### `cvpr` — Soft Morandi Borderless
- **Geometry & Border:** `module_rx=6.0`, `module_stroke_mode="none"`, `module_stroke_width=0.0`, `shadow_enabled=True`.
- **Visual Character:** Borderless soft pastel pills on crisp white background (`ScaleFormer`, `Pan-Mamba` style); floating drop shadow reserved for hero/fusion modules (`hero=True`); dashed `#475569` stage groups. Supports `white_card=True` for `ARNet`-style white cards with tinted strokes.
- **Core Palette:**
  - `sky #D7E8FF` | `butter #FEF2CE` | `mint #DFF3E4` | `blush #FDE8EE` | `lavender #EDE8FA` | `peach #FDE6D2` | `mist #F1F5F9` | `surface #F8FAFC`
  - `ink #1E293B` | `muted #64748B` | `accent #2563EB` | `accent2 #D9483B`

### `iccv` — Crisp Tinted-Border Multi-Stream
- **Geometry & Border:** `module_rx=5.5`, `module_stroke_mode="tinted"`, `module_stroke_width=1.1`, `shadow_enabled=True`.
- **Visual Character:** Clean tone-on-tone tinted borders distinguish intertwined dual-stream spatial/frequency branches and deepen 3D tensor contrast (`SAM`, `ControlNet`, `DiT` minimalism).
- **Core Palette (`fill / stroke`):**
  - `sky #EBF4FF / #60A5FA` | `peach #FFF2E6 / #F97316` | `mint #EAF9F0 / #34D399` | `lavender #F3EEFF / #A78BFA` | `blush #FEF0F5 / #F472B6` | `butter #FEF9E7 / #EAB308` | `mist #F1F5F9 / #94A3B8`
  - `ink #1E293B` | `muted #64748B` | `accent #1D4ED8` | `accent2 #EA580C`

### `eccv` — Compact LNCS Editorial
- **Geometry & Border:** `module_rx=5.0`, `module_stroke_mode="tinted"`, `module_stroke_width=0.95`, `shadow_enabled=False`.
- **Visual Character:** Calibrated for LNCS's narrower `345.8 pt` full-page width (`MambaIR` style). Favors compact rotated capsules (`vertical=True`), muted tints, and two-tier top/bottom dashed zoom cards to preserve `>= 6.5 pt` text legibility.
- **Core Palette (`fill / stroke`):**
  - `sky #E3EEF9 / #7BAAD6` | `butter #FBF3DC / #D4B560` | `mint #E4F2EB / #6EB594` | `lavender #EEEAF6 / #A392C7` | `peach #F9EAE0 / #D6946B` | `blush #F8E6EC / #D488A0` | `mist #F1F5F8 / #9AA8B8`
  - `ink #1F2328` | `muted #5A6577` | `accent #2B6CB0` | `accent2 #C05621`

### `neurips` — Modern Neutral Canvas + Hero Accent
- **Geometry & Border:** `module_rx=5.5`, `module_stroke_mode="neutral_hero"`, `module_stroke_width=1.0`, `shadow_enabled=True`.
- **Visual Character:** High-contrast storytelling (`OSEDiff`, `VAR` style). Standard baseline modules automatically render as crisp neutral off-white cards (`#F8FAFC` / `#CBD5E1`), while proposed core modules (`hero=True` or `role in ("primary", "accent", "accent2")`) pop in indigo or warm coral.
- **Core Palette (`fill / stroke`):**
  - Neutral baseline: `neutral #F8FAFC / #CBD5E1`
  - `primary #E0E7FF / #4F46E5` | `peach #FFEDD5 / #EA580C` | `mint #DCFCE7 / #16A34A` | `sky #E0F2FE / #0284C7` | `lavender #EDE9FE / #7C3AED` | `blush #FCE7F3 / #DB2777` | `butter #FEF9C3 / #CA8A04`
  - `ink #1E293B` | `muted #64748B` | `accent #4F46E5` | `accent2 #EA580C`

### `icml` — Modern Scientific Cool-Slate (DeepMind / Apple ML Style)
- **Geometry & Border:** `module_rx=5.0`, `module_stroke_mode="tinted"`, `module_stroke_width=1.1`, `shadow_enabled=False`.
- **Visual Character:** **Strictly modern—NO rigid black boxes.** Serene ice-blue, sage-mint, soft lavender, and slate-mist cards (`BLIP-2` clarity) with `1.1px` tone-on-tone borders, clean math equation badges, and **Okabe-Ito colorblind-safe accents** (`#0072B2`, `#D55E00`).
- **Core Palette (`fill / stroke`):**
  - `sky #E6F2FA / #3B82B6` | `mint #E3F6F1 / #0D9488` | `lavender #EFEBFD / #7C5CBF` | `peach #FFF1E6 / #D96B27` | `butter #FDF6E3 / #C69214` | `blush #FCECF0 / #CC79A7` | `mist #F1F5F9 / #94A3B8`
  - `ink #1F2328` | `muted #57606A` | `accent #0072B2` | `accent2 #D55E00`

### `iclr` — Modern Airy Representation
- **Geometry & Border:** `module_rx=5.5`, `module_stroke_mode="tinted"`, `module_stroke_width=0.95`, `shadow_enabled=True`.
- **Visual Character:** Translucent light-tinted cards paired with crisp sequence/token strips (`PixArt-α` style) and generous breathing room (`396 pt` single-column canvas).
- **Core Palette (`fill / stroke`):**
  - `sky #E8F1FD / #5B8DEF` | `mint #E6F7EE / #2EAE78` | `lavender #F2ECFE / #8B6BE8` | `butter #FEF6DC / #D99B26` | `blush #FCECEF / #E05A7A` | `peach #FFF0E6 / #E8834A` | `mist #F1F5F9 / #94A3B8`
  - `ink #1E293B` | `muted #64748B` | `accent #3B71E8` | `accent2 #E05A7A`

### `tpami` — IEEE TPAMI Crisp White/Ultra-Pale Editorial
- **Geometry & Border:** `module_rx=4.5`, `module_stroke_mode="tinted"`, `module_stroke_width=1.05`, `shadow_enabled=False`.
- **Visual Character:** Engineered for IEEE Transactions wide `515.5 pt` (`7.16 in`) two-column layouts. Ultra-pale/white academic cards (`neutral #FFFFFF`, `sky #F2F7FD`, `mint #F2FBF6`) with authoritative medium-saturated tinted borders and crisp typography—built for dense multi-stage restoration, fusion, and deep-unfolding figures.
- **Core Palette (`fill / stroke`):**
  - `sky #F2F7FD / #3B76B8` | `mint #F2FBF6 / #2B8A5B` | `lavender #F6F3FD / #6E52B8` | `peach #FFF6EE / #C86A2B` | `butter #FEFBE8 / #B7831C` | `blush #FDF2F5 / #BD4871` | `mist #F5F7FA / #94A3B8` | `neutral #FFFFFF / #CBD5E1`
  - `ink #1E293B` | `muted #5A6577` | `accent #1D4ED8` | `accent2 #C2410C`

### `tgrs` — IEEE TGRS Remote-Sensing Spatial–Spectral
- **Geometry & Border:** `module_rx=5.0`, `module_stroke_mode="tinted"`, `module_stroke_width=1.05`, `shadow_enabled=False`.
- **Visual Character:** Built for `515.5 pt` IEEE TGRS Pansharpening, MTF deep-unfolding, and hyperspectral fusion diagrams (inspired by `LGTEUN`). Clean cool-sky / botanical-mint / warm-amber spatial-spectral separation with crisp `1.05px` tinted strokes and zero harsh `#000` frames.
- **Core Palette (`fill / stroke`):**
  - `sky #E6F1FA / #3B82B6` | `mint #E3F5ED / #15803D` | `peach #FFF1E6 / #D97706` | `lavender #F0ECFC / #7C3AED` | `butter #FEF7DE / #CA8A04` | `blush #FCECEF / #DB2777` | `mist #F1F5F9 / #94A3B8`
  - `ink #1E293B` | `muted #57606A` | `accent #0369A1` | `accent2 #C2410C`

---

## 4. Typography & Print Font Floor Rules

- **UI Sans Stack (`fonts["ui"]`, `fonts["title"]`):** `'Avenir Next', 'Helvetica Neue', Arial, sans-serif`
- **Math & Tensor Stack (`fonts["math"]`):** `'STIXGeneral', 'Times New Roman', Georgia, serif`

| Semantic Level | Target Print Size (`pt`) | SVG `font-size` (`2×pt`) | Examples |
| :--- | :---: | :---: | :--- |
| **Hard Print Floor** *(auditor error below)* | `>= 6.0 pt` | `>= 12.0` | Never emit any text or subscript `< 12.0` |
| **Operator / Dimension / Subscript Labels** | `6.5 – 7.5 pt` | `13.0 – 15.0` | `LN`, `H×W×C`, `↑4`, `F_pan`, `×N` |
| **Module Labels** | `7.5 – 8.5 pt` | `15.0 – 17.0` | `Spatial-Spectral Attn`, `Detail Injection` |
| **Panel / Stage Headings** | `9.0 – 10.5 pt` | `18.0 – 21.0` | `(a) Dual-Stream Fusion Pipeline` |
