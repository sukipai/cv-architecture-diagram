---
name: cv-architecture-diagram
description: Use when creating, redesigning, or de-AI-ifying computer vision neural network architecture diagrams, method framework figures, Fig. 1 paradigm comparisons, or module zoom-ins for CVPR, ICCV, ECCV, NeurIPS, ICML, ICLR, IEEE TPAMI, TGRS, TIP, or IJCV papers—especially for pansharpening, image fusion (IVF/MIF), super-resolution, restoration, and 2D vision backbones.
---

# CV Architecture Diagram (v3: Lock Physics, Free the Hero Mechanism)

Author publication-grade CV diagrams (`Fig. 1` paradigms, `Fig. 2` frameworks, module zoom-ins) at exact LaTeX print width (`2 SVG units = 1 pt`), anchored on a **real reference figure** and delivered only after an **adversarial two-pass visual critique**.

## Core Craft Philosophy (80/20 Rule)

1. **Let `ArchCanvas` Lock the 20% Print Physics:** Use `ArchCanvas` for exact `venue` print width, crisp `rx=2.2–2.8` academic borders (`style="classic_ink"` default, zero drop shadows), `corner_r=0.0` sharp `90°` orthogonal arrows, `layer_stack` packed strips, `row()`/`col()`/`ortho_connect()`/`fit_group_bbox()`, and `rich_math` equations.
2. **Hand-Craft the 80% Hero Mechanism:** **NEVER** assemble the paper's core contribution purely out of generic `module_box` / `op_pill` Lego blocks. Every `Fig. 2` MUST contain **1–2 bespoke Python/SVG mechanism drawings** (`c.add('<path|polygon|circle ...>')` + `numpy`/`cv2` computed feature maps via `cv_ops.py` + `CV.rich_math` formulas) that directly visualize the paper's unique math (e.g., frequency routing fan, modality switch, Mamba scan trajectory, adaptive kernel deformation, or unfolding proximal step).
3. **Bottom-Up Snug Layout (Zero Hollow Boxes, Zero Dead Margins):** Compute rail coordinates via `c.row(...)` / `c.col(...)`, place inner nodes first, and wrap containers **bottom-up** via `c.stage_group(*c.fit_group_bbox(items, pad=(12, 24, 12, 12)), title=...)`, then calibrate `height_pt` tightly to content bounds.

## Mandatory 5-Step Two-Pass Workflow (NEVER Deliver Pass 1)

1. **Extract Reference Style DNA:** Inspect the user's reference figure (or 1–2 matched papers in [references/examples/PAPERS_GALLERY.md](references/examples/PAPERS_GALLERY.md)) via `read_file`. Lock: (a) macro/micro split skeleton, (b) `style` (`"classic_ink" | "tinted_crisp" | "white_card" | "soft_pill"` + sampled hex overrides), (c) `font_mode` (`"serif"` default), and (d) color-keyed callouts. See [references/cv-paradigms.md](references/cv-paradigms.md).
2. **Compute Real CV Visuals (`scripts/cv_ops.py`):** Use `CV.load_sample_image("remote_urban"|"remote_coast"|"natural"|"pan"|"ir")` (never fake vector houses) with `CV.derive_pan_lrms_hrms`, `CV.spectral_slab`, `CV.wavelet_subband_stack`, `CV.multiscale_pool_strip`, `CV.compute_fft_spectrum`, `CV.compute_highpass_residual`, and `CV.render_numbered_patch_grid`. Keep primary image tiles `>= 20 pt` (`>= 40` SVG units).
3. **Author `v1_draft.svg` & Pass Hard Geometry Audit:** Per [references/primitives-catalog.md](references/primitives-catalog.md), draw packed `layer_stack` ops, bespoke SVG hero schematics, and `CV.rich_math` equations. Render & audit:
   ```bash
   python3 ~/.gemini/config/skills/cv-architecture-diagram/scripts/render_and_audit.py \
     v1_draft.svg --venue cvpr --layout double --dpi 300 --strict --de-ai
   ```
   *(All checks—exact width, `>=5.5pt` font, zero leaked LaTeX/underscores, zero text overflow inside boxes, zero node collisions, zero hollow containers, zero dead margins, zero bubbly `rx>=6.5` SaaS cards—must pass with `0` warnings.)*
4. **Adversarial Visual Critique (Mandatory Pass-1 Rejection Gate):**
   Launch a read-only critic subagent (`invoke_subagent` with `research`, passing **only** `v1_draft.png` + the chosen real paper figure—do **not** pass your drawing script; if subagents are unavailable, perform a cold side-by-side `read_file` critique). Ask the critic to act as a blunt CVPR/TGRS reviewer:
   > *"Compare `v1_draft.png` against the real paper reference. List the top 5 remaining AI/code-generated tells: (1) any module still drawn as an unopened black box instead of showing its internal math/visual mechanism, (2) unbalanced whitespace or hollow pockets, (3) awkward arrow crossings or stiff routing, (4) cheap/clashing colors or generic labels, and (5) visual density mismatch vs. the reference. Give exact coordinate/drawing fixes."*
5. **Polish to `v2_final` & Re-Verify:** Apply all 5 concrete visual fixes in a clean `v2_final` script, re-run `render_and_audit.py --strict --de-ai` (`0` warnings), visually inspect `v2_final.png` via `read_file`, and deliver **only** `v2_final` (`svg`/`pdf`/`png`).

## Red Flags — Eliminate Instant AI Tells

| AI Tell | Authentic CV Paper Fix |
| :--- | :--- |
| Delivering Pass 1 straight after `audit == 0` | Mandatory `v1_draft` → adversarial visual critic → `v2_final` loop. |
| Core innovation drawn as `module_box` Lego blocks | Author bespoke SVG `<path>`/`<polygon>` mechanism inset + `CV.rich_math` + real `cv_ops` maps. |
| `rx=6–8`, drop shadows, `corner_r=8` curvy Mermaid elbows | Use `rx=2.2–2.8`, crisp `#14171A` `0.5pt` borders, `shadow=False`, `corner_r=0.0` sharp `90°` elbows. |
| Hollow oversized dashed boxes or wasted bottom margin | Place children first via `c.row`/`c.col`, wrap tightly with `c.fit_group_bbox(...)`, trim `height_pt`. |
| English prose phrases on arrows (`"same-scale encoder guide"`) | Replace prose with math symbols (`c.math_label`/`CV.rich_math`) or visual strips (`multiscale_pool_strip`). |
