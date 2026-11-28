# cv-architecture-diagram

English · [简体中文](./README_CN.md)

An Agent Skill (for **Antigravity**, **Claude Code**, **Codex**, and any `SKILL.md`-compatible coding agent) for authoring authentic, human-grade **computer vision neural network architecture diagrams** at exact LaTeX print width across **8 top-tier AI/CV conferences and IEEE journals**.

Purpose-built for **pansharpening**, **infrared/visible & multimodal image fusion (IVF/MIF)**, **super-resolution & image restoration**, **MTF physical deep unfolding**, and modern 2D vision backbones (CNN, Transformer, Mamba, Diffusion).

---

## Why v2? (Zero "AI Flowchart / Clipart" Feel)

Most LLM-generated paper diagrams suffer from obvious AI tells: uniform rounded boxes wired like Mermaid flowcharts (`[LN] → [SiLU] → [Conv]`), fake glowing cartoon icons instead of real feature maps, simplified pseudo-math, and homogenized Morandi web palettes that ignore real CV papers.

`cv-architecture-diagram` v2 eliminates AI feel through three principles:

1. **Reference-First Style Cloning (`Venue` = Width Only)**: `venue` locks exact physical LaTeX print width (`2 SVG units = 1 pt`), while strokes (crisp `0.5pt` `#14171A` Visio/Illustrator ink, saturated tinted borders, white cards, or borderless capsules), serif (`Times New Roman` / `STIX`) vs. sans typography, container hierarchy, and colors are cloned directly from your chosen reference figure (or one of the **84 curated real-paper figures** in [`PAPERS_GALLERY.md`](./references/examples/PAPERS_GALLERY.md)).
2. **Unrestricted Full-Stack Python (`cv_ops.py` + `numpy` / `cv2` / `PIL` / `matplotlib`)**: Instead of restricting Python to toy vector clipart, `scripts/cv_ops.py` computes **real 2D FFT spectra**, **real 2D Haar wavelet `LL/LH/HL/HH` sub-bands**, **real high-pass/Sobel residuals**, **3D perspective-sheared multi-band image slabs**, **numbered patch grids**, **deformable sampling insets**, and **native vector multi-line/fractional equations (`rich_math`)**.
3. **Authentic CV Visual Grammar (`layer_stack` & `tabbed_group`)**: Packs sequential neural ops tightly side-by-side without Mermaid arrow clutter, supports 2–3 level hierarchical banners/floating-pill zoom containers (`FDMamba` / `PAN-Crafter` / `S2BNet` style), and audits physical print quality without false positives on real CV paper conventions.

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
