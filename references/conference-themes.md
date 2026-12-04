# Exact Venue Print Geometry & Reference-Driven Style System

`scripts/themes.py` cleanly decouples **exact physical LaTeX print width (`venue` + `layout`)** from **visual styling (`style` + custom reference overrides)**.

> **Golden Rule:** Let `venue` set the physical `pt` width, and let your **chosen reference paper figure** dictate strokes, fonts, corner radii, container hierarchy, and colors. Never force one homogenized palette onto every paper.

---

## 1. Exact Physical Print Geometry (8 Venues, `2 SVG units = 1 pt`)

Set `venue` and `layout` on `ArchCanvas(venue=..., layout=..., height_pt=...)` so the exported PDF drops into LaTeX `\includegraphics[width=\textwidth]{...}` at `100%` scale with zero font distortion:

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

*(For **IEEE TIP**, **IJCV**, or **Information Fusion**, use `tpami`/`tgrs` for `515.5 pt` 2-column IEEE width.)*

---

## 2. Reference-Driven Craft Presets (`style=...`)

Instead of letting `venue` force a generic house style, inspect your primary reference figure first and pick the closest craft preset—then pass sampled hex overrides (`palette={...}`, `strokes={...}`, `font_mode="serif"|"sans"`, `module_rx=...`):

```python
c = ArchCanvas(
    venue="cvpr",             # Locks 495.0 pt physical width ONLY
    layout="double",
    height_pt=265.0,
    style="classic_ink",      # Clones FDMamba / PAN-Crafter crisp dark ink + serif style!
    palette={"hero_blue": "#DCEBFA", "mat_cream": "#FFF9EB"},
    strokes={"hero_blue": "#1D5FA7"},
)
```

### Preset 1: `"classic_ink"` — Crisp Fine Dark Borders + Serif Typography
- **Matches Real Papers:** `FDMamba` (IEEE TGRS 2026), `PAN-Crafter` (ICCV 2025), `DDIF` (InfoFusion 2024), `WFANet` (AAAI 2025).
- **Visual DNA:** Crisp `1.00` SVG unit (`0.50 pt`) dark charcoal/black (`#14171A`) borders on every pastel pill (`stroke_mode="ink"`), tight Illustrator corners (`module_rx=2.4`), `shadow_enabled=False`, and `Times New Roman` / `STIXGeneral` serif labels across headings and modules.

### Preset 2: `"tinted_crisp"` — Saturated Tone-on-Tone Borders + Flat Print Contrast
- **Matches Real Papers:** `S2BNet` (SDMSPan Lab), `OTFM` (ICCV 2025), `QuatPanNet` (ICCV 2025), `GSPan`.
- **Visual DNA:** Distinct colored strokes (`1.15` width, e.g., `#C93B4B` crimson on blush `#FBE5EA`, `#3A72B8` royal blue on `#E4EFFC`), flat print clarity (`shadow_enabled=False`), `module_rx=3.0`, serif typography (switchable via `font_mode="sans"`), ideal with `c.tabbed_group(..., tab_style="floating_pill")`.

### Preset 3: `"white_card"` — Crisp White Enclosures + Semantic Colored Outlines
- **Matches Real Papers:** `ARNet` (CVPR 2025), `TOP` (2026), `PanBase` (KAIST VICLab).
- **Visual DNA:** `#FFFFFF` module cards outlined in semantic coral/sky/teal (`1.25` stroke width, `module_rx=2.6`, `shadow_enabled=False`) with high whitespace clarity.

### Preset 4: `"soft_pill"` — Borderless Pastel Capsules + Thin Dashed Groups
- **Matches Real Papers:** `ScaleFormer` (CVPR 2026), `Pan-Mamba` (InfoFusion 2025), `MMMamba`.
- **Visual DNA:** Zero-stroke pastel vertical pills (`stroke_mode="none"`, `module_rx=3.8`) grouped inside crisp dashed frames with inline crimson `×N` multipliers.

---

## 3. Stroke & Container Rules (Calibrated to Real CV Papers)

- **Fine Dark Borders (`0.4–1.2 pt` / SVG `0.8–2.4`) Are Authentic:** Classic Visio/Illustrator academic figures (`FDMamba`, `PAN-Crafter`) rely on `~0.5 pt` `#000`/`#14171A` strokes for razor-sharp print legibility. Only clumsy thick black boxes (`>= 1.5 pt` / SVG `>= 3.0`) look amateurish and trigger audit warnings.
- **2–3 Level Container Hierarchy Is Normal:** Macro stage mats (`mat_cream`/`mat_sky`) enclosing dashed sub-modules (`HFEM`/`LFMM` or `Attention`/`FFN`) and color-keyed callouts (3–5 semantic branch colors) are standard across `FDMamba`, `PAN-Crafter`, `ScaleFormer`, and `S2BNet`.

---

## 4. Typography, Font Weights & Arrow Proportions

- **`SERIF_FONTS` Is the Global Default (`font_mode="serif"`):** `'Times New Roman', 'STIXGeneral', Georgia, serif` with light academic font weights (`400` regular / `500` hero), sharp `90°` orthogonal arrows (`corner_r=0.0`), and slender swallowtail markers (`marker_size=5.0`, `stroke_width=1.08`) is enabled by default across **all 4 `STYLE_PRESETS` and all 8 venue baselines**, eliminating Figma/SaaS kanban heaviness.
- **`font_mode="sans"` (`SANS_FONTS`, Explicit Opt-In Only):** Pass `font_mode="sans"` only when explicitly cloning a sans-serif reference paper.
- **Print Font Floor:** Keep text `>= 5.5 pt` (`>= 11.0` SVG units; `6.5–8.2 pt` / `13–16.4` SVG units recommended for module labels). Use `cv_ops.rich_math(...)` or `c.math_label(...)` for equations and subscripts—never leave raw LaTeX or bare underscores (`C_ms`, `\frac{`) in `<text>`.
