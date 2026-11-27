---
name: cv-architecture-diagram
description: Use when creating or refining computer vision neural network architecture diagrams, method framework figures, or module zoom-ins for CVPR, ICCV, ECCV, NeurIPS, ICML, ICLR, IEEE TPAMI, TGRS, TIP, or IJCV papers—especially for pansharpening, image fusion (IVF/MIF), super-resolution, restoration, and 2D vision backbones.
---

# CV Architecture Diagram

Author publication-grade CV network architecture diagrams (`Fig. 1` paradigm comparisons, `Fig. 2` frameworks, and module zoom-ins) with exact LaTeX print geometry (`2 SVG units = 1 pt`), modern de-AI multi-venue themes, 3D CV visual primitives, and strict visual verification.

## Routing

- **Use this skill** for CV/AI neural architectures, pansharpening/IVF/SR/restoration pipelines, Transformer/Mamba/Diffusion backbones, and module zoom-ins.
- **Do NOT use** for statistical charts, ablation bars, or curves (use `vivid-illustration-skill`), and **never** use flat engineering box templates, heavy dark purple/navy/bright-green boxes, dense multi-row clutter, neon Office palettes, or `#000` borders.

## Mandatory 5-Step Workflow

**Violating the letter of these steps violates publication quality—even under a 20-minute deadline.**

1. **Calibrate Against Real Papers First:** Lock exact `venue` + `layout` in [references/conference-themes.md](references/conference-themes.md) (`cvpr`/`iccv` `495 pt`, `icml` `486 pt`, `neurips`/`iclr` `396 pt`, `eccv` `345.8 pt`, `tpami`/`tgrs` `515.5 pt`—never collapse two venues). Pick a blueprint in [references/cv-paradigms.md](references/cv-paradigms.md) and inspect **2–3 real author-drawn figures** from the 84-figure gallery (44 pansharpening/HSI-MSI core) in [references/examples/PAPERS_GALLERY.md](references/examples/PAPERS_GALLERY.md) via `read_file` (use `specimen_icons.png`/`specimen_tensors.png` in [references/examples/INDEX.md](references/examples/INDEX.md) for API lookup only).
2. **Compose via Python Engine:** Import `ArchCanvas`, `tensors`, and `icons` from `~/.gemini/config/skills/cv-architecture-diagram/scripts/` (fallback: `scripts/`) per [references/primitives-catalog.md](references/primitives-catalog.md). Use 2–4 semantic hues, academic silhouettes (`trapezoid_box`, `bowtie_box`, `white_card`, `opacity`), 3D tensors (`cuboid_3d`, `grid_cube_3d`, `unet_pyramid`), domain cards (`freq_spectrum_card`, `blur_kernel_card`, `channel_weights`), `icons.py`, real crops or scientific `image_card` proxies, `zoom_callout`, `arrow(..., style=...)`, and orthogonal entry into distinct `op_node` ports.
3. **Render & Strict-Audit:** Run:
   ```bash
   python3 ~/.gemini/config/skills/cv-architecture-diagram/scripts/render_and_audit.py \
     fig2.svg --venue cvpr --layout double --dpi 300 --strict
   ```
   Fix every warning (font `< 6.0 pt`, heavy `#000` borders, viewBox overflow, multi-page PDF) until exit `0`.
4. **Mandatory Visual QA:** Open the PDF-derived 300-DPI PNG via `read_file`. Check padding (`>= 7 pt`), heading clearance (`>= 12 pt`), orthogonal anchors, 3D shading, and icon clarity; iterate until zero flaws remain.
5. **Deliver Cleanly:** Delete `/tmp` scratch files; deliver `.pdf`, `.svg`, `.png`, and `.py`.

## Red Flags — STOP and Fix Immediately

| Shortcut / Rationalization | Required Action |
| :--- | :--- |
| *"Deadline is tight—hand-code raw SVG."* | Use `ArchCanvas` + `tensors` + `icons`; faster and avoids bloated one-off SVG. |
| *"CVPR (`495 pt`), ICML (`486 pt`), and TGRS (`515.5 pt`) are close."* | Lock exact venue width and theme (`rx 4.5–6.0`, zero `#000` borders). |
| *"Skip real-paper inspection or imitate web-UI cards."* | Inspect 2–3 figures in `PAPERS_GALLERY.md`; keep 2–4 hues + 25–35% whitespace. |
| *"Flat boxes or inline base64 PNG rasters are fine."* | Use 3D tensors, silhouettes, domain cards, icons, `zoom_callout`, and scientific `image_card`. |
| *"Audit passed—skip `read_file` PNG review."* | Visually inspect every 300-DPI PNG and fix every overlap or tight margin. |
