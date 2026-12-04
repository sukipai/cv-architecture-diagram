# Primitives, `cv_ops` Scientific Toolkit & Engine API Catalog

Reference for `scripts/cv_ops.py` (**real domain sample assets, FFT/DWT/residual engine & MathML equations**), `scripts/canvas.py` (**open reference-configurable SVG substrate + layout helpers**), `scripts/themes.py`, `scripts/tensors.py`, `scripts/icons.py` (4 parameter-state indicators only), and `scripts/render_and_audit.py`.

> **80/20 Craft Principle:** `ArchCanvas` is an **open SVG coordinate substrate (`2 SVG units = 1 pt`)**, NOT a closed flowchart DSL. Lock the 20% layout/typography physics with `ArchCanvas` (`row`, `col`, `ortho_connect`, `fit_group_bbox`), and **author the 80% Hero Mechanism directly with Python + raw SVG `<path>`/`<polygon>`/`<g>` via `c.add(...)` + `numpy`/`cv2` feature maps**.

---

## 1. Boilerplate Import

```python
import sys
from pathlib import Path
import numpy as np

SKILL_SCRIPTS = Path.home() / ".gemini/config/skills/cv-architecture-diagram/scripts"
if not SKILL_SCRIPTS.exists():
    SKILL_SCRIPTS = Path(__file__).resolve().parent / "scripts"
sys.path.insert(0, str(SKILL_SCRIPTS))

from canvas import ArchCanvas
import cv_ops as CV
import tensors as T
from themes import STYLE_PRESETS, build_reference_theme, get_width_pt, shade_hex
```

---

## 2. `cv_ops.py` — Real Domain Images, Frequency/Wavelet Signals & Typeset Math

Uses `numpy` + `cv2` (with optional `Pillow` fallback) to load real bundled domain assets or user images, compute authentic signal intermediates, and embed native MathML equations:

| Function | Signature & Key Parameters | Purpose / CV Paper Style |
| :--- | :--- | :--- |
| `load_sample_image` | `(domain="remote_urban", size=None) -> np.ndarray` | Loads real bundled `192×192` patches from `references/assets/` (`"remote_urban"`, `"remote_coast"`, `"natural"`, `"pan"`, `"ir"`). Never use fake vector houses. |
| `load_image_rgb` | `(path, size=None) -> np.ndarray` | Loads PNG/JPG/TIF/`.npy` as `H×W×3` `uint8` RGB array. |
| `derive_pan_lrms_hrms` | `(img_or_path, ratio=4, mtf_sigma=1.6) -> dict` | Physically derives aligned `"pan"` (grayscale), `"lrms"` (MTF-blurred + pixelated coarse grid), `"lms"` (smooth bicubic $L^U$), and `"hrms"`. |
| `compute_fft_spectrum` | `(img_or_path, cmap="viridis", gamma=0.78) -> np.ndarray` | Computes real centered 2D log-magnitude FFT spectrum (`HFIN` / Fourier branch style). |
| `compute_wavelet_subbands` | `(img_or_path, detail_gain=3.6, cmap_detail="gray") -> dict` | Computes real 2D Haar DWT returning `{"composite", "LL", "LH", "HL", "HH"}` (`FDMamba` / `WFANet` style). |
| `compute_highpass_residual` | `(img_or_path, sigma=2.0, mode="edge_dark"\|"signed_diverging"\|"abs_heat", gain=4.2) -> np.ndarray` | Computes real $x_H = I - G_\sigma * I$ high-pass structure (`"edge_dark"` / `"signed_diverging"` / `"abs_heat"`). |
| `compute_feature_heatmap` | `(img_or_path, alpha=0.54, cmap="turbo") -> np.ndarray` | Overlays spatial activation heatmap onto the real image patch. |
| `perspective_image_slab` | `(canvas, x, y, w, h, img_or_path, shear_y=-0.18, slices=1, style="oblique"\|"spectral_slab"\|"pastel", label=None, math_caption=False) -> dict` | **3D oblique sheared slab** or orthogonal pastel multi-band slab (`max(w, h) >= 40` / `>= 20 pt`). |
| `spectral_slab` | `(canvas, x, y, w, h, img_or_path, slices=4, slice_colors=("#C8DDF2","#D6EAD8","#F7DFC6","#EAE4F8"), label=None, math_caption=False) -> dict` | Orthogonal sharp-cornered multi-band image slab with airy pastel band slices. |
| `wavelet_subband_stack` | `(canvas, x, y, img, bands=("HL","LH","HH","LL"), tile_w=42.0, tile_h=42.0, gap=4.5, orientation="vertical") -> dict` | `WFANet`-style independent Haar DWT sub-band column/row with clean corner pills (`rx=0.4`); returns `anc["items"]["HL"]`, etc. |
| `multiscale_pool_strip` | `(canvas, x, y, img, scales=(2,4,8), base_size=50.0, step_ratio=0.80, orientation="vertical", mode="rgb"\|"feature"\|"pan") -> dict` | Stepped visual downsampling pyramid (`↓2, ↓4, ↓8`) replacing prose "multi-scale" boxes. |
| `real_image_tile` | `(canvas, x, y, w, h, img_or_path, rx=0.6, border="#1A1D21", stacked=0, label=None, math_caption=False, inline_tag=None) -> dict` | Sharp-cornered embedded `np.ndarray` or file feature tile with clean translucent corner tag (`inline_tag="x_H"`). |
| `render_numbered_patch_grid` | `(canvas, x, y, w, h, img_or_path, rows=4, cols=4, show_numbers=True, order=None, label=None) -> dict` | Slices a real image into a numbered `4×4` (`1..16`) patch grid (`FDMamba` `FGMB` style). |
| `deformable_sampling_inset` | `(canvas, x, y, w, h, img_or_path, mode="regular"\|"rotated", angle_deg=28.0) -> dict` | Real blurred patch overlaid with fine regular `3×3` grid vs. rotated/deformable kernel offsets + $\theta$ arc. |
| `rich_math` | `(canvas, x, y, w, h, lines, font_pt=7.4, color="ink", bg=None, border=None, rx=5.0, align="center") -> dict` | **True publication math** via SVG `<foreignObject>` rendered natively by Chrome PDF (`\frac`, `\bar{A}`, `\hat{x}_H`, `\color`, multi-line equations). |
| `encode_png_data_uri` | `(img_or_path) -> str` | Encodes any `np.ndarray` (including custom `cv2` drawings) to `data:image/png;base64,...`. |

---

## 3. `canvas.py` — `ArchCanvas` Open Substrate & Layout Helpers

### Constructor (Crisp Academic Defaults: `rx=2.2–2.8`, `corner_r=0.0`, `shadow=False`)
```python
c = ArchCanvas(
    venue="cvpr",               # "cvpr"|"iccv"|"eccv"|"neurips"|"icml"|"iclr"|"tpami"|"tgrs" (width ONLY)
    layout="double",            # "double"|"single"|"full"|"half"
    height_pt=240.0,            # physical print height in pt (viewBox h = 2 * height_pt)
    style="classic_ink",        # "classic_ink" | "tinted_crisp" | "white_card" | "soft_pill" | dict | None
    palette={"mat_cream": "#FFF9EB"},
    strokes={"hero_blue": "#1D5FA7"},
    font_mode="serif",          # "serif" (default) | "sans"
)
```

### Layout, Routing & Sizing Helpers (Use Before Writing Raw Coordinates)
| Method | Signature & Purpose |
| :--- | :--- |
| `estimate_text_width` | `(text, font_pt=7.5) -> float` — Estimate label span in SVG units so module boxes never overflow. |
| `row` / `col` | `row(x, widths, gap=14.0, total_w=None) -> list[float]` & `col(y, heights, gap=12.0, total_h=None) -> list[float]` — Distribute items cleanly across an exact rail width/height. |
| `ortho_connect` | `ortho_connect(start, end, via="auto"\|"hvh"\|"vhv", mid=None, **arrow_kwargs)` — Crisp `90°` orthogonal elbow connector (straight when collinear). |
| `fit_group_bbox` | `fit_group_bbox(items, pad=(12.0, 24.0, 12.0, 12.0)) -> (x, y, w, h)` — Place inner primitives first, then wrap `stage_group(*c.fit_group_bbox(...), title=...)` **bottom-up** so containers never have hollow dead space. |

### Core Diagram Primitives
- `op_pill(x, y, label, role="mint", w=18.5, h=58.0, rx=2.4, vertical=True)` — Compact `-90°` vertical capsule.
- `layer_stack(x, y, layers=[...], strip_w=21.0, strip_h=72.0, gap=1.6, spine=False)` — Tightly packed sequential layers with zero Mermaid arrow clutter; set `spine=True` for a clean backbone rail behind strips.
- `tabbed_group(x, y, w, h, title, role="sky", tab_style="top_banner"|"floating_pill", rx=3.5)` & `stage_group(..., rx=3.5)`.
- `module_box`, `panel_box`, `trapezoid_box`, `bowtie_box`, `arrow` (defaults to `corner_r=0.0` sharp `90°` miter elbows, `marker_size=5.0`), `junction_dot`, `op_node`, `legend_card` (corner pocket grid), `legend_bar`, `dash_dot_divider`, `label`, `math_label`, `add`.

---

## 4. Bespoke Hero Mechanism Recipe (Raw SVG + `cv_ops`)

Never represent a paper's key algorithm with a black-box `module_box`. Combine `ArchCanvas` anchors with custom SVG paths in `c.add(..., layer="nodes"|"connectors"|"labels")`:

```python
# Example: Custom 2D Frequency-Domain Radial Mask + Sparse Router Fan inside a zoom-in
cx, cy = 420.0, 160.0
c.add(
    f'<circle cx="{cx}" cy="{cy}" r="22" fill="#DCEBFA" stroke="#1D5FA7" stroke-width="1.0"/>'
    f'<circle cx="{cx}" cy="{cy}" r="11" fill="#FDE8D6" stroke="#D96B27" stroke-width="0.9" stroke-dasharray="2.5 2"/>'
    f'<path d="M {cx+22} {cy} C {cx+48} {cy-18}, {cx+54} {cy-28}, {cx+78} {cy-28}" '
    f'fill="none" stroke="#1D5FA7" stroke-width="1.15" marker-end="url(#arrow-accent)"/>'
    f'<path d="M {cx+22} {cy} C {cx+48} {cy+18}, {cx+54} {cy+28}, {cx+78} {cy+28}" '
    f'fill="none" stroke="#D96B27" stroke-width="1.15" marker-end="url(#arrow-accent2)"/>',
    layer="nodes",
)
CV.rich_math(c, cx - 34, cy + 28, 68, 22, r"\mathcal{F}^{-1}(M \odot \mathcal{F}(X))", font_pt=6.4)
```

---

## 5. `tensors.py` (12 Geometric Primitives) & `icons.py` (4 State Indicators)

- **`tensors.py` (12 clean primitives, zero cartoon clipart):** `cuboid_3d`, `feature_stack`, `unet_pyramid`, `channel_weights`, `patch_grid`, `masked_grid`, `token_strip`, `isometric_grid`, `attention_matrix`, `image_card` (loads real bundled domain assets when `img_path=None`), `zoom_callout`, and `grid_cube_3d`.
- **`icons.py` (strictly 4 state indicators):** `snowflake`, `flame`, `lock`, `unlock` (default `variant="outline"`). Never use icons to represent network layers or math operations.

---

## 6. CLI Renderer & Geometry/Craft Auditor (`render_and_audit.py`)

```bash
python3 ~/.gemini/config/skills/cv-architecture-diagram/scripts/render_and_audit.py \
  fig2.svg --venue cvpr --layout double --dpi 300 --strict --de-ai
```
- **`--strict` physical & text gates:** exact `pdfinfo` width & `Pages: 1`, `>= 5.5 pt` font floor, zero `viewBox` clipping, zero `>= 1.45 pt` pure-black thick borders, zero leaked LaTeX macros/underscores, and **zero text overflow inside enclosing module boxes**.
- **`--de-ai` craft & geometry gates:** checks prose bloat, `sublabel` card abuse (`>1`), postage-stamp images (`<20pt`), cloned uniform pyramid boxes (`>=4`), **node-to-node collisions**, **hollow containers (`<16%` interior fill)**, **excessive empty canvas margin (`<74%` span)**, **bubbly SaaS cards (`rx>=6.5` or `>=4` drop shadows)**, extreme dashed nesting (`depth>=4`), `>3` circular badges, manual `cv-image-proxy`, and pure box-and-arrow flowcharts.
