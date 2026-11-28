---
name: cv-architecture-diagram
description: Use when creating, redesigning, or de-AI-ifying computer vision neural network architecture diagrams, method framework figures, Fig. 1 paradigm comparisons, or module zoom-ins for CVPR, ICCV, ECCV, NeurIPS, ICML, ICLR, IEEE TPAMI, TGRS, TIP, or IJCV papers—especially for pansharpening, image fusion (IVF/MIF), super-resolution, restoration, and 2D vision backbones.
---

# CV Architecture Diagram

Author authentic, human-grade CV paper diagrams (`Fig. 1` paradigms, `Fig. 2` frameworks, module zoom-ins) at exact LaTeX print width (`2 SVG units = 1 pt`)—anchored on a **real reference figure** and powered by **unrestricted Python scientific/graphics code** rather than AI flowchart cards.

## Core Principles

1. **Reference Figure Rules Style (`Venue` = Width Only):** `venue` locks physical width (`pt`) in [references/conference-themes.md](references/conference-themes.md). Academic serif (`Times New Roman` / `STIXGeneral`), regular `400/500` font weights, and slender `5.6` arrow markers are default; match strokes (`0.5pt` `#14171A` crisp ink vs. tinted border vs. borderless), corner radius (`rx=0–5.5`), and colors to the user's reference figure or [references/examples/PAPERS_GALLERY.md](references/examples/PAPERS_GALLERY.md).
2. **Unrestricted Python & Visual Data:** Freely combine `ArchCanvas` and `cv_ops.py` with `numpy`, `cv2`, `Pillow`, `scipy`, `matplotlib`, `magick`, and raw SVG `<path>`/`<g>` via `c.add(...)`. Never write prose text boxes to explain multi-scale or frequency ops—render the actual signal.

## Mandatory 5-Step Workflow

1. **Extract Reference Style DNA:** Inspect the user's reference figure (or 1–2 matched papers in [references/examples/PAPERS_GALLERY.md](references/examples/PAPERS_GALLERY.md)) via `read_file`. Lock: (a) macro/micro split skeleton (macro spine = resolution/topology hierarchy; zoom-ins = internal operator mechanics), (b) `style` (`"classic_ink" | "tinted_crisp" | "white_card" | "soft_pill"` + sampled hex overrides), (c) `font_mode` (default `"serif"`, or `"sans"` only if reference uses sans), and (d) color-keyed callouts. See [references/cv-paradigms.md](references/cv-paradigms.md).
2. **Compute Real CV Visuals (`scripts/cv_ops.py`):** Keep primary input/output image tiles `>= 20 pt` (`>= 40` SVG units):
   - Multi-band inputs/outputs via `CV.spectral_slab` (orthogonal sharp rect + soft `#C8DDF2/#D6EAD8/#F7DFC6` band slices) or `CV.perspective_image_slab` (3D oblique slabs) from `CV.derive_pan_lrms_hrms`.
   - Independent wavelet sub-band columns (`CV.wavelet_subband_stack`), stepped visual downsampling pyramids (`CV.multiscale_pool_strip`), real 2D FFT (`CV.compute_fft_spectrum`), high-pass residuals (`CV.compute_highpass_residual`), and numbered patch grids (`CV.render_numbered_patch_grid`).
3. **Apply True CV Visual Grammar:** Per [references/primitives-catalog.md](references/primitives-catalog.md):
   - **Default to `-90°` vertical capsules (`c.op_pill` & `c.layer_stack`)** for horizontal-flow operators (`[LN | SiLU | Conv 3×3]`, **zero arrows between adjacent ops**; never wide flat SaaS buttons or two-line `sublabel` cards).
   - **Tuck compact multi-column legends into corner pockets** via `c.legend_card(x, y, w, items, cols=3)` instead of full-width bottom footer bars.
   - **Author bespoke mechanism insets + true equations:** `CV.deformable_sampling_inset`, scan trajectories, and `CV.rich_math` (fractions, `\bar{A}`, `\hat{x}_H`). Never pass raw LaTeX/underscores (`C_ms`, `\frac{`) to `c.label`; use `c.math_label` or `CV.rich_math`.
4. **Render & Strict Anti-AI Audit:**
   ```bash
   python3 ~/.gemini/config/skills/cv-architecture-diagram/scripts/render_and_audit.py \
     fig2.svg --venue cvpr --layout double --dpi 300 --strict --de-ai
   ```
   *(All 5 independent gates—prose bloat, leaked LaTeX/underscores, horizontal button bias, `sublabel` card abuse, postage-stamp `<20pt` images & cloned uniform pyramid boxes—must pass with `0` warnings.)*
5. **Visual Comparison QA & Mandatory Self-Reject Checklist:** Inspect **both** your 300-DPI PNG and the reference figure via `read_file`. **If ANY of the 4 checks below is YES, reject your draft and redraw before delivering:**
   - [ ] **Prose / Text-Card Bloat:** Does any node or skip arrow contain explanatory English phrases (`>= 5` words or `> 26` chars, e.g., `"same-scale encoder guide"`) or text-only explanation cards? *(Delete prose; draw math symbols or `multiscale_pool_strip` / `wavelet_subband_stack`.)*
   - [ ] **Unopened Black Boxes in Zoom-Ins:** Do `(a)/(b)` zoom-in subfigures still contain solid black-box cards instead of opening them into dashed `stage_group`/`tabbed_group` frames with internal `op_pill` / `layer_stack` strips and `op_node` (`⊕`/`⊗`) gates?
   - [ ] **Wide Horizontal Flowchart Buttons:** Are horizontal-flow operators drawn as wide flat boxes (`w > 1.35h`) instead of `-90°` narrow vertical pills (`c.op_pill` / `c.layer_stack`)?
   - [ ] **Redundant Macro/Micro Granularity:** Do the macro backbone and zoom-in subfigures repeat the exact same box sequence at the same granularity? *(Macro backbone must show stepped multi-scale topology; zoom-ins must open internal mechanisms.)*

## Red Flags — Eliminate Instant AI Tells

| AI Flowchart / SaaS UI Tell | Authentic CV Paper Fix |
| :--- | :--- |
| Wide horizontal buttons (`w > 1.35h`) or two-line `sublabel` cards | Use `-90°` vertical `c.op_pill(...)` and `c.layer_stack(...)`; open modules with `stage_group`. |
| English phrases on arrows/cards (`"Global Spectral Residual..."`) | Replace prose with math (`c.math_label` / `CV.rich_math`) or visual strips (`CV.multiscale_pool_strip`). |
| Postage-stamp `< 20pt` thumbnails or `2×2` tiny wavelet thumbnails | Use `>= 20pt` (`>= 40` SVG units) `CV.spectral_slab` and `CV.wavelet_subband_stack`. |
| Cloned identical-height dashed boxes across U-Net pyramid stages | Step stage heights progressively by spatial resolution (`H → H/2 → H/4`). |
| Full-width webpage footer legend at bottom of canvas | Embed compact multi-column `c.legend_card(..., cols=3)` inside an empty corner pocket. |
