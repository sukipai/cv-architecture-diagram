# cv-architecture-diagram

English · [简体中文](./README_CN.md)

An Agent Skill (for **Antigravity**, **Claude Code**, **Codex**, and any `SKILL.md`-compatible coding agent) for creating publication-grade **computer vision neural network architecture diagrams** at exact LaTeX print width across **8 top-tier AI/CV conferences and IEEE journals**.

Built specifically for **pansharpening**, **infrared/visible & multimodal image fusion (IVF/MIF)**, **super-resolution & image restoration**, **MTF physical deep unfolding**, and modern 2D vision backbones (CNN, Transformer, Mamba, Diffusion).

---

## Why This Skill?

LLM-generated architecture diagrams typically look like Tailwind or Figma SaaS dashboards—nested dashed boxes, loud rainbow connectors, circular Lucide icons, and synthetic cartoon placeholders. `cv-architecture-diagram` enforces hand-crafted Illustrator/PowerPoint academic standards from end to end:

- **Exact LaTeX Print Geometry (`2 SVG units = 1 pt`)**: Renders native single-page vector PDFs matched to each venue's exact column width (`pdfinfo`-verified), with zero scaling distortion when included in LaTeX.
- **Structure-First Workflow**: Anchors every figure to **one primary real-paper layout skeleton** from the curated 84-figure craft guide ([`PAPERS_GALLERY.md`](./references/examples/PAPERS_GALLERY.md), including 44 pansharpening/HSI-MSI figures)—locking whitespace, vertical pill rhythm, and container depth before applying color.
- **Hand-Crafted Academic Defaults**: Pure-white canvas, at most 1 level of dashed container nesting (`stage_group(fill="none")` + inline crimson `×N`), 95% dark charcoal ink (`#1F2328`) with fine arrows (`1.25px`, `junction_dot`, `⊖`), serif titles/math (`STIXGeneral`) with Greek subscripts (`Φ_θ`), real/physically-derived image inputs first, and flat-swatch legends.
- **Strict Print & De-AI Audit Gate (`--strict --de-ai`)**: Automatically checks readable print font floors (`>= 6.0 pt`), zero heavy `#000` card borders, zero `viewBox` overflow, dashed nesting depth `<= 1`, `<= 2` chromatic text/arrow hues, `<= 3` circular badge icons, and zero synthetic vector image proxies.
- **Zero Python Dependencies**: Built on Python 3.9+ standard library only—no `pip install`, no external SVG icon packs.

---

## Supported Venues

| Venue | Layouts & Exact Print Widths | Visual Style |
| :--- | :--- | :--- |
| **CVPR** | `double` `495.0 pt` · `single` `236.25 pt` | Soft borderless Morandi pastels, pure-white canvas |
| **ICCV** | `double` `495.0 pt` · `single` `236.25 pt` | Tone-on-tone tinted borders, clean multi-stream flow |
| **ECCV** | `full` `345.8 pt` · `half` `168.0 pt` | Compact LNCS single-column vertical capsules |
| **NeurIPS** | `full` `396.0 pt` · `half` `190.8 pt` | Neutral editorial cards with 1–2 muted hero accents |
| **ICML** | `double` `486.0 pt` · `single` `234.0 pt` | Cool-slate scientific palette with Okabe-Ito accents |
| **ICLR** | `full` `396.0 pt` · `half` `190.8 pt` | Airy pale cards and crisp sequence/token diagrams |
| **IEEE TPAMI** | `double` `515.5 pt` · `single` `252.0 pt` | Ultra-pale / white cards with refined colored strokes |
| **IEEE TGRS** | `double` `515.5 pt` · `single` `252.0 pt` | Remote-sensing spatial-spectral pastel hierarchy |

---

## Built-in Vector Primitives

### 14 CV 3D Tensor, Frequency, MTF & Silhouette Primitives

`scripts/tensors.py` and `scripts/canvas.py` provide anchor-based primitives (`cuboid_3d`, `grid_cube_3d`, `feature_stack`, `unet_pyramid`, `freq_spectrum_card`, `blur_kernel_card`, `channel_weights`, `patch_grid`, `masked_grid`, `token_strip`, `isometric_grid`, `attention_matrix`, `noise_map`, `image_card`, `zoom_callout`, `trapezoid_box`, `bowtie_box`, `panel_box`, `junction_dot`, and semantic connectors).

![CV 3D Tensor, Domain & Silhouette Primitives](./references/examples/specimen_tensors.png)

### 30 On-Demand Pure-SVG Micro-Icons

`scripts/icons.py` includes 30 self-contained 24×24 vector micro-icons (`outline` preferred; `badge` opt-in). Use sparingly—primarily borderless `snowflake`/`flame` or `lock`/`unlock` indicators when distinguishing frozen vs. trainable branches.

![CV Architecture Micro-Icon Library](./references/examples/specimen_icons.png)

---

## Quick Start

### Requirements

- **Python 3.9+** (standard library only)
- **Google Chrome** or **Chromium** (headless exact-width vector PDF export)
- **Poppler** (`pdftoppm`, `pdfinfo` — e.g., `brew install poppler` on macOS or `apt install poppler-utils` on Ubuntu)
- **ImageMagick** (`magick`, optional — for deriving aligned `PAN`/`LRMS`/`LMS`/`HRMS` crops or cropping PDF figures)

### Installation

Choose the directory matching your coding agent:

```bash
# Antigravity
git clone https://github.com/sukipai/cv-architecture-diagram.git \
  ~/.gemini/config/skills/cv-architecture-diagram

# Claude Code
git clone https://github.com/sukipai/cv-architecture-diagram.git \
  ~/.claude/skills/cv-architecture-diagram

# Codex
git clone https://github.com/sukipai/cv-architecture-diagram.git \
  ~/.agents/skills/cv-architecture-diagram
```

### Verify Installation

```bash
python3 scripts/test_cv_arch.py -v
```

Runs all **29** unit and end-to-end Chrome PDF rendering tests (including `--de-ai` audit checks and exact `pdfinfo` print-width verification across venues).

---

## Usage

### 1. Ask Your Agent Directly

> *"Use `cv-architecture-diagram` to draw an IEEE TGRS double-column Fig. 2 framework diagram for the dual-stream pansharpening network in `models/net.py`. Anchor the layout skeleton on `FDMamba` / `ARNet`, embed my real sample images `data/pan.png` and `data/lrms.png`, and export `.pdf`, `.svg`, and 300-DPI `.png` to `figures/fig2/`."*

### 2. Render & Audit Any Generated SVG

```bash
python3 scripts/render_and_audit.py figures/fig2.svg \
  --venue tgrs --layout double --dpi 300 --strict --de-ai
```

### 3. Populate a Local Real-Paper Visual Gallery (Optional)

> **Copyright Notice:** Third-party paper figures (`references/examples/papers/*`) are intentionally excluded from this public repository to respect original authors' and publishers' copyrights. The complete curated metadata, arXiv IDs, and design breakdowns are provided in [`references/examples/PAPERS_GALLERY.md`](./references/examples/PAPERS_GALLERY.md).

Use the bundled helper to extract and register reference figures locally from your own PDFs or open arXiv preprints:

```bash
# From a local PDF
python3 scripts/fetch_arxiv_figures.py \
  --pdf /path/to/paper.pdf --pages 2 --tag my_pan_fig2 \
  --venue tgrs --paradigm "Pansharpening" --notes "Dual-stream frequency Mamba"

# From an open arXiv preprint
python3 scripts/fetch_arxiv_figures.py \
  --arxiv 2503.00467 --pages 3 --tag cvpr25_pan_arnet \
  --venue cvpr --paradigm "Pansharpening" --notes "White-card colored-stroke U-Net"
```

---

## Repository Structure

```text
cv-architecture-diagram/
├── SKILL.md                              # Concise agent entry point (<500 words)
├── README.md                             # English documentation
├── README_CN.md                          # Chinese documentation
├── LICENSE                               # MIT License
├── references/
│   ├── conference-themes.md              # 8-venue print dimensions, palettes & typography
│   ├── cv-paradigms.md                   # 5 CV fusion/SR/MTF/backbone layout blueprints
│   ├── primitives-catalog.md             # Full API reference for canvas, icons, tensors & CLI
│   └── examples/
│       ├── INDEX.md                      # Gallery & API catalog index
│       ├── PAPERS_GALLERY.md             # Visual-craft breakdown of 84 landmark paper figures
│       ├── specimen_tensors.png          # Self-rendered 14-primitive & silhouette catalog
│       ├── specimen_icons.png            # Self-rendered 30-icon vector catalog
│       └── papers/.gitkeep               # Local directory for user-harvested paper figures
└── scripts/
    ├── themes.py                         # 8 academic venue themes & exact pt widths
    ├── canvas.py                         # 5-layer ArchCanvas, silhouettes, panel_box & connectors
    ├── tensors.py                        # 14 CV 3D tensor, frequency, MTF & zoom primitives
    ├── icons.py                          # 30 pure-SVG 24×24 micro-icons (on-demand)
    ├── render_and_audit.py               # Chrome headless PDF + 300-DPI PNG + --strict --de-ai gate
    ├── build_specimens.py                # Reproducible builder for API catalog specimens
    ├── fetch_arxiv_figures.py            # Local PDF / arXiv figure extractor & registrar
    └── test_*.py                         # 29 unit & end-to-end Chrome PDF render tests
```

---

## License

All code, documentation, pure-SVG icons, tensor primitives, and self-rendered API catalog specimens (`specimen_tensors.png`, `specimen_icons.png`) are released under the [MIT License](./LICENSE).
