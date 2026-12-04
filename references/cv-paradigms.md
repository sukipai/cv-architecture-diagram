# CV Architecture Paradigm Blueprints & Reference-Cloning Craft

Five domain-focused layout blueprints distilled from the **84 curated landmark author-drawn figures** in [examples/PAPERS_GALLERY.md](examples/PAPERS_GALLERY.md).

---

## The 5-Point Reference Style DNA Protocol (Do This BEFORE Coding)

Generic LLM diagrams look "AI-made" because they ignore the visual physics of CV papers and assemble uniform rounded boxes with arrows between every layer. Before writing a single line of Python, inspect **one primary reference figure** via `read_file` and lock these 5 traits:

1. **Macro/Micro Partition Skeleton:**
   - Top dashed macro pipeline + bottom 2-column color-keyed zoom-ins (`FDMamba`),
   - Left/center U-Net spine + right-hand stacked detail cards (`PAN-Crafter`, `S2BNet`, `ARNet`),
   - Top dual-stream + `— · —` `dash_dot_divider` + 3 bottom zoom-ins (`ScaleFormer`, `Pan-Mamba`), or
   - Macro stage + translucent `zoom_callout` projection wedges (`FSCM-Net`, `Restormer`).
2. **Stroke, Corner & Typography Mode (`ArchCanvas(style=..., font_mode=...)`):**
   - Does the reference use **crisp thin black strokes + serif labels** (`style="classic_ink"`, `FDMamba`/`PAN-Crafter`), **saturated tinted borders + floating header pills** (`style="tinted_crisp"`, `S2BNet`), **white cards + colored borders** (`style="white_card"`, `ARNet`), or **borderless pills** (`style="soft_pill"`, `ScaleFormer`)? Match it directly instead of defaulting to borderless Morandi.
3. **Layer Packing vs. Flowchart Arrows (Crucial De-AI Rule):**
   - **NEVER** draw `[LayerNorm] → [SiLU] → [Conv 3×3]` as three separate boxes with arrows between them. In real CV papers (`PAN-Crafter`, `FDMamba`, `S2BNet`), sequential layers inside a block sit **tightly side-by-side (`c.layer_stack(..., gap=1.6)`)** as compact vertical/horizontal tensor strips, reserving arrows strictly for residual skips, branch splits (`junction_dot`), gating (`op_node("*")`), and cross-module data flow.
4. **Computed Real CV Visuals (`cv_ops.py` + `numpy`/`cv2`/`PIL`):**
   - In CV papers, **data IS visual**. Use Python (`cv_ops.derive_pan_lrms_hrms`, `compute_fft_spectrum`, `compute_wavelet_subbands`, `compute_highpass_residual`, `compute_feature_heatmap`, `render_numbered_patch_grid`) to compute **real feature maps from a real image**, and display inputs/outputs as 3D sheared slabs (`perspective_image_slab`) or sharp `real_image_tile` (`rx=0–1.5`). Never use cartoon FFT stars or vector house placeholders when Python can compute the real signal in 5 lines.
5. **Bespoke Python Mechanism Micro-Schematic + True Equations:**
   - Every standout CV figure contains **1–2 custom-coded visual explanations** of the paper's core contribution—e.g., `deformable_sampling_inset` (rotated/deformable kernel offsets on a blurred patch), 4-direction Mamba scan trajectories, 1D spectral curves (`matplotlib` / custom SVG `<path>`), binary quantization grids (`TOP`), or multi-line equations rendered via `cv_ops.rich_math`.

---

## Paradigm 1: Dual-Stream / Multi-Modal Image Fusion (Pansharpening / IVF / MIF)

- **Real-Paper Anchors (inspect via `read_file`):** [`pan2_tgrs26_fdmamba.png`](examples/papers/pan2_tgrs26_fdmamba.png), [`pan2_iccv25_pancrafter.png`](examples/papers/pan2_iccv25_pancrafter.png), [`cvpr26_pan_scaleformer.jpg`](examples/papers/cvpr26_pan_scaleformer.jpg), [`pan2_arxiv25_s2bnet.png`](examples/papers/pan2_arxiv25_s2bnet.png), [`pan2_arxiv25_mmmamba.png`](examples/papers/pan2_arxiv25_mmmamba.png), [`cvpr25_pan_arnet.png`](examples/papers/cvpr25_pan_arnet.png), [`infofusion25_pan_panmamba.png`](examples/papers/infofusion25_pan_panmamba.png), [`ijcv25_ivf_refusion.png`](examples/papers/ijcv25_ivf_refusion.png).

```text
  [3D PAN Slab] ──▶ © ──▶ [Conv] ─▶ [DWT] ─┬─▶ ┌─ High-Freq Module (top_banner) ────────┐ ─┐
                    ▲                      │   │ [Conv|Sigmoid] ⊗ ──▶ [Hero Block] ─▶ CA│  ▼
  [LRMS] ─▶ [L^U] ──┘                      │   └────────────────────────────────────────┘ [IDWT] ─▶ [3D HRMS]
   (3D multi-slice)                        └─▶ ┌─ Low-Freq Mamba / Attn (top_banner) ───┐  ▲
                                               │ [ResNet|Norm|Hero] ⊕ ─▶ [Norm|MLP] ⊕   │──┘
                                               └────────────────────────────────────────┘
  ┌── Left Color-Keyed Zoom-In (DSCB / Spatial) ──┐  ┌── Right Color-Keyed Zoom-In (FGMB / SSM) ──┐
  │ Real x_H residual + deformable_sampling_inset │  │ 4×4 real patch grid + rich_math SSM eqs.   │
  └───────────────────────────────────────────────┘  └────────────────────────────────────────────┘
```

- **Recommended Craft:** `style="classic_ink"` (`FDMamba`/`PAN-Crafter`) or `style="soft_pill"` (`ScaleFormer`); `cv_ops.perspective_image_slab` (`slices=4` for `LRMS`/`L^U`/`HRMS`, `slices=1` for `PAN`); `c.tabbed_group` with color-keyed blue/orange borders matching the hero pills above; `c.layer_stack` inside zoom-ins.

---

## Paradigm 2: Multi-Scale Encoder–Decoder / U-Net (SR / Restoration / Fusion)

- **Real-Paper Anchors (inspect via `read_file`):** [`pan2_iccv25_pancrafter.png`](examples/papers/pan2_iccv25_pancrafter.png), [`pan2_arxiv25_s2bnet.png`](examples/papers/pan2_arxiv25_s2bnet.png), [`cvpr25_pan_arnet.png`](examples/papers/cvpr25_pan_arnet.png), [`sr2_cvpr25_moceir.png`](examples/papers/sr2_cvpr25_moceir.png), [`cvpr22_restoration_restormer.png`](examples/papers/cvpr22_restoration_restormer.png), [`tip24_restoration_ndr.png`](examples/papers/tip24_restoration_ndr.png).
- **Recommended Craft:**
  - Build multi-scale U-Net levels either as **stepped vertical `layer_stack` columns** (`PAN-Crafter` style with explicit `[4H, 4W, C] → [2H, 2W, C] → [H, W, C]` dimension tags and `©` skip concatenations) or **3D `unet_pyramid` cuboids** (`Restormer`/`ARNet` style with `style="skip_thick"` bridges).
  - Stack 2–3 zoom-in cards (`tabbed_group(..., tab_style="floating_pill")` like `S2BNet` or pastel rounded cards like `PAN-Crafter`) on the right column.

---

## Paradigm 3: Frequency, Wavelet & MTF Physics-Guided Unfolding

- **Real-Paper Anchors (inspect via `read_file`):** [`pan2_tgrs26_fdmamba.png`](examples/papers/pan2_tgrs26_fdmamba.png), [`pan3_iccv25_uednet.png`](examples/papers/pan3_iccv25_uednet.png), [`pan3_cvpr24_hfin.png`](examples/papers/pan3_cvpr24_hfin.png), [`pan2_aaai25_wfanet.png`](examples/papers/pan2_aaai25_wfanet.png), [`mtf2_iccv25_ihrut_unfolding.png`](examples/papers/mtf2_iccv25_ihrut_unfolding.png), [`tgrs23_unfolding_lgteun.png`](examples/papers/tgrs23_unfolding_lgteun.png).
- **Recommended Craft:**
  - Compute **real** 2D FFT spectra (`cv_ops.compute_fft_spectrum`), **real** `LL/LH/HL/HH` wavelet sub-band strips (`cv_ops.compute_wavelet_subbands` as in `WFANet`), and **real** high-pass residuals (`cv_ops.compute_highpass_residual`) from the input image.
  - For Deep Unfolding (`Stage 1 ... K`), render explicit proximal update equations (`X^{(k)} = \text{Prox}_{\mathcal{P}}(X^{(k-1)} - \eta \mathbf{H}^\top(\mathbf{H}X^{(k-1)} - Y))`) via `cv_ops.rich_math` alongside MTF degradation kernels computed with `numpy`.

---

## Paradigm 4: Spatial–Spectral Transformer / Vision Mamba Backbone

- **Real-Paper Anchors (inspect via `read_file`):** [`cvpr26_pan_scaleformer.jpg`](examples/papers/cvpr26_pan_scaleformer.jpg), [`pan2_arxiv25_mmmamba.png`](examples/papers/pan2_arxiv25_mmmamba.png), [`pan2_arxiv26_uspmamba.png`](examples/papers/pan2_arxiv26_uspmamba.png), [`iccv23_gen_dit.png`](examples/papers/iccv23_gen_dit.png), [`cv2_iclr25_sam2.png`](examples/papers/cv2_iclr25_sam2.png), [`neurips24_gen_var.png`](examples/papers/neurips24_gen_var.png).
- **Recommended Craft:**
  - Combine real numbered patch grids (`cv_ops.render_numbered_patch_grid`), custom 4-way scan paths (custom SVG `<path>` arrows overlaid on 2×2/4×4 image patches like `MMMamba`/`USP-Mamba`), `token_strip` sequences, `grid_cube_3d` Rubik tensors, and `cv_ops.rich_math` state-space equations (`\bar{\mathbf{A}}, \bar{\mathbf{B}} = \exp(\Delta \mathbf{A})...`).

---

## Paradigm 5: Diffusion / Flow-Matching / Adapter-Guided Restoration & Fusion

- **Real-Paper Anchors (inspect via `read_file`):** [`iccv25_pan_otfm.png`](examples/papers/iccv25_pan_otfm.png), [`pan3_infofusion24_ddif.png`](examples/papers/pan3_infofusion24_ddif.png), [`pan3_aaai26_erft.png`](examples/papers/pan3_aaai26_erft.png), [`neurips24_sr_osediff.png`](examples/papers/neurips24_sr_osediff.png), [`sr2_cvpr25_pisasr.png`](examples/papers/sr2_cvpr25_pisasr.png), [`pan3_arxiv24_panadapter.png`](examples/papers/pan3_arxiv24_panadapter.png).
- **Recommended Craft:**
  - Compute real noisy intermediate states $x_t = \sqrt{\bar{\alpha}_t} x_0 + \sqrt{1-\bar{\alpha}_t}\epsilon$ in Python (`numpy`) on the actual image or residual map (`DDIF` / `ARGS-Diff` style) rather than generic grey checkerboard squares.
  - Contrast frozen priors (`status="frozen"`, cool sky/neutral) against trainable adapters (`status="trainable"`, warm peach/coral) using `bowtie_box` or dual `trapezoid_box` U-Net silhouettes, and separate training vs. one-step sampling cleanly across a `dash_dot_divider` (`OTFM` style).
