#!/usr/bin/env python3
"""Reproducible builder for the 2 API primitive & state-indicator reference catalogs.

Generates strict-audited, 300-DPI reference sheets under
``../references/examples/`` documenting the exact visual appearance of the
built-in SVG library:
  1. ``specimen_icons.png``   -- 4 academic parameter-state indicators (outline & badge)
  2. ``specimen_tensors.png`` -- 3-row catalog of the 12 geometric ``tensors.py`` primitives,
                                 real ``cv_ops.py`` computed visuals, and ``canvas.py``
                                 sharp-elbow silhouettes & layout helpers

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
    """Compact 4-card catalog of the 4 academic parameter-state micro-icons."""
    c = ArchCanvas(venue="cvpr", layout="double", height_pt=108.0, style="classic_ink")

    c.label(
        22,
        26,
        "Academic Parameter-State Indicators (4 Pure-SVG Icons)",
        font_pt=9.2,
        color="ink",
        anchor="start",
        bold=True,
    )
    c.label(
        968,
        26,
        "Left: outline (default)  ·  Right: badge (opt-in)  ·  Operators use geometry/math, never web icons",
        font_pt=6.4,
        color="muted",
        anchor="end",
    )

    items = [
        ("snowflake", "Frozen Weights", "#EEF6FC", "#0284C7"),
        ("flame", "Trainable Params", "#FFF4EC", "#EA580C"),
        ("lock", "Locked Prior", "#FEF9E8", "#D97706"),
        ("unlock", "Fine-Tuned", "#EEF9F2", "#16A34A"),
    ]
    assert tuple(it[0] for it in items) == ICON_NAMES

    margin_x = 22.0
    gap = 14.0
    card_w = (c.w - 2 * margin_x - 3 * gap) / 4.0
    card_y = 44.0
    card_h = 132.0
    xs = c.row(margin_x, [card_w] * 4, gap=gap)

    for (name, desc, bg_tint, accent_hex), x in zip(items, xs):
        c.add(
            f'<rect x="{x:.2f}" y="{card_y:.2f}" width="{card_w:.2f}" height="{card_h:.2f}" '
            f'rx="2.6" fill="{bg_tint}" stroke="{accent_hex}" stroke-opacity="0.45" stroke-width="1.0"/>',
            layer="containers",
        )
        mid_x = x + card_w * 0.5
        icon_cy = card_y + 44.0
        c.add(
            f'<line x1="{mid_x:.2f}" y1="{card_y + 22.0:.2f}" x2="{mid_x:.2f}" y2="{card_y + 66.0:.2f}" '
            f'stroke="#CBD5E1" stroke-width="0.9"/>',
            layer="containers",
        )
        c.add(render_icon(name, x=mid_x - 42.0, y=icon_cy - 13.0, size=26.0, variant="outline"), layer="nodes")
        c.add(render_icon(name, x=mid_x + 14.0, y=icon_cy - 15.0, size=30.0, variant="badge"), layer="nodes")
        c.label(mid_x, card_y + 94.0, name, font_pt=7.6, color="ink", bold=True)
        c.label(mid_x, card_y + 114.0, desc, font_pt=6.4, color="muted")

    c.label(
        c.w * 0.5,
        c.h - 10.0,
        "render_icon(name, x, y, size=16.0, variant='outline'|'badge')",
        font_pt=6.5,
        color="muted",
    )
    return c


# ---------------------------------------------------------------------------
# 2. specimen_tensors.png (CVPR double, 495 pt)
# ---------------------------------------------------------------------------
def _showcase_card(c: ArchCanvas, x: float, y: float, w: float, h: float, title: str) -> Dict[str, Any]:
    """Crisp academic gallery cell (rx=2.4) for specimen_tensors.png."""
    c.add(
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
        f'rx="2.4" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.0"/>',
        layer="containers",
    )
    c.label(x + 11.0, y + 20.0, title, font_pt=6.8, color="ink", anchor="start", bold=True)
    return {"x": x, "y": y, "w": w, "h": h}


def build_specimen_tensors() -> ArchCanvas:
    """3-row API catalog of the 12 geometric tensors.py primitives, real cv_ops signals & sharp silhouettes."""
    c = ArchCanvas(venue="cvpr", layout="double", height_pt=302.0, style="classic_ink")

    c.label(
        20,
        28,
        "CV Geometric Tensors, Real cv_ops Signals & Sharp-Elbow Silhouettes",
        font_pt=8.9,
        color="ink",
        anchor="start",
        bold=True,
    )
    c.label(
        970,
        28,
        "tensors.py · cv_ops.py · canvas.py",
        font_pt=6.7,
        color="muted",
        anchor="end",
    )

    # ---------------- Row 1 (y=44..214, h=170) ----------------
    r1_y, r1_h = 44.0, 170.0

    # 1. cuboid_3d
    _showcase_card(c, 20, r1_y, 134, r1_h, "1. cuboid_3d")
    T.cuboid_3d(c, 36, r1_y + 52, 24, 80, depth=14, color="sky", label="F_s", dims="H×W×C")
    T.cuboid_3d(c, 90, r1_y + 68, 28, 64, depth=17, color="peach", label="F_d", dims="C_{out}")

    # 2. feature_stack
    _showcase_card(c, 166, r1_y, 136, r1_h, "2. feature_stack")
    T.feature_stack(
        c,
        196,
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

    # 3. unet_pyramid (encoder -> decoder + sharp orthogonal skips)
    _showcase_card(c, 314, r1_y, 286, r1_h, "3. unet_pyramid (enc + dec + skips)")
    enc = T.unet_pyramid(c, 330, r1_y + 78, stages=3, mode="encoder", base_w=14, base_h=78, color="sky", gap=11, depth=9)
    dec = T.unet_pyramid(c, 478, r1_y + 78, stages=3, mode="decoder", base_w=14, base_h=78, color="peach", gap=11, depth=9)
    c.arrow([enc["right"], dec["left"]], color="muted", stroke_width=1.25)
    e0, e1 = enc["stage_anchors"][0], enc["stage_anchors"][1]
    d2, d1 = dec["stage_anchors"][2], dec["stage_anchors"][1]
    c.arrow(
        [e0["top"], (e0["top"][0], r1_y + 46), (d2["top"][0], r1_y + 46), d2["top"]],
        color="accent",
        stroke_width=1.15,
        dashed=True,
        label="Skip 1",
        label_offset=(0, -5),
        label_pt=6.2,
    )
    c.arrow([e1["top"], (e1["top"][0], r1_y + 62), (d1["top"][0], r1_y + 62), d1["top"]], color="muted", stroke_width=1.1, dashed=True)

    # 4. channel_weights
    _showcase_card(c, 612, r1_y, 146, r1_h, "4. channel_weights")
    T.channel_weights(c, 638, r1_y + 50, 22, 80, bars=6, color="accent", vertical=True, label="w_c")
    T.channel_weights(c, 682, r1_y + 50, 48, 80, bars=6, color="accent2", vertical=True, label="SE")

    # 5. grid_cube_3d
    _showcase_card(c, 770, r1_y, 200, r1_h, "5. grid_cube_3d")
    T.grid_cube_3d(c, 792, r1_y + 62, w=48, h=48, depth=16, rows=3, cols=3, slices=3, palette=("sky", "mint", "lavender"), dims="H×W×C")
    T.grid_cube_3d(c, 884, r1_y + 62, w=48, h=48, depth=14, rows=4, cols=4, slices=2, palette=("peach", "butter"), dims="Window")

    # ---------------- Row 2 (y=224..394, h=170) ----------------
    r2_y, r2_h = 224.0, 170.0

    # 6–7. patch_grid & masked_grid
    _showcase_card(c, 20, r2_y, 180, r2_h, "6–7. patch & masked")
    T.patch_grid(c, 35, r2_y + 48, size=66, rows=4, cols=4, highlight=[(1, 1), (1, 2), (2, 1), (2, 2)], color="sky")
    c.label(68, r2_y + 134, "patch_grid", font_pt=6.6, color="ink", bold=True)
    T.masked_grid(c, 118, r2_y + 48, size=66, rows=4, cols=4, mask_indices=[(0, 1), (0, 2), (1, 3), (2, 0), (2, 2), (3, 1)], color="mint")
    c.label(151, r2_y + 134, "masked_grid", font_pt=6.6, color="ink", bold=True)

    # 8. token_strip
    _showcase_card(c, 212, r2_y, 146, r2_h, "8. token_strip")
    T.token_strip(c, 228, r2_y + 68, count=6, cell_w=13, cell_h=34, cls_token=True, label="[CLS] + 6 Tokens")

    # 9. isometric_grid
    _showcase_card(c, 370, r2_y, 152, r2_h, "9. isometric_grid")
    T.isometric_grid(
        c,
        396,
        r2_y + 70,
        rows=4,
        cols=4,
        cell_size=14.0,
        highlight_region=(1, 1, 3, 3, "#D7E8FF"),
        dots=True,
        label="Spatial Plane",
    )

    # 10. attention_matrix
    _showcase_card(c, 534, r2_y, 166, r2_h, "10. attention_matrix")
    T.attention_matrix(c, 550, r2_y + 52, size=58, n=5, mode="diagonal", color="accent", label="Diag")
    T.attention_matrix(c, 626, r2_y + 52, size=58, n=5, mode="causal", color="accent2", label="Causal")

    # 11. image_card (real bundled domain tiles, zero synthetic clipart)
    _showcase_card(c, 712, r2_y, 258, r2_h, "11. image_card (Real Assets)")
    T.image_card(c, 730, r2_y + 52, 54, 54, proxy="pan", caption="PAN")
    T.image_card(c, 804, r2_y + 52, 54, 54, proxy="lrms", stacked=3, caption="LRMS")
    T.image_card(c, 892, r2_y + 52, 54, 54, proxy="ir", caption="IR")

    # ---------------- Row 3 (y=404..590, h=186): Real cv_ops + zoom_callout + Silhouettes ----------------
    r3_y, r3_h = 404.0, 186.0
    scene = CV.load_sample_image("remote_urban", size=(112, 112))
    mods = CV.derive_pan_lrms_hrms(scene, ratio=4)
    fft_img = CV.compute_fft_spectrum(scene, cmap="viridis")
    dwt_img = CV.compute_wavelet_subbands(scene)["composite"]
    hp_img = CV.compute_highpass_residual(scene, mode="edge_dark")

    # 12a. cv_ops Real Computed Signals
    _showcase_card(c, 20, r3_y, 526, r3_h, "12a. cv_ops Real Computed Signals & Mechanism Insets")
    CV.perspective_image_slab(c, 34, r3_y + 56, 52, 52, mods["pan"], shear_y=-0.16, slices=1, label="3D PAN")
    CV.spectral_slab(c, 110, r3_y + 58, 50, 50, mods["lrms"], slices=4, label="Spectral")
    CV.real_image_tile(c, 194, r3_y + 54, 52, 52, fft_img, label="Real FFT")
    CV.real_image_tile(c, 260, r3_y + 54, 52, 52, dwt_img, label="Haar DWT")
    CV.real_image_tile(c, 326, r3_y + 54, 52, 52, hp_img, inline_tag="x_H", label="Residual")
    CV.deformable_sampling_inset(c, 392, r3_y + 54, 52, 52, mods["lms"], mode="rotated")
    c.label(418, r3_y + 123, "Deform 3×3", font_pt=6.4, color="ink", bold=True)
    CV.render_numbered_patch_grid(c, 458, r3_y + 54, 52, 52, scene, rows=4, cols=4, label="Patches", math_caption=False)
    c.label(283, r3_y + 162, "Real domain crops + FFT/DWT/high-pass via cv_ops.py", font_pt=6.3, color="muted")

    # 12b + 12c. zoom_callout + sharp ArchCanvas silhouettes & layout helpers
    _showcase_card(c, 558, r3_y, 412, r3_h, "12b. zoom_callout + Sharp Silhouettes & Connectors")
    tr_enc = c.trapezoid_box(576, r3_y + 38, 66, 44, direction="right", label="Enc.", role="sky", font_pt=6.8)
    bow = c.bowtie_box(666, r3_y + 36, 78, 48, label="UNet\nPrior", role="peach", status="frozen", font_pt=6.6)
    tr_dec = c.trapezoid_box(768, r3_y + 38, 66, 44, direction="left", label="Dec.", role="mint", font_pt=6.8)
    stk = c.layer_stack(858, r3_y + 32, [("LN", "lavender"), ("SiLU", "mint"), ("Conv", "sky")], strip_w=19, strip_h=54, spine=True)
    c.arrow([tr_enc["right"], bow["left"]], style="flow")
    c.arrow([bow["right"], tr_dec["left"]], style="flow")
    c.arrow([tr_dec["right"], stk["left"]], style="flow")

    z1 = c.op_pill(604, r3_y + 112, "DWConv", role="sky", w=20, h=54, font_pt=6.0)
    z2 = c.op_pill(634, r3_y + 112, "Gate", role="lavender", w=20, h=54, font_pt=6.0)
    z_op = c.op_node(680, r3_y + 139, "+", r=8.0, color="accent")
    z3 = c.op_pill(712, r3_y + 112, "Proj", role="peach", w=20, h=54, font_pt=6.0)
    z_box = c.stage_group(*c.fit_group_bbox([z1, z2, z_op, z3], pad=(12, 16, 12, 8)), title="Zoom-In", fill="#FFFFFF", stroke="accent", dashed=True, title_pt=6.0)
    T.zoom_callout(c, bow, z_box, color="accent", fill_cone=True, opacity=0.14)
    c.arrow([z2["right"], z_op["left"]], style="flow")
    c.arrow([z_op["right"], z3["left"]], style="flow")

    # Connector samples on bottom-right
    c.arrow([(782, r3_y + 122), (866, r3_y + 122)], style="skip_thick", label="skip_thick", label_offset=(0, -8), label_pt=6.0)
    c.arrow([(782, r3_y + 150), (866, r3_y + 150)], style="gradient", label="gradient", label_offset=(0, -8), label_pt=6.0)
    c.ortho_connect((890, r3_y + 122), (938, r3_y + 152), via="hvh", style="flow")
    c.junction_dot(890, r3_y + 122, r=2.4)
    c.op_node(948, r3_y + 152, "-", r=8.5)

    return c


# ---------------------------------------------------------------------------
# Registry & Runner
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
