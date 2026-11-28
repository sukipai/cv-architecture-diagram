# Primitives, `cv_ops` Scientific Toolkit & Engine API Catalog

Reference for `scripts/cv_ops.py` (**real Python image/frequency/math engine**), `scripts/canvas.py` (**open reference-configurable SVG substrate**), `scripts/themes.py`, `scripts/tensors.py`, `scripts/icons.py`, and `scripts/render_and_audit.py`.

> **Unrestricted Python Principle:** `ArchCanvas` is an **open SVG coordinate substrate (`2 SVG units = 1 pt`)**, NOT a closed DSL. Always feel free to compute custom feature maps, curves, kernels, and vector geometry using `numpy`, `cv2`, `Pillow`, `scipy`, `matplotlib`, and raw SVG fragments via `c.add(svg_str, layer="nodes"|"connectors"|"containers"|"labels")`.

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

## 2. `cv_ops.py` — Real Image, Frequency, Wavelet, Residual & Typeset Math Engine *(Primary)*

Uses `numpy` + `cv2` (or `Pillow`) to compute **real domain visuals** directly from an input image and embed them cleanly into `ArchCanvas`:

| Function | Signature & Key Parameters | Purpose / CV Paper Style |
| :--- | :--- | :--- |
| `load_image_rgb` | `(path, size=None) -> np.ndarray` | Loads PNG/JPG/TIF/`.npy` as `H×W×3` `uint8` RGB array. |
| `derive_pan_lrms_hrms` | `(img_or_path, ratio=4, mtf_sigma=1.6) -> dict` | Physically derives aligned `"pan"` (grayscale), `"lrms"` (MTF-blurred + pixelated coarse grid), `"lms"` (smooth bicubic $L^U$), and `"hrms"`. |
| `compute_fft_spectrum` | `(img_or_path, cmap="viridis", gamma=0.78) -> np.ndarray` | Computes real centered 2D log-magnitude FFT spectrum (`HFIN` / Fourier branch style). |
| `compute_wavelet_subbands` | `(img_or_path, detail_gain=3.6, cmap_detail="gray") -> dict` | Computes real 2D Haar DWT returning `{"composite", "LL", "LH", "HL", "HH"}` (`FDMamba` / `WFANet` style). |
| `compute_highpass_residual` | `(img_or_path, sigma=2.0, mode="edge_dark"\|"signed_diverging"\|"abs_heat", gain=4.2) -> np.ndarray` | Computes real $x_H = I - G_\sigma * I$ high-pass structure (`"edge_dark"` matches `FDMamba` $x_H$; `"signed_diverging"` matches `FMG-Pan` blue-white-red detail maps). |
| `compute_feature_heatmap` | `(img_or_path, alpha=0.54, cmap="turbo") -> np.ndarray` | Overlays spatial activation heatmap onto the real image patch. |
| `perspective_image_slab` | `(canvas, x, y, w, h, img_or_path, shear_y=-0.18, slices=1, slice_dx=3.2, slice_dy=-2.8, border_color="#14171A", label=None, math_caption=False) -> dict` | **3D oblique sheared real image / multi-band spectral slab** (`FDMamba` / `ARNet` style) with sharp corners and stacked dark spectral slices (`slices=4` for `LRMS`/`L^U`/`HRMS`). |
| `real_image_tile` | `(canvas, x, y, w, h, img_or_path, rx=1.2, border="#1A1D21", stacked=0, label=None, math_caption=False, inline_tag=None) -> dict` | Sharp-cornered (`rx=1.2`) embedded `np.ndarray` or file feature tile with optional top-left `inline_tag` (e.g. `"x_H"`). |
| `render_numbered_patch_grid` | `(canvas, x, y, w, h, img_or_path, rows=4, cols=4, show_numbers=True, order=None, label=None) -> dict` | Slices a real image into a numbered `4×4` (`1..16`) patch grid (`FDMamba` `FGMB` style). |
| `deformable_sampling_inset` | `(canvas, x, y, w, h, img_or_path, mode="regular"\|"rotated", angle_deg=28.0) -> dict` | Real blurred patch overlaid with regular `3×3` grid vs. rotated/deformable kernel offsets + $\theta$ arc (`FDMamba` `DSCB` style). |
| `rich_math` | `(canvas, x, y, w, h, lines, font_pt=7.4, color="ink", bg=None, border=None, rx=5.0, align="center") -> dict` | **True publication math** via SVG `<foreignObject>` rendered natively by Chrome PDF—supports `\frac{a}{b}`, `\bar{A}`, `\hat{x}_H`, `\tilde{F}`, `\mathbf{I}`, `\color{#C92A2A}{F}`, subscripts/superscripts, and multi-line equation blocks! |
| `encode_png_data_uri` | `(img_or_path) -> str` | Encodes any `np.ndarray` (including custom `matplotlib` figures or `cv2` drawings!) to `data:image/png;base64,...` for custom SVG `<image>` embedding. |

---

## 3. `canvas.py` — `ArchCanvas` Open Reference-Configurable Builder

### Constructor (Decoupled Venue Width + Reference Style)
```python
c = ArchCanvas(
    venue="tgrs",               # "cvpr"|"iccv"|"eccv"|"neurips"|"icml"|"iclr"|"tpami"|"tgrs" (width ONLY)
    layout="double",            # "double"|"single"|"full"|"half"
    height_pt=275.0,            # physical print height in pt (viewBox h = 2 * height_pt)
    style="classic_ink",        # "classic_ink" | "tinted_crisp" | "white_card" | "soft_pill" | dict | None
    palette={"mat_cream": "#FFF9EB"},   # custom hex fills sampled from reference figure
    strokes={"hero_blue": "#1D5FA7"},   # custom hex borders sampled from reference figure
    font_mode="serif",          # "serif" (Times/STIX module text) | "sans" (Helvetica/Arial) | None
    module_rx=3.6,              # override default corner radius (use 0–2 for sharp boxes, 3.5–5.5 for pills)
    stroke_mode="ink",          # "ink" (#14171A crisp dark border) | "tinted" | "white_card" | "none"
    stroke_width=1.05,          # SVG units (~0.52 pt print stroke)
)
```

### Core Methods (All placement methods return standard `{"x","y","w","h","left","right","top","bottom","center"}` anchors)

| Method | Key Signature & CV Usage |
| :--- | :--- |
| `layer_stack` | `layer_stack(x, y, layers=[("LayerNorm","lavender"), ("SiLU","mint"), ("Conv 3×3","mist")], orientation="horizontal"\|"vertical", strip_w=24.0, strip_h=82.0, gap=3.5, spine=False, ...) -> dict` — **Crucial De-AI primitive:** packs sequential layers tightly side-by-side with **zero Mermaid arrows** between adjacent ops; returns `anc["items"][i]` for individual layer taps. |
| `tabbed_group` | `tabbed_group(x, y, w, h, title, role="sky", tab_style="top_banner"\|"floating_pill", fill=None, stroke=None, dashed=True, italic_title=False, ...) -> dict` — Draws `FDMamba` top-banner modules (`tab_style="top_banner"`) or `S2BNet` centered floating-pill zoom frames (`tab_style="floating_pill"`). |
| `module_box` | `module_box(x, y, w, h, label, role="sky", vertical=False, hero=False, stroke=None, stroke_width=None, rx=None, font_pt=7.8, bold=False, italic=False, text_color=None, white_card=False, opacity=1.0, status=None)` — Styled single module/pill. |
| `panel_box` | `panel_box(x, y, w, h, title=None, role="white", stroke=None, dashed=False, ...)` — Container-layer backing mat underneath `connectors`. |
| `stage_group` | `stage_group(x, y, w, h, title=None, repeat=None, fill="none", stroke=None, dashed=True, ...)` — Outer dashed/solid stage frame (`fill="mat_cream"` or `"none"`) with optional `×N` marker. |
| `trapezoid_box` / `bowtie_box` | Tapered encoder/decoder/MLP trapezoid (`direction="right"\|"left"\|"up"\|"down"`) and Diffusion U-Net hourglass silhouette. |
| `arrow` / `junction_dot` / `op_node` | Orthogonal rounded-elbow or Bézier arrows (`style="flow"\|"skip_thick"\|"gradient"\|"init"\|"dashed"`), solid `junction_dot(cx, cy)` T-splits, and `op_node(cx, cy, "+"\|"-"\|"*"\|"."\|"C")`. |
| `legend_bar` / `dash_dot_divider` | Flat-swatch + thin-operator academic legend (`legend_bar`) and `— · —` tier divider. |
| `label` / `math_label` / `add` | Single/multiline text, inline Unicode/sub/sup/accent math (`\hat{x}`, `\bar{A}`, `\Phi_\theta`), and `c.add(raw_svg, layer=...)` for custom Python-generated SVG graphics. |

---

## 4. `tensors.py` & `icons.py` — Geometric 3D Tensors & Sparse State Indicators

- **Recommended geometric primitives in `tensors.py`:** `cuboid_3d`, `grid_cube_3d` (3D Rubik partitioned tensor), `unet_pyramid`, `feature_stack`, `token_strip`, `patch_grid`, `masked_grid`, `isometric_grid`, `channel_weights`, `attention_matrix`, `zoom_callout`, and `image_card(..., img_path=...)`.
- **Fallback-only synthetic cards (avoid when `cv_ops` can compute from real images):** `freq_spectrum_card`, `blur_kernel_card`, `noise_map`, and `image_card(proxy=...)`.
- **`icons.py` (`render_icon`):** Reserve strictly for compact `outline` state indicators (`snowflake`, `flame`, `lock`, `unlock`)—never scatter `badge` web circles as network nodes.

---

## 5. CLI Renderer & Print/Craft Auditor (`render_and_audit.py`)

```bash
python3 ~/.gemini/config/skills/cv-architecture-diagram/scripts/render_and_audit.py \
  fig2.svg --venue tgrs --layout double --dpi 300 --strict --de-ai
```
- Exports exact-width single-page vector PDF via Headless Chrome (preserving vector text, SVG paths, `<foreignObject>` `rich_math` equations, and embedded high-res rasters) + 300-DPI PNG via `pdftoppm`.
- **`--strict` checks physical print readiness:** exact `pdfinfo` page width & `Pages: 1`, `>= 5.5 pt` font legibility, zero `viewBox` clipping, and zero clumsy `>= 1.5 pt` thick black card borders (**crisp `0.4–1.2 pt` fine dark borders pass cleanly**).
- **`--de-ai` catches genuine AI diagram smells:** synthetic `cv-image-proxy` clipart, `> 3` circular Web-UI icon badges, extreme `>= 4` dashed nesting, and pure box-and-arrow flowcharts lacking real images/3D tensors/`layer_stack`.
