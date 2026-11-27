# Visual Reference & Primitive Catalog Index

Keep aesthetic calibration strictly grounded in **real author-drawn top-conference & top-journal papers**—never synthetic AI-drawn framework mockups, heavy dark purple/navy/bright-green boxes, or dense multi-row clutter.

---

## 1. Real-Paper Aesthetic Reference Gallery (Primary — Inspect First!)

Open [**`PAPERS_GALLERY.md`**](./PAPERS_GALLERY.md) for **84 visually verified, author-drawn architecture diagrams from 82 landmark papers** (every figure audited at full resolution via `read_file` and scored **8.7–9.8 / 10**, with 98% in **9.1–9.8 / 10**; **Pansharpening & HSI-MSI is our 44-figure primary centerpiece**):

- **1. Pansharpening & HSI-MSI / Remote Sensing Fusion — Primary Core (44 figs / 43 papers):** Flagships include **FDMamba** (IEEE TGRS 2026, 9.8), **PAN-Crafter** (ICCV 2025, 9.7), **TOP** (arXiv 2026, 9.7), **ScaleFormer** (CVPR 2026 Fig. 1 & Fig. 2, 9.6/9.3), **OTFM** (ICCV 2025, 9.6), **UED-Net** (ICCV 2025, 9.6), **DDIF** (InfoFusion 2024, 9.6), **ERFT** (AAAI 2026, 9.6), **MMMamba** (arXiv 2025, 9.6), **WPU** (arXiv 2026, 9.6), **GSPan**, **PanBase**, **FSCM-Net**, **USP-Mamba**, **DIDM**, **ARNet/ARConv** (CVPR 2025), **SRINO** (CVPR 2026), **ARGS-Diff** (CVPR 2025), **S2BNet** (SDMSPan Lab), **Pan-Mamba** (InfoFusion 2025), **SSDiff** (NeurIPS 2024), **ADWM** (CVPR 2025), **HFIN** (CVPR 2024), **QuatPanNet** (ICCV 2025), **TS-Pan** (IEEE TGRS 2026), **S2WMamba** (IEEE TGRS 2025), and 17 more curated Mamba, diffusion, wavelet, Fourier, MoE, and zero-shot pansharpening / HSI-MSI figures.
- **2. MTF / Physics-Guided Deep Unfolding & Degradation Modeling (7 figs / 6 papers):** **IHRUT** Fig. 2 & Fig. 3 (ICCV 2025, 9.7/9.6), **VLU-Net** (CVPR 2025, 9.6), **RDLUF-MixS2** (CVPR 2023, 9.5), **PADUT** (ICCV 2023, 9.4), **LGTEUN** (IEEE TGRS 2023, 9.1), **DGUNet** (CVPR 2022, 9.0).
- **3. IVF / Multi-Modal Image Fusion (9 figs / 9 papers):** **ReFusion** (IJCV 2025, 9.6), **TC-MoA** (CVPR 2024, 9.6), **ControlFusion** (NeurIPS 2025, 9.5), **Text-IF** (CVPR 2024, 9.4), **UniFuse** (ICCV 2025, 9.4), **MambaDFuse** (IEEE TIM 2024, 9.3), **GIFNet** (CVPR 2025, 9.3), **MaeFuse** (IEEE TIP 2024, 9.2), **EMMA** (CVPR 2024, 8.7).
- **4. Super-Resolution & Image Restoration (12 figs / 12 papers):** **PiSA-SR** (CVPR 2025, 9.6), **OSEDiff** (NeurIPS 2024, 9.5), **MoCE-IR** (CVPR 2025, 9.5), **NDR** (IEEE TIP 2024, 9.5), **MossFuse** (IJCV 2026, 9.5), **DiffBIR** (ECCV 2024, 9.4), **Restormer** (CVPR 2022 Oral, 9.3), **MambaIRv2** (CVPR 2025, 9.3), **ATD** (IEEE TPAMI 2026, 9.3), **MambaIR** (ECCV 2024, 9.2), **SeeSR** (CVPR 2024, 9.0), **ResShift** (IEEE TPAMI 2024, 9.0).
- **5. Modern Foundation, Diffusion & Multi-Venue 2D CV Benchmarks (12 figs / 12 papers):** **DiT** (ICCV 2023, 9.8), **SAM 2** (ICLR 2025, 9.8), **ControlNet** (ICCV 2023, 9.7), **VAR** (NeurIPS 2024 Best Paper, 9.7), **SD3 / MM-DiT** (ICML 2024, 9.7), **SAM** (ICCV 2023, 9.6), **MAE** (CVPR 2022, 9.6), **ConvNeXt V2 / FCMAE** (CVPR 2023, 9.6), **Vision Mamba / Vim** (ICML 2024, 9.5), **TiTok** (NeurIPS 2024, 9.4), **BLIP-2** (ICML 2023, 9.3), **PixArt-α** (ICLR 2024, 9.3).

Inspect 2–3 domain- and venue-matched PNG/JPGs under [`papers/`](./papers/) with `read_file` **before** sketching a new architecture diagram (for Pansharpening/remote sensing, start with `pan2_tgrs26_fdmamba.png`, `pan2_iccv25_pancrafter.png`, `pan3_arxiv26_top.png`, `cvpr26_pan_scaleformer.jpg`, `iccv25_pan_otfm.png`, or `cvpr25_pan_arnet.png`).

---

## 2. Built-In API Primitive Catalogs (Syntax Lookup Only)

`specimen_icons.png` and `specimen_tensors.png` below are **strictly API reference catalogs** showing the exact rendered appearance of our 30 `icons.py` micro-icons, 14 `tensors.py` visual primitives, 7 scientific `image_card` proxies, and academic `canvas.py` silhouettes—**not** framework layout templates. Rebuild them with `--strict` audit via:

```bash
python3 ~/.gemini/config/skills/cv-architecture-diagram/scripts/build_specimens.py
# Relative fallback from the skill root:
python3 scripts/build_specimens.py
```

---

## 3. Harvesting Additional Real Paper Figures (Local PDF or arXiv)

Use `fetch_arxiv_figures.py` to extract crisp 250-DPI reference diagrams from local paper PDFs or arXiv IDs and automatically register them in the table below:

```bash
# Extract page 2 from a local paper PDF (optional ImageMagick crop: 'WxH+X+Y' or 'x,y,w,h')
python3 ~/.gemini/config/skills/cv-architecture-diagram/scripts/fetch_arxiv_figures.py \
  --pdf /path/to/paper.pdf --pages 2 --tag my_ref_fig2 \
  --venue CVPR --paradigm "Dual-Stream Pansharpening" \
  --notes "Real paper dual-branch fusion + zoom-in reference"

# Extract directly from an arXiv ID (requires network access)
python3 ~/.gemini/config/skills/cv-architecture-diagram/scripts/fetch_arxiv_figures.py \
  --arxiv 2111.09881 --pages 2 --tag restormer_fig2 --crop 1800x760+120+180 \
  --venue CVPR --paradigm "Multi-Scale U-Net" \
  --notes "Restormer multi-scale Transformer restoration U-Net"
```

---

## API Catalogs & User-Registered Figures

| File | Venue | Paradigm | Notes |
| :--- | :--- | :--- | :--- |
| `specimen_icons.png` | CVPR (`double`, 495 pt) | API Catalog (Icons) | Visual lookup grid of all 30 pure-SVG CV/fusion/SR micro-icons in `badge` and `outline` variants with canonical names (syntax lookup only) |
| `specimen_tensors.png` | CVPR (`double`, 495 pt) | API Catalog (Primitives & Silhouettes) | Visual lookup grid of all 14 `tensors.py` primitives (`cuboid_3d`, `feature_stack`, `unet_pyramid`, `freq_spectrum_card`, `channel_weights`, `blur_kernel_card`, `patch_grid`, `masked_grid`, `token_strip`, `isometric_grid`, `attention_matrix`, `noise_map`, 7 scientific `image_card` proxies, `zoom_callout`, `grid_cube_3d`) plus `canvas.py` academic silhouettes (`trapezoid_box`, `bowtie_box`, `white_card`, `opacity`, semantic `arrow` styles) (syntax lookup only) |
