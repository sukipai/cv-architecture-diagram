#!/usr/bin/env python3
"""Reproducible builder for the 2 API primitive & micro-icon reference catalogs.

Generates strict-audited, 300-DPI reference sheets under
``../references/examples/`` documenting the exact visual appearance of the
built-in SVG library:
  1. ``specimen_icons.png``   -- 6x5 catalog of all 30 CV micro-icons (badge & outline)
  2. ``specimen_tensors.png`` -- 4-row catalog of all 14 CV 3D tensor/domain primitives
                                 plus academic ``ArchCanvas`` silhouettes & connectors

Note: Aesthetic framework layout references come exclusively from real
author-drawn top-conference/journal papers under ``references/examples/papers/``,
never from synthetic AI-drawn framework mockups.

Usage:
    python3 scripts/build_specimens.py
    python3 scripts/build_specimens.py --only specimen_tensors
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, Dict, List, Tuple

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from canvas import ArchCanvas
import cv_ops as CV
from icons import ICON_NAMES, render_icon
from render_and_audit import render_pdf_and_png
import tensors as T
from themes import get_width_pt

EXAMPLES_DIR = _SCRIPT_DIR.parent / "references" / "examples"


# ---------------------------------------------------------------------------
# 1. specimen_icons.png (CVPR double, 495 pt)
# ---------------------------------------------------------------------------
def build_specimen_icons() -> ArchCanvas:
    """6x5 visual API catalog of all 30 CV micro-icons (badge + outline side-by-side)."""
    c = ArchCanvas(venue="cvpr", layout="double", height_pt=286.0)

    categories: List[Tuple[str, str, str, Tuple[str, ...]]] = [
        (
            "Parameter State (4)",
            "#FCF3EC",
            "#B84A2E",
            ("snowflake", "flame", "lock", "unlock"),
        ),
        (
            "Modality Inputs (6)",
            "#EEF4FA",
            "#2E5B88",
            ("image", "spectrum", "infrared", "video", "eye", "text"),
        ),
        (
            "CV & Frequency Ops (10)",
            "#F3F0FA",
            "#6F59A8",
            (
                "fft",
                "wavelet",
                "highpass",
                "blur_kernel",
                "patch_grid",
                "mask",
                "noise",
                "sparkles",
                "zoom",
                "conv",
            ),
        ),
        (
            "Tensor Flow & Math (10)",
            "#EDF6F2",
            "#2A857C",
            (
                "add",
                "mul",
                "concat",
                "split",
                "downsample",
                "upsample",
                "gate",
                "norm",
                "loop",
                "loss",
            ),
        ),
    ]

    cat_lookup: Dict[str, Tuple[str, str]] = {}
    ordered_names: List[str] = []
    for _, bg_tint, accent_hex, names in categories:
        for nm in names:
            cat_lookup[nm] = (bg_tint, accent_hex)
            ordered_names.append(nm)

    assert tuple(ordered_names) == ICON_NAMES, "Icon catalog order drifted from ICON_NAMES"

    # Header
    c.label(
        22,
        28,
        "CV Architecture Micro-Icon Library (30 Pure-SVG Icons)",
        font_pt=9.8,
        color="ink",
        anchor="start",
        bold=True,
    )
    c.label(
        968,
        28,
        "Left: badge (opt-in)  ·  Right: outline (preferred)  ·  24×24 grid",
        font_pt=6.8,
        color="muted",
        anchor="end",
    )

    # Evenly spaced 4-category legend strip (crisp academic rx=6.0)
    pill_y = 42.0
    pill_gap = 12.0
    pill_w = (c.w - 44.0 - 3.0 * pill_gap) / 4.0
    for i, (cat_label, bg_tint, accent_hex, _) in enumerate(categories):
        px = 22.0 + i * (pill_w + pill_gap)
        c.add(
            f'<rect x="{px:.1f}" y="{pill_y:.1f}" width="{pill_w:.1f}" height="24.0" '
            f'rx="6.0" fill="{bg_tint}" stroke="{accent_hex}" stroke-opacity="0.45" stroke-width="1.0"/>'
            f'<circle cx="{px + 18.0:.1f}" cy="{pill_y + 12.0:.1f}" r="3.8" fill="{accent_hex}"/>',
            layer="containers",
        )
        c.label(
            px + pill_w * 0.5 + 6.0,
            pill_y + 16.5,
            cat_label,
            font_pt=6.9,
            color="ink",
            anchor="middle",
            bold=True,
        )

    # 6x5 grid geometry (crisp academic card corners rx=6.0)
    cols = 6
    margin_x = 22.0
    gap_x = 10.0
    gap_y = 11.0
    cell_w = (c.w - 2 * margin_x - (cols - 1) * gap_x) / cols
    cell_h = 84.0
    start_y = 80.0

    for idx, name in enumerate(ordered_names):
        r = idx // cols
        col = idx % cols
        x = margin_x + col * (cell_w + gap_x)
        y = start_y + r * (cell_h + gap_y)
        bg_tint, accent_hex = cat_lookup[name]

        c.add(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell_w:.2f}" height="{cell_h:.2f}" '
            f'rx="6.0" fill="{bg_tint}" stroke="{accent_hex}" stroke-opacity="0.30" stroke-width="1.0"/>'
            f'<rect x="{x + 12.0:.2f}" y="{y + 1.0:.2f}" width="{cell_w - 24.0:.2f}" height="2.8" '
            f'rx="1.4" fill="{accent_hex}" fill-opacity="0.72"/>',
            layer="containers",
        )

        badge_sz = 30.0
        outline_sz = 24.0
        mid_x = x + cell_w * 0.5
        icon_cy = y + 32.0

        c.add(
            f'<line x1="{mid_x:.2f}" y1="{y + 15.0:.2f}" x2="{mid_x:.2f}" y2="{y + 49.0:.2f}" '
            f'stroke="#CBD5E1" stroke-width="0.9" stroke-linecap="round"/>',
            layer="containers",
        )
        c.add(
            render_icon(
                name,
                x=mid_x - 14.0 - badge_sz,
                y=icon_cy - badge_sz * 0.5,
                size=badge_sz,
                variant="badge",
            ),
            layer="nodes",
        )
        c.add(
            render_icon(
                name,
                x=mid_x + 14.0,
                y=icon_cy - outline_sz * 0.5,
                size=outline_sz,
                variant="outline",
            ),
            layer="nodes",
        )
        c.label(
            mid_x,
            y + 70.0,
            name,
            font_pt=7.2,
            color="ink",
            anchor="middle",
            bold=True,
        )

    c.label(
        c.w * 0.5,
        c.h - 10.0,
        "render_icon(name, x, y, size=20.0, variant='badge'|'outline')  ·  Zero external SVG assets",
        font_pt=6.8,
        color="muted",
        anchor="middle",
    )
    return c


# ---------------------------------------------------------------------------
# 2. specimen_tensors.png (CVPR double, 495 pt)
# ---------------------------------------------------------------------------
def _showcase_card(c: ArchCanvas, x: float, y: float, w: float, h: float, title: str) -> Dict[str, Any]:
    """Crisp academic gallery cell (rx=6.0) for specimen_tensors.png."""
    c.add(
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
        f'rx="6.0" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.0"/>',
        layer="containers",
    )
    c.label(x + 11.0, y + 20.0, title, font_pt=6.8, color="ink", anchor="start", bold=True)
    return {"x": x, "y": y, "w": w, "h": h}


def build_specimen_tensors() -> ArchCanvas:
    """4-row API catalog of all 14 tensors.py primitives + canvas.py academic silhouettes."""
    c = ArchCanvas(venue="cvpr", layout="double", height_pt=382.0)

    c.label(
        20,
        28,
        "CV 3D Tensor, Domain & Silhouette Primitives (14 Tensors + Shapes)",
        font_pt=8.9,
        color="ink",
        anchor="start",
        bold=True,
    )
    c.label(
        970,
        28,
        "tensors.py & canvas.py · Anchor API",
        font_pt=6.7,
        color="muted",
        anchor="end",
    )

    # ---------------- Row 1 (y=44..214, h=170) ----------------
    r1_y, r1_h = 44.0, 170.0

    # 1. cuboid_3d
    _showcase_card(c, 20, r1_y, 130, r1_h, "1. cuboid_3d")
    T.cuboid_3d(c, 36, r1_y + 52, 24, 80, depth=14, color="sky", label="F_s", dims="H×W×C")
    T.cuboid_3d(c, 88, r1_y + 68, 28, 64, depth=17, color="peach", label="F_d", dims="C_{out}")

    # 2. feature_stack
    _showcase_card(c, 162, r1_y, 134, r1_h, "2. feature_stack")
    T.feature_stack(
        c,
        190,
        r1_y + 68,
        54,
        70,
        count=4,
        dx=6.5,
        dy=-5.5,
        palette=("sky", "mint", "butter", "peach"),
        label="Bands",
        dims="H×W×B",
    )

    # 3. unet_pyramid (encoder -> decoder + horizontal skips)
    _showcase_card(c, 308, r1_y, 280, r1_h, "3. unet_pyramid (enc + dec + skips)")
    enc = T.unet_pyramid(c, 324, r1_y + 78, stages=3, mode="encoder", base_w=14, base_h=78, color="sky", gap=11, depth=9)
    dec = T.unet_pyramid(c, 470, r1_y + 78, stages=3, mode="decoder", base_w=14, base_h=78, color="peach", gap=11, depth=9)
    c.arrow([enc["right"], dec["left"]], color="muted", stroke_width=1.4)
    e0, e1 = enc["stage_anchors"][0], enc["stage_anchors"][1]
    d2, d1 = dec["stage_anchors"][2], dec["stage_anchors"][1]
    c.arrow(
        [e0["top"], (e0["top"][0], r1_y + 46), (d2["top"][0], r1_y + 46), d2["top"]],
        color="accent",
        stroke_width=1.3,
        dashed=True,
        label="Skip 1",
        label_offset=(0, -5),
        label_pt=6.2,
    )
    c.arrow([e1["top"], (e1["top"][0], r1_y + 62), (d1["top"][0], r1_y + 62), d1["top"]], color="muted", stroke_width=1.2, dashed=True)

    # 4. freq_spectrum_card (fft / wavelet / highpass)
    _showcase_card(c, 600, r1_y, 218, r1_h, "4. freq_spectrum_card")
    T.freq_spectrum_card(c, 614, r1_y + 56, 56, 56, mode="fft", label="FFT")
    T.freq_spectrum_card(c, 681, r1_y + 56, 56, 56, mode="wavelet", label="DWT")
    T.freq_spectrum_card(c, 748, r1_y + 56, 56, 56, mode="highpass", label="HighPass")

    # 5. channel_weights
    _showcase_card(c, 830, r1_y, 140, r1_h, "5. channel_weights")
    T.channel_weights(c, 855, r1_y + 50, 22, 80, bars=6, color="accent", vertical=True, label="w_c")
    T.channel_weights(c, 895, r1_y + 50, 48, 80, bars=6, color="accent2", vertical=True, label="SE")

    # ---------------- Row 2 (y=224..394, h=170) ----------------
    r2_y, r2_h = 224.0, 170.0

    # 6. blur_kernel_card (mtf / pixel_shuffle)
    _showcase_card(c, 20, r2_y, 148, r2_h, "6. blur_kernel_card")
    T.blur_kernel_card(c, 34, r2_y + 54, size=52, mode="mtf", label="MTF PSF")
    T.blur_kernel_card(c, 102, r2_y + 54, size=52, mode="pixel_shuffle", label="PS ×2")

    # 7 & 8. patch_grid & masked_grid
    _showcase_card(c, 180, r2_y, 178, r2_h, "7–8. patch & masked")
    T.patch_grid(c, 195, r2_y + 48, size=66, rows=4, cols=4, highlight=[(1, 1), (1, 2), (2, 1), (2, 2)], color="sky")
    c.label(228, r2_y + 132, "patch_grid", font_pt=6.6, color="ink", bold=True)
    T.masked_grid(c, 277, r2_y + 48, size=66, rows=4, cols=4, mask_indices=[(0, 1), (0, 2), (1, 3), (2, 0), (2, 2), (3, 1)], color="mint")
    c.label(310, r2_y + 132, "masked_grid", font_pt=6.6, color="ink", bold=True)

    # 9. token_strip
    _showcase_card(c, 370, r2_y, 142, r2_h, "9. token_strip")
    T.token_strip(c, 384, r2_y + 68, count=6, cell_w=13, cell_h=34, cls_token=True, label="[CLS] + 6 Tokens")

    # 10. isometric_grid
    _showcase_card(c, 524, r2_y, 146, r2_h, "10. isometric_grid")
    T.isometric_grid(
        c,
        546,
        r2_y + 70,
        rows=4,
        cols=4,
        cell_size=14.0,
        highlight_region=(1, 1, 3, 3, "#D7E8FF"),
        dots=True,
        label="Spatial Plane",
    )

    # 11. attention_matrix (diagonal & causal)
    _showcase_card(c, 682, r2_y, 160, r2_h, "11. attention_matrix")
    T.attention_matrix(c, 696, r2_y + 52, size=58, n=5, mode="diagonal", color="accent", label="Diag")
    T.attention_matrix(c, 770, r2_y + 52, size=58, n=5, mode="causal", color="accent2", label="Causal")

    # 12. noise_map
    _showcase_card(c, 854, r2_y, 116, r2_h, "12. noise_map")
    T.noise_map(c, 880, r2_y + 50, w=64, h=64, seed=42, intensity=0.9, label="x_T")

    # ---------------- Row 3 (y=404..574, h=170): Real Computed cv_ops Visuals + grid_cube_3d ----------------
    r3_y, r3_h = 404.0, 170.0
    scene = CV.synthesize_test_scene(112, seed=7)
    mods = CV.derive_pan_lrms_hrms(scene, ratio=4)
    fft_img = CV.compute_fft_spectrum(scene, cmap="viridis")
    dwt_img = CV.compute_wavelet_subbands(scene)["composite"]
    hp_img = CV.compute_highpass_residual(scene, mode="edge_dark")

    # 13a. cv_ops Real Computed CV Signals & 3D Sheared Slabs (Preferred over vector proxies)
    _showcase_card(c, 20, r3_y, 646, r3_h, "13a. cv_ops Real Computed Signals, 3D Sheared Slabs & Mechanism Insets")
    CV.perspective_image_slab(c, 38, r3_y + 52, 54, 54, mods["pan"], shear_y=-0.16, slices=1, label="3D PAN")
    CV.perspective_image_slab(c, 120, r3_y + 54, 52, 52, mods["lrms"], shear_y=-0.16, slices=4, label="3D LRMS")
    CV.real_image_tile(c, 214, r3_y + 50, 56, 56, fft_img, label="Real FFT")
    CV.real_image_tile(c, 294, r3_y + 50, 56, 56, dwt_img, label="Haar DWT")
    CV.real_image_tile(c, 374, r3_y + 50, 56, 56, hp_img, inline_tag="x_H", label="Residual")
    CV.deformable_sampling_inset(c, 454, r3_y + 50, 56, 56, mods["lms"], mode="rotated")
    c.label(482, r3_y + 121, "Deform 3×3", font_pt=6.4, color="ink", bold=True)
    CV.render_numbered_patch_grid(c, 534, r3_y + 50, 56, 56, scene, rows=4, cols=4, label="Patches", math_caption=False)
    c.layer_stack(608, r3_y + 46, [("LN", "lavender"), ("Conv", "mint")], strip_w=20, strip_h=64, gap=3.0, stroke="#14171A", font_pt=6.4)
    c.label(
        343,
        r3_y + 154,
        "Compute real FFT / DWT / residuals / 3D slabs from workspace images via cv_ops.py (numpy + cv2)",
        font_pt=6.3,
        color="muted",
        anchor="middle",
    )

    # 14. grid_cube_3d (LGTEUN / ScaleFormer 3D Rubik-style partitioned channel/window cube)
    _showcase_card(c, 678, r3_y, 292, r3_h, "14. grid_cube_3d (3D Rubik Tensor)")
    T.grid_cube_3d(
        c,
        712,
        r3_y + 62,
        w=54,
        h=54,
        depth=20,
        rows=3,
        cols=3,
        slices=3,
        palette=("sky", "mint", "lavender"),
        dims="H×W×C",
    )
    T.grid_cube_3d(
        c,
        838,
        r3_y + 62,
        w=54,
        h=54,
        depth=18,
        rows=4,
        cols=4,
        slices=2,
        palette=("peach", "butter"),
        dims="Window",
    )

    # ---------------- Row 4 (y=584..754, h=170): zoom_callout + Academic Silhouettes ----------------
    r4_y, r4_h = 584.0, 170.0

    # 13b. zoom_callout live demo
    _showcase_card(c, 20, r4_y, 356, r4_h, "13b. zoom_callout (Projection Cone)")
    m_in = c.module_box(38, r4_y + 34, 68, 30, "Input", role="sky", font_pt=6.6)
    m_core = c.module_box(144, r4_y + 32, 98, 34, "Fusion Core", role="peach", hero=True, font_pt=6.8)
    m_out = c.module_box(280, r4_y + 34, 74, 30, "Output", role="mint", font_pt=6.6)
    c.arrow([m_in["right"], m_core["left"]], stroke_width=1.4)
    c.arrow([m_core["right"], m_out["left"]], stroke_width=1.4)

    zoom_box = c.stage_group(
        38,
        r4_y + 98,
        316,
        60,
        title="Expanded Block Internals",
        fill="#FFFFFF",
        stroke="accent",
        dashed=True,
        rx=6.0,
        title_pt=6.5,
        fill_opacity=0.95,
    )
    T.zoom_callout(c, m_core, zoom_box, color="accent", fill_cone=True, opacity=0.14)
    z1 = c.module_box(54, r4_y + 124, 68, 26, "DWConv", role="sky", font_pt=6.5)
    z2 = c.module_box(144, r4_y + 124, 72, 26, "Attn Gate", role="lavender", font_pt=6.5)
    z_op = c.op_node(246, r4_y + 137, "+", r=8.5, color="accent")
    z3 = c.module_box(276, r4_y + 124, 60, 26, "Proj", role="peach", font_pt=6.5)
    c.arrow([z1["right"], z2["left"]], stroke_width=1.3)
    c.arrow([z2["right"], z_op["left"]], stroke_width=1.3)
    c.arrow([z_op["right"], z3["left"]], stroke_width=1.3)

    # Academic Silhouettes & Connectors (canvas.py De-AI calibration showcase)
    _showcase_card(c, 388, r4_y, 582, r4_h, "ArchCanvas Academic Silhouettes & Connector Styles (canvas.py)")
    tr_enc = c.trapezoid_box(408, r4_y + 42, 76, 54, direction="right", label="Enc.", role="sky", font_pt=7.0)
    bow = c.bowtie_box(516, r4_y + 40, 86, 58, label="UNet\nPrior", role="peach", status="frozen", font_pt=6.9)
    tr_dec = c.trapezoid_box(634, r4_y + 42, 76, 54, direction="left", label="Dec.", role="mint", font_pt=7.0)
    wc = c.module_box(742, r4_y + 46, 94, 46, "White Card\n(ARNet)", role="sky", white_card=True, status="trainable", font_pt=6.8)
    dim = c.module_box(862, r4_y + 46, 88, 46, "Baseline\n(α=0.38)", role="mist", opacity=0.38, font_pt=6.8)

    c.arrow([tr_enc["right"], bow["left"]], style="flow")
    c.arrow([bow["right"], tr_dec["left"]], style="flow")
    c.arrow([tr_dec["right"], wc["left"]], style="flow")
    c.arrow([wc["right"], dim["left"]], style="flow")

    # Bottom row of connector styles + junction_dot & op_node("-") inside the silhouette card
    y_arr = r4_y + 136
    c.arrow([(408, y_arr), (510, y_arr)], style="skip_thick", label="skip_thick", label_offset=(0, -9), label_pt=6.3)
    c.arrow([(536, y_arr), (636, y_arr)], style="gradient", label="gradient", label_offset=(0, -8), label_pt=6.3)
    c.arrow([(662, y_arr), (766, y_arr)], style="init", label="init", label_offset=(0, -8), label_pt=6.3)
    # T-junction branch dot + minus operator ⊖
    c.arrow([(792, y_arr), (898, y_arr)], style="flow", label="junction_dot & ⊖", label_offset=(22, -13), label_pt=6.2)
    c.junction_dot(836, y_arr, r=2.6)
    c.arrow([(836, y_arr), (836, y_arr + 20)], style="flow")
    c.op_node(916, y_arr, "-", r=9.5)

    return c


# ---------------------------------------------------------------------------
# Registry & Runner (API primitive & icon reference catalogs ONLY)
# ---------------------------------------------------------------------------
SPECIMENS: List[Tuple[str, str, str, Callable[[], ArchCanvas]]] = [
    ("specimen_icons", "cvpr", "double", build_specimen_icons),
    ("specimen_tensors", "cvpr", "double", build_specimen_tensors),
]


def build_all(
    out_dir: Path = EXAMPLES_DIR,
    only: str | None = None,
    dpi: int = 300,
    keep_dir: Path | None = None,
) -> Dict[str, Dict[str, Any]]:
    """Build and strictly audit selected (or both) API primitive/icon catalogs."""
    out_dir.mkdir(parents=True, exist_ok=True)
    selected = [s for s in SPECIMENS if only is None or s[0] == only]
    if not selected:
        valid = ", ".join(s[0] for s in SPECIMENS)
        raise ValueError(f"Unknown specimen {only!r}. Valid specimens: {valid}")

    reports: Dict[str, Dict[str, Any]] = {}
    all_passed = True

    def _run_in(build_dir: Path) -> None:
        nonlocal all_passed
        for name, venue, layout, builder in selected:
            canvas = builder()
            width_pt = get_width_pt(venue, layout)
            svg_path = build_dir / f"{name}.svg"
            pdf_path = build_dir / f"{name}.pdf"
            png_path = out_dir / f"{name}.png"
            canvas.save(svg_path)
            report = render_pdf_and_png(
                svg_path=svg_path,
                out_pdf=pdf_path,
                out_png=png_path,
                width_pt=width_pt,
                dpi=dpi,
            )
            reports[name] = report
            status = "PASS" if report["passed"] else "FAIL"
            pg = report.get("pdf_pages", "?")
            pg_sz = report.get("pdf_page_pt")
            sz_txt = f"{pg_sz[0]:.2f}x{pg_sz[1]:.2f}pt" if pg_sz else f"{report['width_pt']}x{report['height_pt']}pt"
            print(
                f"[{status}] {name:20s} | {venue:7s}/{layout:6s} | "
                f"Pages={pg} | {sz_txt:18s} | "
                f"min_font={report['min_font_pt']}pt | warnings={len(report['warnings'])}"
            )
            if not report["passed"]:
                all_passed = False
                for w in report["warnings"]:
                    print(f"       [WARN] {w}")
                for t in report["tiny_texts"]:
                    print(f"       [TINY] {t}")
                for b in report["heavy_black_cards"]:
                    print(f"       [BLK ] {b}")
                for o in report["out_of_bounds"]:
                    print(f"       [OOB ] {o}")

    if keep_dir is not None:
        keep_dir.mkdir(parents=True, exist_ok=True)
        _run_in(keep_dir)
    else:
        with tempfile.TemporaryDirectory(prefix="cv_arch_specimens_") as tmp:
            _run_in(Path(tmp))

    if not all_passed:
        raise RuntimeError("One or more API catalog specimens failed --strict audit.")
    return reports


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--only", type=str, default=None, help="Build only one named catalog specimen")
    ap.add_argument("--out-dir", type=Path, default=EXAMPLES_DIR, help="Output directory for PNGs")
    ap.add_argument("--keep-dir", type=Path, default=None, help="Optional directory to keep intermediate SVG/PDF")
    ap.add_argument("--dpi", type=int, default=300, help="Raster DPI for output PNGs (default: 300)")
    args = ap.parse_args(argv)
    try:
        build_all(out_dir=args.out_dir, only=args.only, dpi=args.dpi, keep_dir=args.keep_dir)
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
