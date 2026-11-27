# CV Architecture Paradigm Blueprints

Five domain-focused layout blueprints calibrated directly against the **84 curated landmark author-drawn figures from 82 papers (`8.7–9.8 / 10`, with 44 pansharpening/HSI-MSI core diagrams)** in [examples/PAPERS_GALLERY.md](examples/PAPERS_GALLERY.md). Every blueprint enforces **25–35% open whitespace**, airy whisper-pastel or crisp white-card palettes, explicit 3D tensor/silhouette visual grammar, and zero crossing or colliding connectors.

---

## Universal Layout & De-AI Craft Rules (Distilled from Top-Venue & Journal Papers)

1. **Airy 2–4 Hue Semantic Color Coding (Zero Heavy Dark Blocks):** Never use heavy dark saturated purple/navy/bright-green solid blocks, harsh `#000` card borders, dense 3-row box clutter, or garish primary red/cyan arrows. Use whisper-pastel fills (`FDMamba`, `ScaleFormer`, `SAM 2`, `DiT`) or crisp white cards with thin tinted strokes (`ARNet`, `TOP`, `PAN-Crafter`, `ControlNet`) where every hue has strict meaning:
   - **Spatial vs. Spectral / Modality coding:** soft ice-blue/slate = PAN/Visible/Spatial vs. warm peach/apricot = LRMS/Infrared/Spectral vs. mint/lavender = Fused/Frequency (`FDMamba`, `S2WMamba`, `SSDiff`, `Text-IF`, `MossFuse`, `S3FNet`, `CoFusion`).
   - **Parameter state:** neutral cool-grey/sky + ❄️/🔒 = frozen vs. warm peach/apricot or pale cyan + 🔥 = trainable (`ControlNet`, `OSEDiff`, `ERFT`, `TC-MoA`, `VLU-Net`, `PixArt-α`, `BLIP-2`), or solid vs. dashed outer borders (`ReFusion`).
   - **Hero vs. Baseline / Recurrence:** full-opacity hero block beside `opacity=0.35` ghosted baselines (`DiT`, `ADWM`, `ResShift`) or fading temporal depth layers (`SAM 2`).
2. **Two-Tier Macro-to-Micro Separation:** Allocate **52–58%** height to Tier `(a)` (macro pipeline) and **42–48%** to Tier `(b)/(c)` (micro module zoom-ins + centered `legend_bar(..., center_x=c.w/2)`), separated via `dash_dot_divider` (`ScaleFormer`, `Pan-Mamba`, `VAR`, `OTFM`, `SRINO`), color-matched border/title callouts (`FDMamba`, `S2BNet`, `HFIN`), OR translucent 12–15% color-matched `zoom_callout` cones (`FSCM-Net`, `Restormer`, `CANNet`, `IHRUT`, `LGTEUN`, `DGUNet`).
3. **Orthogonal Entry into Distinct Operator Ports (Zero Diagonal Collisions):** Never route two converging branches diagonally into the same `op_node["left"]` point. Route incoming streams orthogonally into distinct ports—e.g., upper branch into `op["top"]`, lower branch into `op["bottom"]`, main spine into `op["left"]`.
4. **Differentiated Arrow Roles & Clean Skip Rails:** Use `arrow(..., style=...)` presets instead of uniform black hairlines everywhere: `style="flow"` for the main spine, `style="skip_thick"` for thick pale-grey U-Net/residual skips (`ARNet`, `G-ZAP`), `style="dashed"` for curved/orthogonal bypasses (`PixArt-α`, `OTFM`, `UED-Net`), `style="gradient"` for gradient/loss/conditioning flows (`PiSA-SR`, `OSEDiff`, `ERFT`, `Text-IF`), and `style="init"` for weight initialization (`OSEDiff`). Route global residual skips along dedicated top/bottom rails (`corner_r=8.0`).
5. **Academic Shape Silhouettes & Quiet Stage Mats:** Encode architecture semantics through shape—`trapezoid_box` for Encoders/Decoders/QFT/MLPs (`DDIF`, `NDR`, `Pan-Mamba`, `OSEDiff`, `QuatPanNet`, `BLIP-2`), `bowtie_box` for Diffusion/LoRA U-Net hourglasses (`OSEDiff`, `PiSA-SR`, `UniFuse`), `module_box(..., white_card=True)` for crisp white tinted-border cards (`ARNet`, `TOP`, `S2BNet`), narrow `vertical=True` pills for compact repeated stages (`ScaleFormer`, `PAN-Crafter`, `Pan-Mamba`), `cuboid_3d` / `grid_cube_3d` for multi-band & partitioned 3D tensors (`ARNet`, `FSCM-Net`, `TS-Pan`, `IHRUT`, `LGTEUN`, `NDR`), and relative height for compute asymmetry (`MAE`, `SAM`). Keep stage mats quiet (`rx=9.0`, ultra-light `#FFF9E8`/`#F8FAFC`/`#F3F4F6`).
6. **Clearance & Padding Floors:** Leave **`>= 24` SVG units (`12 pt`)** vertical gap between stacked dual-stream stage boxes so lower stage titles never touch upper borders, and **`>= 14` SVG units (`7 pt`)** horizontal padding inside every text/equation card.

---

## Paradigm 1: Dual-Stream / Multi-Modal Image Fusion (Pansharpening / IVF / MIF)

- **Real-Paper Anchors (inspect via `read_file`):** [`pan2_tgrs26_fdmamba.png`](examples/papers/pan2_tgrs26_fdmamba.png), [`pan2_iccv25_pancrafter.png`](examples/papers/pan2_iccv25_pancrafter.png), [`pan3_arxiv26_top.png`](examples/papers/pan3_arxiv26_top.png), [`pan2_arxiv25_mmmamba.png`](examples/papers/pan2_arxiv25_mmmamba.png), [`cvpr26_pan_scaleformer.jpg`](examples/papers/cvpr26_pan_scaleformer.jpg), [`cvpr25_pan_arnet.png`](examples/papers/cvpr25_pan_arnet.png), [`infofusion25_pan_panmamba.png`](examples/papers/infofusion25_pan_panmamba.png), [`ijcv25_ivf_refusion.png`](examples/papers/ijcv25_ivf_refusion.png), [`ivf2_cvpr24_tcmoa.png`](examples/papers/ivf2_cvpr24_tcmoa.png), [`ivf2_neurips25_controlfusion.png`](examples/papers/ivf2_neurips25_controlfusion.png), [`cvpr24_ivf_textif.png`](examples/papers/cvpr24_ivf_textif.png).
- **Best Venues:** `tgrs` / `tpami` (`515.5 pt` remote-sensing / IEEE Transactions), `cvpr` (borderless Morandi or `white_card=True`), `iccv` (crisp tinted borders), `neurips`, `eccv`.

```text
  [PAN / IR] ──▶ [Conv] ──▶ ┌─ Spatial / IR Stream (×N) ─┐
                            │ [3D Cube] ─▶ [Mod] ─▶ [Mod] │──┐
                            └─────────────────────────────┘  ▼ (top port)
                                                         [Cross-Modal   ] ──▶ ⊕ ──▶ [HRMS / Fused]
  [LRMS / VI] ─▶ [↑] ──▶   ┌─ Spectral / VI Stream (×N) ┐  ▲ (bot port)       ▲
   (stacked)                │ [3D Cube] ─▶ [Mod] ─▶ [Mod] │──┘  Fusion / Inj.]│
                            └─────────────────────────────┘                   │
                    └────────────────── Global Residual Skip (bottom rail) ───┘
  ─ · ─ · ─ · ─ · ─ · ─ · ─ · ─ · ─ · ─ · ─ · ─ · ─ · ─ · ─ · ─ · ─ · ─ · ─ · ─ · ─
  (b) Cross-Modal Fusion Block Zoom-In (with channel_weights / attention_matrix)   [Centered Legend]
```

- **Key Primitives:**
  - Inputs/Outputs: `image_card(..., proxy="pan"|"ir")` and `image_card(..., proxy="lrms"|"hrms"|"vi", stacked=3)` (or real workspace crops via `img_path=`).
  - Intermediate features: modality-coded `cuboid_3d` / `grid_cube_3d` (`sky`/`mint` for PAN/VI, `peach`/`lavender` for LRMS/IR) + `trapezoid_box` projections + narrow `module_box(..., vertical=True)` pills.
  - Core fusion block: `module_box(..., hero=True)` expanded via color-matched callouts (`FDMamba`), `dash_dot_divider` (`ScaleFormer`/`Pan-Mamba`), or `zoom_callout` (`FSCM-Net`/`CANNet`); optional color-matched loss equation (`ReFusion` style).
  - Zoom-in details: `channel_weights`, `freq_spectrum_card`, orthogonal entry into `op_node("+")` / `op_node("*")`, and `legend_bar(..., center_x=...)`.

---

## Paradigm 2: Multi-Scale Encoder–Decoder / U-Net (SR / Restoration / Fusion)

- **Real-Paper Anchors (inspect via `read_file`):** [`pan2_iccv25_pancrafter.png`](examples/papers/pan2_iccv25_pancrafter.png), [`cvpr25_pan_arnet.png`](examples/papers/cvpr25_pan_arnet.png), [`sr2_cvpr25_moceir.png`](examples/papers/sr2_cvpr25_moceir.png), [`cvpr22_restoration_restormer.png`](examples/papers/cvpr22_restoration_restormer.png), [`tip24_restoration_ndr.png`](examples/papers/tip24_restoration_ndr.png), [`cvpr24_pan_cannet.png`](examples/papers/cvpr24_pan_cannet.png), [`eccv24_sr_mambair.png`](examples/papers/eccv24_sr_mambair.png).
- **Best Venues:** `cvpr`, `iccv`, `tpami`, `tgrs`, `icml`, `eccv`.

```text
  [Input] ─▶ [Enc Pyramid (3–4 scales)] ──▶ [Bottleneck (hero)] ──▶ [Dec Pyramid (3–4 scales)] ─▶ [PS ×r] ─▶ [HR Out]
                  │  └─────── skip_thick Bridge (s2) ───────────────────┘  │
                  └────────── skip_thick Bridge (s1) ──────────────────────┘
                         ╲   zoom_callout cone   ╱
                          ┌─────────────────────┐
                          │ (b) Core U-Net Block│ (LN → MDTA/SSM/Attn → FFN)
                          └─────────────────────┘
```

- **Key Primitives:**
  - `enc = unet_pyramid(c, ..., stages=3|4, mode="encoder", color="sky")` and `dec = unet_pyramid(c, ..., stages=3|4, mode="decoder", color="peach")` (or stacked `trapezoid_box` scales like `NDR`).
  - Connect matching scales using `enc["stage_anchors"][i]["top"]` → `arrow(..., style="skip_thick")` (`ARNet` style) → `dec["stage_anchors"][i]["top"]` (or into `op_node("C")` / `op_node("+")` via top/left ports).
  - Annotate explicit spatial-channel dimensions (`[4H, 4W, C] → [H, W, C]` like `PAN-Crafter` / `Restormer`); add `blur_kernel_card(..., mode="pixel_shuffle", label="PS ×4")` or `upsample` icon at the SR head.
  - Expand the core block downward/upward via translucent `zoom_callout(c, source_box, target_box, fill_cone=True)` or stacked right-rail cards (`PAN-Crafter`, `MoCE-IR`).

---

## Paradigm 3: Frequency & MTF / Degradation-Guided Architecture

- **Real-Paper Anchors (inspect via `read_file`):** [`pan2_tgrs26_fdmamba.png`](examples/papers/pan2_tgrs26_fdmamba.png), [`pan3_iccv25_uednet.png`](examples/papers/pan3_iccv25_uednet.png), [`pan3_aaai26_erft.png`](examples/papers/pan3_aaai26_erft.png), [`mtf2_iccv25_ihrut_degradation.png`](examples/papers/mtf2_iccv25_ihrut_degradation.png), [`mtf2_iccv25_ihrut_unfolding.png`](examples/papers/mtf2_iccv25_ihrut_unfolding.png), [`mtf2_cvpr25_vlunet.png`](examples/papers/mtf2_cvpr25_vlunet.png), [`tgrs23_unfolding_lgteun.png`](examples/papers/tgrs23_unfolding_lgteun.png), [`tgrs25_pan_s2wmamba.png`](examples/papers/tgrs25_pan_s2wmamba.png), [`ijcv26_sr_mossfuse.png`](examples/papers/ijcv26_sr_mossfuse.png), [`cvpr22_unfolding_dgunet.png`](examples/papers/cvpr22_unfolding_dgunet.png).
- **Best Venues:** `tgrs` / `tpami` (`515.5 pt` remote-sensing / IEEE unfolding), `iccv`, `cvpr`, `icml` (cool-slate scientific + Okabe-Ito accents).

### 3A. Spatial + Frequency / Wavelet Dual-Domain Fusion
- Split features (`split` icon) into a **Spatial branch** (`conv` icon + `grid_cube_3d` / `cuboid_3d`) and a **Frequency branch** (`fft`/`wavelet` icon → `freq_spectrum_card(mode="fft"|"wavelet"|"highpass")` → amplitude/phase or sub-band gating `op_node("*")` + `gate` icon → inverse transform), following `FDMamba`, `HFIN`, `LGTEUN`, and `S2WMamba`.
- Highlight high-frequency detail injection with `accent2` arrows and a cleanly padded `math_label` rule inside a quiet `surface` card.

### 3B. Physics / MTF Degradation-Guided Unrolling (Deep Unfolding)
```text
  [LRMS / Deg. Input] ──▶ ┌──── Unrolled Stage k = 1..K (loop icon) ────┐ ──▶ [Restored HRMS]
                          │ [Data Module D: MTF/PSF Blur + DC ⊕]        │
                          │         ▲                 │                 │
                          │         └── [Prior Module P: U-Net] ◀───────┘
                          └─────────────────────────────────────────────┘
                                        [Equation Badge & Loss Target]
```
- **Key Primitives:** Separate **Data Consistency `D`** (soft blush/cream mat with `blur_kernel_card(..., mode="mtf"|"gaussian")` and explicit observation operators `H, H^T` or PSF/SRF cards like `IHRUT`, `VLU-Net`, `WPU`, `MossFuse`) from **Neural Prior `P`** (soft sky/lavender mat with `unet_pyramid` or `grid_cube_3d`), linked via `render_icon("loop", ...)`, `op_node("+")`, `render_icon("loss", ...)`, stage brackets (`UED-Net`), and `math_label` proximal updates (`X^{(k)} = Prox(X^{(k-1)} - \eta H^T(HX - Y))`).

---

## Paradigm 4: Spatial–Spectral Transformer / Vision State-Space (Mamba) Backbone

- **Real-Paper Anchors (inspect via `read_file`):** [`iccv23_gen_dit.png`](examples/papers/iccv23_gen_dit.png), [`cv2_iclr25_sam2.png`](examples/papers/cv2_iclr25_sam2.png), [`cv2_icml24_sd3_mmdit.png`](examples/papers/cv2_icml24_sd3_mmdit.png), [`neurips24_gen_var.png`](examples/papers/neurips24_gen_var.png), [`cv2_icml24_vim.png`](examples/papers/cv2_icml24_vim.png), [`pan2_arxiv25_mmmamba.png`](examples/papers/pan2_arxiv25_mmmamba.png), [`cvpr22_ssl_mae.png`](examples/papers/cvpr22_ssl_mae.png), [`iccv23_seg_sam.png`](examples/papers/iccv23_seg_sam.png), [`cvpr26_pan_scaleformer_paradigm.jpg`](examples/papers/cvpr26_pan_scaleformer_paradigm.jpg), [`iclr24_gen_pixart.png`](examples/papers/iclr24_gen_pixart.png).
- **Best Venues:** `iclr` (airy single-column stack + shared conditioning rail or temporal ghost stacks), `neurips` (pure-white spacing + perspective/token abstractions), `icml`, `iccv`, `cvpr`.

```text
  [Image] ─▶ [patch_grid] ─▶ [token_strip (+CLS)] ─▶ ┌── Backbone Stage ×N ──┐ ─▶ [Head / Reconstruct]
             (or masked_grid)                        │ LN ─▶ [Attn / SSM] ─▶ ⊕ │
                                                     │       (zoom to QKV /    │
                                                     │        channel_weights) │
                                                     └─────────────────────────┘
```

- **Key Primitives:**
  - Tokenization / windowing: `patch_grid(..., highlight=[...])` or `masked_grid(..., mask_indices=[...])` (`MAE`, `FDMamba`) → `token_strip(..., cls_token=True)` (`VAR`/`Vim`/`SAM`) or `grid_cube_3d` (window partition / 4-way scan).
  - Attention / scan insets: `attention_matrix(..., mode="full"|"causal"|"diagonal")` (`VAR`/`BLIP-2`/`Restormer`/`NDR`/`MossFuse`) or `channel_weights`.
  - Fig. 1 Paradigm Comparisons: pair 2–3 `isometric_grid` planes (`ScaleFormer Fig. 1`, `ConvNeXt V2`) or apply `opacity=0.35` on ghosted baseline alternatives beside a 100% hero block (`DiT`, `ADWM`).
  - Pre-norm residuals & twin streams: route `arrow(..., style="dashed")` bypass arrows (`PixArt-α`, `OTFM`, `SD3/MM-DiT`) cleanly into `op_node("+")` side/top ports.

---

## Paradigm 5: Diffusion / Flow-Matching / Prior-Guided SR & Fusion

- **Real-Paper Anchors (inspect via `read_file`):** [`pan3_infofusion24_ddif.png`](examples/papers/pan3_infofusion24_ddif.png), [`sr2_cvpr25_pisasr.png`](examples/papers/sr2_cvpr25_pisasr.png), [`iccv25_pan_otfm.png`](examples/papers/iccv25_pan_otfm.png), [`neurips24_sr_osediff.png`](examples/papers/neurips24_sr_osediff.png), [`neurips24_pan_ssdiff.png`](examples/papers/neurips24_pan_ssdiff.png), [`tpami24_sr_resshift.png`](examples/papers/tpami24_sr_resshift.png), [`iccv23_gen_controlnet.png`](examples/papers/iccv23_gen_controlnet.png), [`cvpr24_sr_seesr.png`](examples/papers/cvpr24_sr_seesr.png), [`icml23_vlm_blip2.png`](examples/papers/icml23_vlm_blip2.png).
- **Best Venues:** `neurips` (neutral frozen prior + vibrant hero trainable adapter), `iccv` (clean 2-tone locked-grey vs trainable-cyan, or Morandi training/sampling split), `tpami`, `icml`, `cvpr`.

```text
  [noise_map x_T] ──────────────────────────▶ ┌─── Iterative Denoiser (T→0, loop) ───┐
                                              │  [Pretrained Prior (❄️ Frozen)]      │──▶ [VAE Dec / PS] ─▶ [HR Output]
  [LR / Multi-Modal] ─▶ [Condition Enc (🔥)] ─┤            ▲ (Zero-Conv / Inject)    │
                        (trapezoid_box)       │  [Fusion / SR Adapter (🔥 Hero)]     │
                                              └──────────────────────────────────────┘
  Legend:  ❄️ Frozen Weights   🔥 Trainable Adapter   ↻ T Denoising Steps   ✨ Refinement
```

- **Key Primitives:**
  - Inputs: `noise_map(..., seed=42, label="x_T")` + `image_card(..., proxy="sr_lr"|"lrms")` / `feature_stack`.
  - Backbone silhouettes & parameter separation: use `bowtie_box` for Diffusion U-Nets (`OSEDiff`, `PiSA-SR`), `trapezoid_box` for VAE/U-Net encoders/decoders (`DDIF`, `SeeSR`, `BLIP-2`), and optional `opacity=0.35` for plug-in couplers (`ResShift`). Pair `status="frozen"` (`status_variant="compact"`, neutral grey/sky, `hero=False`) on locked priors with `status="trainable"` (warm peach/indigo/cyan, `hero=True`) on LoRA/ControlNet/Fusion adapters.
  - Differentiated arrows: `style="flow"` forward path, `style="gradient"` for gradient/score distillation flow (`PiSA-SR`, `OSEDiff`), `style="init"` for weight initialization (`OSEDiff`), `render_icon("loop", ...)` for `×T` steps, and centered `legend_bar(..., center_x=...)`.
