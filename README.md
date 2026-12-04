# cv-architecture-diagram

English · [简体中文](./README_CN.md)

An Agent Skill (for **Antigravity**, **Claude Code**, **Codex**, and any `SKILL.md`-compatible coding agent) for authoring authentic, human-grade **computer vision neural network architecture diagrams** at exact LaTeX print width across **8 top-tier AI/CV conferences and IEEE journals**.

Purpose-built for **pansharpening**, **infrared/visible & multimodal image fusion (IVF/MIF)**, **super-resolution & image restoration**, **MTF physical deep unfolding**, and modern 2D vision backbones (CNN, Transformer, Mamba, Diffusion).

---

## Why v3? (Zero "AI Flowchart / Clipart" Feel on Pass 1)

Most LLM-generated paper diagrams suffer from obvious AI tells: assembling generic `module_box` Lego blocks instead of drawing the paper's actual mathematical mechanism, rounded Mermaid-style connectors, bubbly SaaS shadows/corners, hollow dashed boxes, and shipping the rough Pass-1 draft without visual critique.

`cv-architecture-diagram` v3 eliminates AI feel through three principles:

1. **80/20 Craft Rule (Lock Physics, Free the Hero Mechanism)**: `ArchCanvas` locks the 20% print physics (`venue` width, crisp `rx=2.2–2.8` academic strokes, `corner_r=0.0` sharp `90°` elbows, bottom-up `fit_group_bbox`, `row`/`col`), while **requiring 1–2 bespoke Python/SVG mechanism drawings** (`c.add('<path|polygon ...>')` + `cv_ops.py` computed visuals + `rich_math`) for every paper's core contribution.
2. **Real Domain Assets & Signal Processing (`cv_ops.py` + `numpy` / `cv2`)**: Real bundled satellite & natural image patches (`references/assets/`) replace synthetic clipart, powering real 2D FFT spectra, Haar DWT sub-bands, high-pass residuals, and 3D perspective slabs alongside `rich_math` equations.
3. **Mandatory Two-Pass Adversarial Critique & Geometry Auditor**: Every diagram goes through `v1_draft` → independent visual review against a matched real paper in [`PAPERS_GALLERY.md`](./references/examples/PAPERS_GALLERY.md) → `v2_final`, guarded by `render_and_audit.py` checks for box-text overflow, node collisions, hollow containers, and dead canvas margins.

---

## Supported Venues (Exact Physical Print Widths)

| Venue | Layouts & Exact Print Widths | Physical Dimensions |
| :--- | :--- | :--- |
| **CVPR / ICCV** | `double` `495.0 pt` · `single` `236.25 pt` | `6.875 in` / `3.281 in` |
| **ECCV** | `full` `345.8 pt` · `half` `168.0 pt` | `12.2 cm` / `5.93 cm` |
| **NeurIPS / ICLR** | `full` `396.0 pt` · `half` `190.8 pt` | `5.5 in` / `2.65 in` |
| **ICML** | `double` `486.0 pt` · `single` `234.0 pt` | `6.75 in` / `3.25 in` |
| **IEEE TPAMI / TGRS** | `double` `515.5 pt` · `single` `252.0 pt` | `7.16 in` / `3.50 in` |

---

## Quick Start

### Requirements

- **Python 3.9+** with **`numpy`** + **`opencv-python` (`cv2`)** or **`Pillow`** (optional: `scipy`, `matplotlib` for custom plots)
- **Google Chrome** or **Chromium** (headless exact-width vector PDF + native HTML/MathML equation rendering)
- **Poppler** (`pdftoppm`, `pdfinfo` — `brew install poppler` on macOS or `apt install poppler-utils` on Ubuntu)

### Verify Installation

```bash
python3 scripts/test_cv_arch.py -v
```

### Render & Audit Any Generated SVG

```bash
python3 scripts/render_and_audit.py figures/fig2.svg \
  --venue tgrs --layout double --dpi 300 --strict --de-ai
```

---

## License

Released under the [MIT License](./LICENSE).
