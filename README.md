# `cv-architecture-diagram`

An Agent Skill (compatible with **Antigravity**, **Claude Code**, **Codex**, and any `SKILL.md`-compatible agent) for authoring publication-grade, modern **computer vision neural network architecture diagrams** across **8 top-tier AI/CV conferences and journals**.

面向计算机视觉顶会与顶刊（**CVPR / ICCV / ECCV / NeurIPS / ICML / ICLR / IEEE TPAMI / IEEE TGRS**）的现代网络框架图绘制 Skill，重点深耕 **Pansharpening（全色锐化）、IVF/多模态图像融合、超分与图像恢复（SR/Restoration）、MTF 物理深度展开** 及通用 2D CV 主干网络。

---

## Visual Primitive Catalogs / 矢量原语与图标图鉴

Zero external SVG/icon dependencies and zero third-party `pip` packages — pure Python 3.9+ stdlib SVG generation paired with Headless Chrome exact-width vector PDF export and Poppler 300-DPI PNG inspection.

### 30 Pure-SVG CV Micro-Icons (`scripts/icons.py`)
![CV Architecture Micro-Icon Library](./references/examples/specimen_icons.png)

### 14 CV 3D Tensor, Frequency, MTF & Silhouette Primitives (`scripts/tensors.py` & `scripts/canvas.py`)
![CV 3D Tensor, Domain & Silhouette Primitives](./references/examples/specimen_tensors.png)

---

## Key Features / 核心特性

- **8 Exact Physical-Width Venue Presets (`2 SVG units = 1 print pt`)** — exports native LaTeX-width vector PDFs with zero scaling distortion and modern rounded academic styling (`rx = 4.5–6.0`, zero heavy `#000` system-box borders):

  | Venue | Layouts & Exact Print Widths (`pt`) | Aesthetic Archetype |
  | :--- | :--- | :--- |
  | **`cvpr`** | `double` `495.0 pt` / `single` `236.25 pt` | Borderless Morandi soft pastels + dashed stage groups |
  | **`iccv`** | `double` `495.0 pt` / `single` `236.25 pt` | Crisp tone-on-tone tinted borders + vibrant multi-stream |
  | **`eccv`** | `full` `345.8 pt` / `half` `168.0 pt` | Compact LNCS single-column vertical capsules |
  | **`neurips`** | `full` `396.0 pt` / `half` `190.8 pt` | Airy neutral cards + 1–2 bold hero accents |
  | **`icml`** | `double` `486.0 pt` / `single` `234.0 pt` | Modern cool-slate scientific + Okabe-Ito accents |
  | **`iclr`** | `full` `396.0 pt` / `half` `190.8 pt` | Airy translucent cards + colorful token sequences |
  | **`tpami`** | `double` `515.5 pt` / `single` `252.0 pt` | Crisp white/pale cards + refined colored strokes |
  | **`tgrs`** | `double` `515.5 pt` / `single` `252.0 pt` | Remote-sensing spatial/spectral pastel hierarchy |

- **30 Handcrafted 24×24 Pure-SVG Micro-Icons (`badge` & `outline`)**: `snowflake` (frozen), `flame` (trainable), `lock`, `unlock`, `spectrum`, `infrared`, `fft`, `wavelet`, `highpass`, `blur_kernel`, `patch_grid`, `noise`, `conv`, `gate`, `loop`, `loss`, etc.
- **14 Low-Level CV & 3D Tensor Primitives + Academic Silhouettes**: `cuboid_3d`, `grid_cube_3d` (Rubik partitioned tensor), `feature_stack`, `unet_pyramid`, `freq_spectrum_card` (`fft`/`wavelet`/`highpass`), `blur_kernel_card` (`mtf`/`gaussian`/`pixel_shuffle`), `channel_weights`, `patch_grid`, `masked_grid`, `token_strip`, `isometric_grid`, `attention_matrix`, `noise_map`, `image_card` (Base64 real samples or scientific proxies), `zoom_callout`, plus `trapezoid_box`, `bowtie_box`, `white_card`, `opacity` hierarchy, and semantic arrows (`flow`, `skip_thick`, `gradient`, `init`).
- **Hand-Crafted Illustrator Restraint & De-AI Auditor (`--strict --de-ai`)**: Defaults to pure-white canvas (`stage_group(fill="none")` + inline crimson `×N`), fine arrows (`1.25px`, `7.2` head, `junction_dot`, `op_node("-")`), `panel_box` for nested sub-arrows, flat-swatch `legend_bar`, Greek subscripts (`Φ_θ`), and real-image-first guidance. `--strict --de-ai` verifies `min_font >= 6.0 pt`, zero `#000` heavy cards, zero `viewBox` overflow, dashed nesting depth `<= 1`, `<= 2` chromatic accent hues on text/arrows, `<= 3` Web badge icons, and zero vector `image_card` proxies, plus single-page exact PDF width via `pdfinfo`.
- **Curated 84-Paper Aesthetic Guide (`references/examples/PAPERS_GALLERY.md`)**: Detailed layout, palette, and borrowable visual craft analysis across 82 landmark top-conference and top-journal papers (44 Pansharpening/HSI-MSI core + MTF unfolding, IVF, SR/Restoration, and modern CV benchmarks).

---

## Requirements / 环境依赖

- **Python 3.9+** (standard library only — zero `pip install` needed)
- **Google Chrome / Chromium** (headless exact-size vector PDF export)
- **Poppler** (`pdftoppm`, `pdfinfo` — e.g. `brew install poppler` on macOS or `apt install poppler-utils` on Ubuntu)
- *(Optional)* **ImageMagick** (`magick`) for cropping figures with `scripts/fetch_arxiv_figures.py`

---

## Installation / 安装方式

### Antigravity (Global Skill)
```bash
git clone https://github.com/<your-username>/cv-architecture-diagram.git \
  ~/.gemini/config/skills/cv-architecture-diagram
```

### Claude Code / Codex
```bash
# Claude Code
git clone https://github.com/<your-username>/cv-architecture-diagram.git \
  ~/.claude/skills/cv-architecture-diagram

# Codex
git clone https://github.com/<your-username>/cv-architecture-diagram.git \
  ~/.agents/skills/cv-architecture-diagram
```

### Verify Installation / 运行测试
```bash
python3 scripts/test_cv_arch.py -v
```

---

## Quick Usage / 快速上手

### 1. Ask Your Agent Directly
> *"Use `cv-architecture-diagram` to create an IEEE TGRS double-column Fig. 2 architecture diagram for my dual-stream pansharpening model in `models/net.py`. Anchor the visual style on `FDMamba` and `ARNet`, embed my sample crops `data/pan.png` and `data/lrms.png`, and export to `figures/fig2/`."*

### 2. Render & Strict De-AI Audit Any Generated SVG
```bash
python3 scripts/render_and_audit.py figures/fig2.svg --venue tgrs --layout double --dpi 300 --strict --de-ai
```

### 3. Build Your Local Real-Paper Visual Gallery (Optional)
> **Note on Copyright:** Third-party paper architecture images (`references/examples/papers/*`) are excluded from this public repository to respect original authors' and publishers' copyrights. The full curated metadata and arXiv IDs live in [`references/examples/PAPERS_GALLERY.md`](./references/examples/PAPERS_GALLERY.md).

You can populate your local `references/examples/papers/` gallery from your own downloaded paper PDFs or open arXiv preprints using the bundled helper:
```bash
# Extract & crop from a local PDF
python3 scripts/fetch_arxiv_figures.py \
  --pdf /path/to/paper.pdf --pages 2 --tag my_pan_fig2 \
  --venue tgrs --paradigm "Pansharpening" --notes "Dual-stream frequency Mamba"

# Or fetch directly from an open arXiv preprint
python3 scripts/fetch_arxiv_figures.py \
  --arxiv 2503.00467 --pages 3 --tag cvpr25_pan_arnet \
  --venue cvpr --paradigm "Pansharpening" --notes "White-card colored-stroke U-Net"
```

---

## Repository Structure / 目录结构

```text
cv-architecture-diagram/
├── SKILL.md                              # Concise agent entry point (<500 words)
├── README.md
├── LICENSE                               # MIT License
├── references/
│   ├── conference-themes.md              # 8-venue print dimensions, modern palettes & typography
│   ├── cv-paradigms.md                   # 5 CV fusion/SR/MTF/backbone layout blueprints
│   ├── primitives-catalog.md             # Full API reference for canvas, icons, tensors & CLI
│   └── examples/
│       ├── INDEX.md                      # Gallery & API catalog index
│       ├── PAPERS_GALLERY.md             # Curated visual-craft notes for 84 landmark paper figures
│       ├── specimen_icons.png            # Self-rendered 30-icon vector catalog
│       ├── specimen_tensors.png          # Self-rendered 14-primitive & silhouette catalog
│       └── papers/.gitkeep               # Local folder for user-harvested reference paper figures
└── scripts/
    ├── themes.py                         # 8 modern conference/journal themes & exact pt widths
    ├── icons.py                          # 30 handcrafted 24x24 pure-SVG micro-icons
    ├── canvas.py                         # 5-layer ArchCanvas, silhouettes & semantic arrows
    ├── tensors.py                        # 14 CV 3D tensor, frequency, MTF & zoom primitives
    ├── render_and_audit.py               # Exact-width Chrome PDF + 300-DPI PNG + --strict audit
    ├── build_specimens.py                # Reproducible generator for API catalog specimens
    ├── fetch_arxiv_figures.py            # Local PDF / arXiv figure extractor & INDEX registrar
    └── test_*.py                         # Unit + end-to-end Chrome PDF render test suite (23 tests)
```

---

## License

Code, documentation, SVG icons, tensor primitives, and self-rendered API catalog specimens (`specimen_icons.png`, `specimen_tensors.png`) are released under the [MIT License](./LICENSE).
