# Primitives & Engine API Catalog

Copy-ready reference for `scripts/themes.py`, `scripts/canvas.py`, `scripts/icons.py`, `scripts/tensors.py`, `scripts/render_and_audit.py`, and `scripts/fetch_arxiv_figures.py`. Zero third-party Python dependencies (Python 3.9+ stdlib only).

---

## 1. Boilerplate Import (Installed + Relative Fallback)

```python
import sys
from pathlib import Path

SKILL_SCRIPTS = Path.home() / ".gemini/config/skills/cv-architecture-diagram/scripts"
if not SKILL_SCRIPTS.exists():
    SKILL_SCRIPTS = Path(__file__).resolve().parent / "scripts"
sys.path.insert(0, str(SKILL_SCRIPTS))

from canvas import ArchCanvas
import tensors as T
from icons import render_icon, list_icons
from themes import get_theme, get_width_pt, shade_hex
```

---

## 2. `themes.py` — Multi-Conference & Journal Theme Engine (8 Venues)

- `VENUE_LAYOUTS: dict[str, dict[str, float]]` and `DEFAULT_LAYOUT: dict[str, str]` — exact `pt` widths and defaults for `cvpr`, `iccv`, `eccv`, `neurips`, `icml`, `iclr`, `tpami`, `tgrs`.
- `THEMES: dict[str, VenueTheme]` — frozen theme dataclasses (`venue`, `palette`, `strokes`, `module_rx` in `4.5–6.0`, `module_stroke_mode`, `module_stroke_width`, `shadow_enabled`, `fonts`).
- `resolve_layout(venue: str, layout: str | None = None) -> str` — resolves canonical layout key (`double`↔`full`, `single`↔`half` aliases supported).
- `get_theme(venue: str, layout: str | None = None) -> VenueTheme` — case-insensitive lookup; raises `ValueError` on unknown venue.
- `get_width_pt(venue: str, layout: str | None = None) -> float` — returns exact print width (`pt`).
- `shade_hex(hex_color: str, factor: float) -> str` — multiplies RGB channels by `factor` (clamped `[0, 255]`, e.g., `1.12` lighter, `0.85` darker).

---

## 3. `canvas.py` — `ArchCanvas` Core Builder

### Constructor & Public Attributes
```python
c = ArchCanvas(
    venue="cvpr",          # "cvpr"|"iccv"|"eccv"|"neurips"|"icml"|"iclr"|"tpami"|"tgrs"
    layout=None,           # None uses venue default ("double" or "full")
    height_pt=240.0,       # physical print height in pt (viewBox h = 2 * height_pt)
    width_pt=None,         # override print width in pt (leave None for exact venue width)
    bg=None,               # defaults to "#FFFFFF"
)
```
Public attributes: `.venue`, `.layout`, `.theme`, `.fonts`, `.width_pt`, `.height_pt`, `.w` (`2 * width_pt`), `.h` (`2 * height_pt`), `.defs`, `.layers` (strict 5-layer Z-order: `"bg"`, `"containers"`, `"connectors"`, `"nodes"`, `"labels"`).

### Standard Anchor Dict Return Schema
All placement methods (`module_box`, `trapezoid_box`, `bowtie_box`, `stage_group`, `op_node`, `legend_bar`, and all `tensors.py` primitives) return:
```python
{"x": float, "y": float, "w": float, "h": float,
 "left": (x, cy), "right": (x+w, cy), "top": (cx, y), "bottom": (cx, y+h), "center": (cx, cy)}
```

### Methods
| Method | Signature & Defaults | Behavior |
| :--- | :--- | :--- |
| `add` | `add(svg_fragment: str, layer: str = "nodes") -> None` | Appends raw SVG fragment to one of the 5 Z-order layers. |
| `resolve_color` | `resolve_color(token_or_hex: str \| None) -> str` | Resolves theme palette token (`"sky"`, `"accent"`, etc.) or hex string. |
| `resolve_stroke` | `resolve_stroke(token_or_hex: str \| None) -> str` | Resolves tone-on-tone border stroke for token or hex string. |
| `module_box` | `module_box(x, y, w, h, label, role="sky", vertical=False, hero=False, shadow=None, stroke=None, rx=None, font_pt=7.8, bold=False, status=None, icon=None, sublabel=None, layer="nodes", text_color=None, white_card=False, opacity=1.0, status_variant="compact") -> dict` | Theme-aware rounded box (`\n` multiline). `white_card=True` draws `#FFFFFF` fill + colored `1.4px` stroke (`ARNet` style). `opacity=0.35` supports `DiT`-style dimmed baselines. `status="frozen"\|"trainable"\|"locked"\|"unfrozen"` adds borderless corner icon (`status_variant="compact"`, opt-in `"badge"`). Note: `module_box` defaults to `layer="nodes"` (above `connectors`); if drawing internal sub-arrows inside a parent card, use `panel_box(...)` or pass `layer="containers"`. |
| `panel_box` | `panel_box(x, y, w, h, title=None, role="white", stroke=None, rx=None, dashed=False, fill_opacity=1.0, shadow=False, title_pos="top", title_pt=8.0, layer="containers") -> dict` | Backing card drawn on `containers` layer (strictly underneath `connectors`) so internal sub-arrows and sub-blocks stay visible on top. |
| `trapezoid_box` | `trapezoid_box(x, y, w, h, direction="right", label="", role="sky", shrink=0.22, white_card=False, hero=False, shadow=None, status=None, status_variant="compact", stroke=None, rx=None, font_pt=7.5, bold=False, opacity=1.0, vertical=False, sublabel=None, layer="nodes", text_color=None) -> dict` | Tapered trapezoid silhouette (`direction="right"\|"left"\|"up"\|"down"`) for Encoders, Decoders, Upsamplers, and MLP projections (`Pan-Mamba`, `LGTEUN`, `Text-IF`, `OSEDiff`, `BLIP-2`). Returns exact physical-edge anchor dict. |
| `bowtie_box` | `bowtie_box(x, y, w, h, label="", role="peach", waist=0.58, white_card=False, hero=False, shadow=True, status=None, status_variant="compact", stroke=None, rx=None, font_pt=7.8, bold=False, opacity=1.0, sublabel=None, layer="nodes", text_color=None) -> dict` | Hourglass/bowtie silhouette representing a Diffusion U-Net backbone (`OSEDiff` style); `waist` sets center pinch ratio. Returns exact physical-edge anchor dict. |
| `stage_group` | `stage_group(x, y, w, h, title=None, repeat=None, fill="none", stroke=None, dashed=True, rx=7.0, title_pos="top", title_pt=8.0, fill_opacity=0.65, repeat_style="inline_crimson", repeat_pos="auto", layer="containers") -> dict` | Clean dashed/solid stage enclosure (`fill="none"` pure-white default to prevent card-inside-card SaaS nesting). `repeat` defaults to borderless italic crimson `×N`/`×T` (`repeat_style="inline_crimson"`, opt-in `"pill"`), with `repeat_pos="auto"` automatically moving `repeat` to `bottom-right` if a top title would collide. |
| `arrow` | `arrow(points, color=None, stroke_width=None, dashed=None, dash=None, head=True, start_head=False, curved=False, corner_r=8.0, label=None, label_offset=(0.0, -7.0), label_pt=6.8, math_label=False, style="flow", layer="connectors") -> None` | Fine hand-crafted straight, rounded-elbow, or cubic-Bézier arrows (`marker_size=7.2` default, `11.0` for `skip_thick`). `style` presets: `"flow"` (`1.25px` charcoal spine), `"skip_thick"` (`3.4px` pale-grey `#D1D5DB`), `"gradient"` (`1.25px` muted green dashed), `"init"` (dash-dot), `"dashed"`. |
| `junction_dot` | `junction_dot(cx, cy, r=2.6, color="ink", layer="connectors") -> dict` | Crisp solid T-junction split dot at branching connector intersections. |
| `op_node` | `op_node(cx, cy, symbol="+", r=9.5, color="ink", fill="#FFFFFF", stroke_width=1.25, layer="nodes") -> dict` | Crisp circular operator node (`"+"`→⊕, `"-"`→⊖, `"*"`→⊗, `"."`→⊙, `"C"`→©, or custom Unicode like `"Σ"`). |
| `dash_dot_divider` | `dash_dot_divider(x1, y, x2, color="muted", stroke_width=1.1, layer="containers") -> None` | Publication dash-dot horizontal separator between `(a)` overview and `(b)` zoom-in. |
| `legend_bar` | `legend_bar(x=0.0, y=0.0, items=(), gap=16.0, font_pt=7.0, icon_size=15.0, variant="swatch", bg="none", stroke="mist", padding_x=10.0, padding_y=5.0, align="left", center_x=None, max_width=None, layer="labels") -> dict` | Academic horizontal legend strip (`items` = `[(color_or_op_or_icon, text), ...]`). Defaults to `QuatPanNet`/`Pan-Mamba` flat color swatches + thin-line operator circles (`+`/`-`/`*`/`C`/`.`) on pure white (`bg="none"`), with automatic gap compression & viewBox clamping so `center_x=c.w/2` never overflows. |
| `label` | `label(x, y, text, font_pt=7.8, color="ink", anchor="middle", bold=False, italic=False, font_family=None, halo=False, rotate=None, line_height=1.22, layer="labels") -> None` | Clean sans text (`\n` multiline supported; keep `font_pt >= 6.0`—enforced by `render_and_audit.py --strict`). |
| `math_label` | `math_label(x, y, expr, font_pt=7.5, color="ink", anchor="middle", italic=True, bold=False, halo=False, layer="labels") -> None` | Serif STIX math label supporting `_{sub}`, `^{sup}`, `_x`, `^2`, single-letter **Greek subscripts/superscripts** (`Φ_θ`, `f_φ`), and full Greek LaTeX macros (`\Phi`, `\Theta`, `\Psi`, `\eta`, `\nabla`, `\ominus`, `\mathbb{R}`, `\mathcal{L}`, etc.). Auto-clamps `<tspan>` sizes to `>= 6.0 pt`. |
| `to_svg` / `save` | `to_svg() -> str` / `save(path: str \| Path) -> Path` | Serializes XML SVG (`viewBox`, exact `pt` width/height, `<defs>`, 5 layers) and writes UTF-8 file. |

---

## 4. `icons.py` — 30 Pure-SVG CV Micro-Icons *(Strictly On-Demand)*

Normalized `24×24` vector paths; zero external dependencies. **Use sparingly (default: NO decorative icons)**—reserve mainly for tiny borderless `snowflake`/`flame`/`lock` indicators when frozen vs. trainable modules must be distinguished (`variant="outline"` preferred; `> 3` `"badge"` Web circles trigger a `--de-ai` warning).

```python
render_icon(
    name: str,
    x: float, y: float,
    size: float = 20.0,        # SVG units (10 pt default at 2x scale)
    variant: str = "badge",    # "badge" (circular tinted backdrop) | "outline" (clean stroke)
    color: str | None = None,  # overrides semantic foreground hex
    bg: str | None = None,     # overrides badge circle fill hex
) -> str
```
Also exports `ICON_NAMES: tuple[str, ...]` and `list_icons() -> list[str]`.

| Category | Canonical Icon Names (Total = 30) |
| :--- | :--- |
| **Parameter / State (4)** | `snowflake` (frozen), `flame` (trainable), `lock` (locked weights), `unlock` (unfrozen) |
| **Modality / Inputs (6)** | `image` (RGB/Visible), `spectrum` (LRMS/HRMS multi-band), `infrared` (Thermal IR), `video` (Multi-frame), `eye` (Perception/Semantic), `text` (Text prompt) |
| **Low-Level CV / Frequency (10)** | `fft` (2D Fourier), `wavelet` (DWT sub-bands), `highpass` (HF edge/detail), `blur_kernel` (MTF/PSF kernel), `patch_grid` (Patch/window partition), `mask` (Mask/RoI), `noise` (Gaussian noise), `sparkles` (Denoise/refine), `zoom` (SR crop/zoom), `conv` (Conv/DWConv kernel) |
| **Flow / Gating / Math (10)** | `add` (⊕ residual/injection), `mul` (⊗ gating), `concat` (© channel concat), `split` (branch split), `downsample` (↓ spatial down), `upsample` (↑ PixelShuffle/up), `gate` (Sigmoid gate), `norm` (LN/RMSNorm), `loop` (Iterative unrolling/diffusion), `loss` (Loss/supervision target) |

---

## 5. `tensors.py` — 14 CV 3D Tensor & Visual Primitives

All primitives take `canvas: ArchCanvas` first, draw onto appropriate layers, and return uniform anchor dictionaries.

| # | Function | Signature & Key Parameters | Extra Anchor Keys / Visual Details |
| :-: | :--- | :--- | :--- |
| 1 | `cuboid_3d` | `(canvas, x, y, w, h, depth=14.0, color="sky", label=None, dims=None, opacity=1.0)` | Standard anchors. Oblique 3-face 3D tensor slab (top +11% lighter, side -14% darker) + optional italic `H×W×C` dims. |
| 2 | `feature_stack` | `(canvas, x, y, w, h, count=4, dx=6.0, dy=-5.0, color="sky", label=None, dims=None, palette=None)` | Standard anchors. Staggered translucent multi-band/channel slice stack (ideal for LRMS/HRMS cubes). |
| 3 | `unet_pyramid` | `(canvas, x, y, stages=4, mode="encoder"\|"decoder", base_w=16.0, base_h=78.0, color="sky", gap=13.0, depth=12.0, labels=None, stage_colors=None)` | Standard anchors **+ `stage_anchors: list[dict]`** (one cuboid anchor per scale for horizontal skip bridges). |
| 4 | `freq_spectrum_card` | `(canvas, x, y, w, h, mode="fft"\|"wavelet"\|"highpass", label=None, color=None)` | Standard anchors. Dark-indigo 2D FFT centered star + cutoff ring, 4-quadrant DWT (`LL/LH/HL/HH`), or HF contour card. |
| 5 | `channel_weights` | `(canvas, x, y, w, h, bars=6, color="accent", vertical=True, weights=None, label=None)` | Standard anchors. Gradient mini-bars visualizing Channel/Spectral Attention weights (SE, MDTA). |
| 6 | `blur_kernel_card` | `(canvas, x, y, size=34.0, mode="mtf"\|"gaussian"\|"pixel_shuffle", label=None, color="accent")` | Standard anchors. Concentric radial MTF/PSF kernel heatmap or 4-color `2×2` sub-pixel PixelShuffle grid. |
| 7 | `patch_grid` | `(canvas, x, y, size=60.0, rows=4, cols=4, highlight=(), color="sky", highlight_color="accent", label=None, w=None, h=None)` | Standard anchors. ViT/Swin patch grid with highlighted `(row, col)` local window cells. |
| 8 | `masked_grid` | `(canvas, x, y, size=60.0, rows=4, cols=4, mask_indices=(), color="sky", label=None, w=None, h=None)` | Standard anchors. Patch grid with dashed neutral masked tiles for MAE diagrams. |
| 9 | `token_strip` | `(canvas, x, y, count=6, cell_w=12.0, cell_h=22.0, cls_token=False, palette=None, vertical=False, gap=3.0, label=None)` | Standard anchors. Colorful rounded token/sequence strip for Transformer or Mamba blocks. |
| 10 | `isometric_grid` | `(canvas, x, y, rows=4, cols=4, highlight_region=None, dots=True, cell_size=16.0, color="surface", label=None)` | Standard anchors **+ `tl`, `tr`, `br`, `bl`**. Tilted 3D isometric spatial-spectral plane (`highlight_region=(r0, c0, r1, c1, hex)`). |
| 11 | `attention_matrix` | `(canvas, x, y, size=60.0, n=5, mode="full"\|"causal"\|"diagonal", color="accent", label=None)` | Standard anchors. `n×n` soft academic attention heatmap (`QK^T`). |
| 12 | `noise_map` | `(canvas, x, y, w=56.0, h=56.0, seed=42, intensity=0.85, label="x_T", cells=12)` | Standard anchors. Deterministic pure-vector Gaussian speckle block for Diffusion SR/Fusion. |
| 13a | `image_card` | `(canvas, x, y, w, h, img_path=None, proxy="pan"\|"lrms"\|"hrms"\|"ir"\|"vi"\|"sr_hr"\|"sr_lr", stacked=0, caption=None, rx=5.5)` | Standard anchors. **Always prefer real workspace/derived photos via `img_path=`** (Base64 embedded; `stacked=3` adds multi-band depth). Vector `proxy=` is tagged `cv-image-proxy` and triggers a `--de-ai` advisory (last-resort fallback only). |
| 13b | `zoom_callout` | `(canvas, source_box, target_box, color="accent", fill_cone=True, opacity=0.13, dashed=True, direction="auto")` | Standard anchors. Translucent projection trapezoid + twin dashed guide lines from `source_box` to expanded `target_box`. |
| 14 | `grid_cube_3d` | `(canvas, x, y, w=48.0, h=48.0, depth=18.0, rows=3, cols=3, slices=3, palette=None, color="sky", label=None, dims=None)` | Standard anchors **+ `front_box`**. 3D Rubik-style partitioned channel/window tensor cube with multi-tinted sub-cells across front, top, and right faces (`LGTEUN` / `ScaleFormer` style). |

---

## 6. CLI Tools (`render_and_audit.py` & `fetch_arxiv_figures.py`)

### Exact-Width PDF/PNG Render & Static + De-AI Audit (8 Venues)
```bash
python3 ~/.gemini/config/skills/cv-architecture-diagram/scripts/render_and_audit.py \
  fig2.svg --venue cvpr --layout double --dpi 300 --strict --de-ai
# Supported --venue: cvpr | iccv | eccv | neurips | icml | iclr | tpami | tgrs
# Optional flags: --de-ai --width-pt <pt> --out-pdf <path> --out-png <path> --no-png --audit-only --no-embed-images
```
- Exports single-page exact-width vector PDF via Headless Chrome, verifies physical `pt` dimensions with `pdfinfo`, and rasterizes 300-DPI PNG via `pdftoppm -png -r 300 -singlefile`.
- Static SVG audit (`audit_svg(svg_root, width_pt, min_font_floor_pt=6.0, bounds_tolerance=2.0, de_ai=False)`) checks: (1) font size `< 6.0 pt` (`tiny_texts`), (2) heavy pure-black `#000` stroke on filled cards (`heavy_black_cards`), (3) elements escaping `viewBox` (`out_of_bounds`, ignoring `<defs>`/`<clipPath>`), (4) XML validity & `Pages: 1`.
- With `--de-ai` (recommended for every real paper figure), also enforces 4 De-AI aesthetic checks: (5) dashed container nesting depth `<= 1`, (6) chromatic accent hues on text/arrows `<= 2` (95% dark charcoal ink rule), (7) circular Web-UI badge icons (`cv-icon-badge`) `<= 3`, and (8) zero synthetic vector `image_card` proxies (`cv-image-proxy`). Exits `1` under `--strict --de-ai` on any violation.

### Reference Figure Harvester (Local PDF or arXiv)
```bash
# Local paper PDF
python3 ~/.gemini/config/skills/cv-architecture-diagram/scripts/fetch_arxiv_figures.py \
  --pdf /path/to/paper.pdf --pages 2 --tag restormer_fig2 \
  --venue CVPR --paradigm "Multi-Scale U-Net" --notes "MDTA + GDFN restoration U-Net"
# arXiv ID (when network enabled) + optional ImageMagick crop ('WxH+X+Y' or 'x,y,w,h')
python3 ~/.gemini/config/skills/cv-architecture-diagram/scripts/fetch_arxiv_figures.py \
  --arxiv 2111.09881 --pages 2 --tag restormer_fig2 --crop 1800x760+120+180 \
  --venue CVPR --paradigm "Multi-Scale U-Net" --notes "Restormer Fig. 2"
# Optional flags: --dpi 250 --out-dir <dir> --index <INDEX.md> --no-index
```
Renders 250-DPI PNGs into `references/examples/` and idempotently registers each file in `references/examples/INDEX.md` via `append_index_entry(index_path, filename, venue, paradigm, notes="")`.
