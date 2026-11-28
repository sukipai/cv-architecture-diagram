---
name: cv-architecture-diagram
description: Use when creating, redesigning, or de-AI-ifying computer vision neural network architecture diagrams, method framework figures, Fig. 1 paradigm comparisons, or module zoom-ins for CVPR, ICCV, ECCV, NeurIPS, ICML, ICLR, IEEE TPAMI, TGRS, TIP, or IJCV papers—especially for pansharpening, image fusion (IVF/MIF), super-resolution, restoration, and 2D vision backbones.
---

# CV Architecture Diagram

Author authentic, human-grade CV paper diagrams (`Fig. 1` paradigms, `Fig. 2` frameworks, module zoom-ins) at exact LaTeX print width (`2 SVG units = 1 pt`)—anchored on a **real reference figure** and powered by **unrestricted Python scientific/graphics code** rather than AI flowchart boxes.

## Core Principles

1. **Reference Figure Rules Style (`Venue` = Width Only):** `venue` locks physical width (`pt`) in [references/conference-themes.md](references/conference-themes.md). Visual craft—strokes (`0.5pt` `#14171A` crisp ink vs. tinted border vs. borderless), `serif` (`Times`/`STIX`) vs. `sans` labels, corner radius (`rx=0–5.5`), container hierarchy, and colors—MUST match the user's reference figure or a real anchor in [references/examples/PAPERS_GALLERY.md](references/examples/PAPERS_GALLERY.md).
2. **Unrestricted Python:** Freely combine `ArchCanvas` and `cv_ops.py` with `numpy`, `cv2`, `Pillow`, `scipy`, `matplotlib`, `magick`, and raw SVG `<path>`/`<g>` via `c.add(...)`. Compute **real visual signals** instead of toy clipart.

## Mandatory 5-Step Workflow

1. **Extract Reference Style DNA:** Inspect the user's reference figure (or 1–2 matched papers in [references/examples/PAPERS_GALLERY.md](references/examples/PAPERS_GALLERY.md)) via `read_file`. Lock: (a) macro/micro split skeleton, (b) `style` (`"classic_ink" | "tinted_crisp" | "white_card" | "soft_pill"` + sampled hex overrides), (c) `font_mode` (`"serif"` vs `"sans"`), (d) packed layer rhythm, and (e) color-keyed callouts. See [references/cv-paradigms.md](references/cv-paradigms.md).
2. **Compute Real CV Visuals (`scripts/cv_ops.py`):** From a real sample crop, compute actual intermediates via `numpy`/`cv2`/`PIL`:
   - Aligned `PAN`, pixelated `LRMS`, smooth `LMS`, `HRMS` (`derive_pan_lrms_hrms`), drawn as 3D sheared slabs (`perspective_image_slab`) or sharp `real_image_tile` (`rx=0–1.5`).
   - Real 2D FFT spectra (`compute_fft_spectrum`), Haar wavelet `LL/LH/HL/HH` sub-bands (`compute_wavelet_subbands`), high-pass residuals (`compute_highpass_residual`), heatmaps, or numbered patch grids (`render_numbered_patch_grid`).
3. **Apply True CV Visual Grammar:** Per [references/primitives-catalog.md](references/primitives-catalog.md):
   - **Pack adjacent ops (`c.layer_stack`)** tightly side-by-side (`[LN | SiLU | Conv 3×3]`, **zero arrows between adjacent ops**).
   - **Author 1–2 bespoke mechanism insets** in Python/SVG (`deformable_sampling_inset`, scan grids, 1D curves) + typeset formulas (`cv_ops.rich_math` for fractions, `\bar{A}`, `\hat{x}_H`, multi-line math).
   - Mirror the reference's 2-level containers (`tabbed_group` / `stage_group`) and color-matched callout frames.
4. **Render & Audit:**
   ```bash
   python3 ~/.gemini/config/skills/cv-architecture-diagram/scripts/render_and_audit.py \
     fig2.svg --venue cvpr --layout double --dpi 300 --strict --de-ai
   ```
5. **Visual Comparison QA:** Inspect **both** your 300-DPI PNG and the reference figure via `read_file`; refine density, alignment, and math before delivering `.pdf`, `.svg`, `.png`, and `.py`.

## Red Flags — Eliminate Instant AI Tells

| AI Flowchart / Clipart Tell | Authentic CV Paper Fix |
| :--- | :--- |
| `[LN] → [Linear] → [SiLU] → [Conv]` wired with arrows | Pack adjacent layers via `c.layer_stack(...)` with zero inner arrows. |
| Cartoon FFT stars, fake blur grids, `image_card(proxy=...)` | Compute real FFT/DWT/residuals from a real image via `cv_ops` + `numpy`/`cv2`. |
| Washed-out borderless Morandi when ref is crisp Visio/TGRS | Match the reference (`style="classic_ink"` for crisp `0.5pt` dark borders + serif text). |
| Pseudo-math text (`A_bar = exp(dA)`, `1/n`) | Render true fractions, overbars, hats, and multi-line formulas with `cv_ops.rich_math`. |
| Uniform rounded boxes across the whole canvas | Mix 3D sheared image slabs, cuboids, packed strips, and bespoke Python mechanism insets. |
