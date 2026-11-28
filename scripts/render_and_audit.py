#!/usr/bin/env python3
"""Multi-venue exact-width SVG -> PDF + 300-DPI PNG renderer & print/craft auditor.

Uses Headless Google Chrome / Chromium, Poppler (`pdfinfo`, `pdftoppm`), and
`themes.get_width_pt`.

Audit philosophy (v2 — Reference-First & Zero False Positives on Real CV Papers):
- ``--strict`` enforces objective physical & print-readability gates ONLY:
  (1) single-page PDF at exact physical ``pt`` width,
  (2) readable font size floor (default ``>= 5.5 pt``),
  (3) zero ``viewBox`` clipping/overflow,
  (4) zero clumsy thick black borders (``>= 1.8 pt`` / SVG ``stroke-width >= 3.6``;
      crisp ``0.4–1.2 pt`` academic fine black strokes as in FDMamba / PAN-Crafter
      are 100% allowed!).
- ``--de-ai`` adds targeted checks against genuine AI-diagram tells WITHOUT
  penalizing valid 2–3 level hierarchical containers or color-keyed multi-branch
  callouts:
  (a) synthetic cartoon ``cv-image-proxy`` placeholders instead of real/computed images,
  (b) excessive circular Web-UI icon badges (``> 3`` ``cv-icon-badge``),
  (c) extreme Russian-doll dashed box nesting (depth ``>= 4``),
  (d) pure box-and-arrow Mermaid flowcharts (``>= 10`` uniform boxes & ``>= 10``
      arrows with zero embedded images, 3D tensors, packed ``layer_stack``, or
      custom mechanism schematics).
"""
from __future__ import annotations

import argparse
import base64
import colorsys
import math
import mimetypes
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

try:
    from .themes import THEMES, VENUE_LAYOUTS, get_width_pt
except ImportError:
    from themes import THEMES, VENUE_LAYOUTS, get_width_pt

CHROME_CANDIDATES = [
    os.environ.get("CHROME_PATH", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
    shutil.which("chromium-browser") or "",
    shutil.which("chrome") or "",
]

_IGNORED_CONTAINERS = frozenset({"defs", "clipPath", "mask", "pattern", "marker", "symbol", "metadata"})
_BLACK_STROKES = frozenset({"#000", "#000000", "black", "rgb(0,0,0)", "rgb(0, 0, 0)"})
_TRANSFORM_RE = re.compile(r"([a-zA-Z]+)\s*\(([^)]*)\)")
_BACKSLASH_MACRO_RE = re.compile(r"\\(?:[A-Za-z]+|[,;:!])")
_BROKEN_MACRO_STEM_RE = re.compile(r"\b(?:d?frac|tfrac|mathrm|mathbf|mathcal|mathbb|operatorname|text)\s*\{")
_BARE_SUPERSCRIPT_RE = re.compile(r"\^[A-Za-z0-9+\-\u0370-\u03FF]")
_UNDERSCORE_PAIR_RE = re.compile(r"([A-Za-z0-9\u0370-\u03FF]+)_([A-Za-z0-9\u0370-\u03FF]+)")
_EN_WORD_RE = re.compile(r"[A-Za-z]{2,}")
_PROSE_STOPWORDS = frozenset({
    "with", "from", "into", "using", "across", "between", "through",
    "same", "guide", "guided", "matched", "extract", "compute", "via",
    "for", "and", "without", "before", "after", "towards", "each",
})


def _detect_leaked_macro(txt: str) -> str | None:
    """Detect leaked LaTeX macros, bare braces, or unparsed math subscripts in rendered SVG text."""
    if not txt:
        return None
    if any(ch in txt for ch in ("\x07", "\x08", "\x0c")):
        return "control-escaped LaTeX macro (missing Python r'...' raw string)"
    if _BACKSLASH_MACRO_RE.search(txt):
        return "unresolved LaTeX backslash macro"
    if _BROKEN_MACRO_STEM_RE.search(txt):
        return "leaked LaTeX macro stem (e.g. frac{...})"
    if "{" in txt or "}" in txt:
        return "bare curly braces {}"
    if _BARE_SUPERSCRIPT_RE.search(txt):
        return "unparsed superscript '^'"
    # Skip API code call signatures like "render_icon(name, x, y, size=20.0, ...)"
    if "(" in txt and ("=" in txt or "'" in txt):
        return None
    for m in _UNDERSCORE_PAIR_RE.finditer(txt):
        lhs, rhs = m.group(1), m.group(2)
        if len(lhs) >= 3 and len(rhs) >= 2 and lhs.islower() and not rhs.isdigit():
            continue
        has_greek = any("\u0370" <= ch <= "\u03FF" for ch in (lhs + rhs))
        is_mixed_math = lhs[0].isupper() and rhs.islower()
        if len(lhs) == 1 or len(rhs) == 1 or rhs.isdigit() or has_greek or is_mixed_math:
            return f"unparsed math subscript '{lhs}_{rhs}' (use math_label)"
    return None


def find_chrome() -> str:
    for candidate in CHROME_CANDIDATES:
        if candidate and Path(candidate).is_file():
            return candidate
    raise FileNotFoundError(
        "No Chrome/Chromium executable found. Set CHROME_PATH or install Google Chrome."
    )


def _parse_num(raw: str | None) -> float | None:
    if raw is None:
        return None
    m = re.match(r"^\s*([+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+))", str(raw))
    return float(m.group(1)) if m else None


def _style_dict(elem: ET.Element) -> dict[str, str]:
    style = elem.attrib.get("style", "")
    out: dict[str, str] = {}
    for item in style.split(";"):
        if ":" in item:
            k, v = item.split(":", 1)
            out[k.strip().lower()] = v.strip()
    return out


def _get_attr(elem: ET.Element, name: str, styles: dict[str, str] | None = None) -> str:
    val = elem.attrib.get(name)
    if val is not None and val != "":
        return val
    st = styles if styles is not None else _style_dict(elem)
    return st.get(name.lower(), "")


def parse_viewbox(svg_root: ET.Element) -> tuple[float, float, float, float]:
    vb = svg_root.attrib.get("viewBox")
    if vb:
        parts = [float(p) for p in re.split(r"[\s,]+", vb.strip()) if p]
        if len(parts) == 4 and parts[2] > 0 and parts[3] > 0:
            return parts[0], parts[1], parts[2], parts[3]
    w = _parse_num(svg_root.attrib.get("width"))
    h = _parse_num(svg_root.attrib.get("height"))
    if w and h and w > 0 and h > 0:
        return 0.0, 0.0, w, h
    raise ValueError("SVG must define a valid viewBox='minX minY width height'.")


def inline_local_images(svg_text: str, svg_dir: Path) -> str:
    """Inline relative local <image href=...> files as data URIs for portability."""
    pattern = re.compile(r"""((?:xlink:)?href\s*=\s*["'])([^"']+)(["'])""")

    def repl(match: re.Match[str]) -> str:
        prefix, href, suffix = match.groups()
        if href.startswith(("data:", "http://", "https://", "#")):
            return match.group(0)
        img_path = Path(href) if Path(href).is_absolute() else (svg_dir / href)
        if not img_path.is_file():
            return match.group(0)
        mime, _ = mimetypes.guess_type(str(img_path))
        mime = mime or "image/png"
        b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
        return f"{prefix}data:{mime};base64,{b64}{suffix}"

    return pattern.sub(repl, svg_text)


_IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def _mat_mul(
    m1: tuple[float, float, float, float, float, float],
    m2: tuple[float, float, float, float, float, float],
) -> tuple[float, float, float, float, float, float]:
    a1, b1, c1, d1, e1, f1 = m1
    a2, b2, c2, d2, e2, f2 = m2
    return (
        a1 * a2 + c1 * b2,
        b1 * a2 + d1 * b2,
        a1 * c2 + c1 * d2,
        b1 * c2 + d1 * d2,
        a1 * e2 + c1 * f2 + e1,
        b1 * e2 + d1 * f2 + f1,
    )


def _apply_mat(
    m: tuple[float, float, float, float, float, float], x: float, y: float
) -> tuple[float, float]:
    a, b, c, d, e, f = m
    return (a * x + c * y + e, b * x + d * y + f)


def _parse_transform(raw: str) -> tuple[float, float, float, float, float, float]:
    mat = _IDENTITY
    if not raw:
        return mat
    for fn, args_str in _TRANSFORM_RE.findall(raw):
        nums = [float(v) for v in re.split(r"[\s,]+", args_str.strip()) if v]
        fn_l = fn.lower()
        if fn_l == "translate" and nums:
            tx = nums[0]
            ty = nums[1] if len(nums) > 1 else 0.0
            mat = _mat_mul(mat, (1.0, 0.0, 0.0, 1.0, tx, ty))
        elif fn_l == "scale" and nums:
            sx = nums[0]
            sy = nums[1] if len(nums) > 1 else sx
            mat = _mat_mul(mat, (sx, 0.0, 0.0, sy, 0.0, 0.0))
        elif fn_l == "rotate" and nums:
            rad = math.radians(nums[0])
            co, si = math.cos(rad), math.sin(rad)
            rot = (co, si, -si, co, 0.0, 0.0)
            if len(nums) >= 3:
                cx, cy = nums[1], nums[2]
                mat = _mat_mul(mat, (1.0, 0.0, 0.0, 1.0, cx, cy))
                mat = _mat_mul(mat, rot)
                mat = _mat_mul(mat, (1.0, 0.0, 0.0, 1.0, -cx, -cy))
            else:
                mat = _mat_mul(mat, rot)
        elif fn_l == "matrix" and len(nums) == 6:
            mat = _mat_mul(mat, (nums[0], nums[1], nums[2], nums[3], nums[4], nums[5]))
    return mat


def _scale_factors(m: tuple[float, float, float, float, float, float]) -> tuple[float, float]:
    a, b, c, d, _, _ = m
    return (math.hypot(a, b), math.hypot(c, d))


def _chromatic_hue_bucket(color_str: str) -> tuple[int, str] | None:
    raw = color_str.strip()
    if not raw.startswith("#"):
        return None
    hex_body = raw[1:]
    if len(hex_body) == 3:
        hex_body = "".join(ch * 2 for ch in hex_body)
    if len(hex_body) != 6:
        return None
    try:
        r = int(hex_body[0:2], 16) / 255.0
        g = int(hex_body[2:4], 16) / 255.0
        b = int(hex_body[4:6], 16) / 255.0
    except ValueError:
        return None
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if s < 0.22 or v < 0.22 or (v > 0.90 and s < 0.30):
        return None
    bucket = int((h * 360.0) // 28.0) % 13
    return bucket, f"#{hex_body.upper()}"


def audit_svg(
    svg_root: ET.Element,
    width_pt: float,
    min_font_floor_pt: float = 5.5,
    bounds_tolerance: float = 2.0,
    de_ai: bool = False,
) -> dict[str, Any]:
    """Run static print-geometry and authentic CV anti-slop checks on an SVG tree."""
    min_x, min_y, vb_w, vb_h = parse_viewbox(svg_root)
    pt_per_unit = width_pt / vb_w
    height_pt = vb_h * pt_per_unit

    font_pts: list[float] = []
    tiny_texts: list[tuple[str, float]] = []
    heavy_black_cards: list[str] = []
    out_of_bounds: list[str] = []
    leaked_macros: list[tuple[str, str]] = []

    dashed_boxes: list[tuple[float, float, float, float, str]] = []
    accent_hue_buckets: dict[int, str] = {}
    prose_bloat_texts: list[str] = []
    postage_stamp_images: list[str] = []
    web_badge_icon_count = 0
    vector_proxy_count = 0
    real_image_count = 0
    polygon_or_3d_count = 0
    layer_stack_count = 0
    filled_module_rects = 0
    horizontal_button_count = 0
    vertical_pill_count = 0
    sublabel_count = 0
    connector_arrow_count = 0

    max_x = min_x + vb_w
    max_y = min_y + vb_h

    def _check_bbox(tag: str, pts: list[tuple[float, float]], desc: str) -> None:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        bx0, bx1 = min(xs), max(xs)
        by0, by1 = min(ys), max(ys)
        if (
            bx0 < min_x - bounds_tolerance
            or bx1 > max_x + bounds_tolerance
            or by0 < min_y - bounds_tolerance
            or by1 > max_y + bounds_tolerance
        ):
            out_of_bounds.append(
                f"{tag}({desc}) bbox=[{bx0:.1f},{by0:.1f},{bx1:.1f},{by1:.1f}] outside viewBox=[{min_x:.1f},{min_y:.1f},{max_x:.1f},{max_y:.1f}]"
            )

    def _walk(
        elem: ET.Element,
        ctm: tuple[float, float, float, float, float, float],
        inherited_fs: float | None,
        layer_id: str,
        anc_classes: frozenset[str] = frozenset(),
        inside_foreign: bool = False,
    ) -> None:
        nonlocal web_badge_icon_count, vector_proxy_count, real_image_count
        nonlocal polygon_or_3d_count, layer_stack_count, filled_module_rects
        nonlocal horizontal_button_count, vertical_pill_count, sublabel_count, connector_arrow_count

        tag = elem.tag.split("}")[-1]
        if tag in _IGNORED_CONTAINERS:
            return

        cur_layer = layer_id
        elem_id = elem.attrib.get("id", "")
        if elem_id.startswith("layer-"):
            cur_layer = elem_id

        cls_tokens = set((elem.attrib.get("class") or "").split())
        merged_classes = anc_classes | frozenset(cls_tokens)
        if "cv-icon-badge" in cls_tokens:
            web_badge_icon_count += 1
        if "cv-image-proxy" in cls_tokens:
            vector_proxy_count += 1
        if "cv-layer-stack" in cls_tokens:
            layer_stack_count += 1
        if "cv-sublabel" in cls_tokens:
            sublabel_count += 1

        if tag == "foreignObject":
            fx = _parse_num(elem.attrib.get("x")) or 0.0
            fy = _parse_num(elem.attrib.get("y")) or 0.0
            fw = _parse_num(elem.attrib.get("width")) or 0.0
            fh = _parse_num(elem.attrib.get("height")) or 0.0
            if fw > 0 and fh > 0:
                corners = [
                    _apply_mat(ctm, fx, fy),
                    _apply_mat(ctm, fx + fw, fy),
                    _apply_mat(ctm, fx + fw, fy + fh),
                    _apply_mat(ctm, fx, fy + fh),
                ]
                _check_bbox("foreignObject", corners, f"{fx:.0f},{fy:.0f},{fw:.0f}x{fh:.0f}")
            fo_txt = " ".join("".join(elem.itertext()).split())
            fo_leak = _detect_leaked_macro(fo_txt)
            if fo_leak is not None:
                leaked_macros.append((fo_txt[:48], fo_leak))
            for child in elem:
                _walk(child, ctm, inherited_fs, cur_layer, merged_classes, inside_foreign=True)
            return

        if inside_foreign:
            styles = _style_dict(elem)
            fs_raw = _get_attr(elem, "font-size", styles)
            if fs_raw and not fs_raw.endswith("em"):
                fs_val = _parse_num(fs_raw)
                if fs_val is not None:
                    sx_f, sy_f = _scale_factors(ctm)
                    pt = fs_val * sy_f * pt_per_unit
                    font_pts.append(pt)
                    txt = "".join(elem.itertext()).strip().replace("\n", " ")[:40]
                    if pt < min_font_floor_pt and txt:
                        tiny_texts.append((txt, round(pt, 2)))
            for child in elem:
                _walk(child, ctm, inherited_fs, cur_layer, merged_classes, inside_foreign=True)
            return

        local_t = _parse_transform(elem.attrib.get("transform", ""))
        cur_ctm = _mat_mul(ctm, local_t) if local_t != _IDENTITY else ctm
        sx, sy = _scale_factors(cur_ctm)
        styles = _style_dict(elem)

        fs_raw = _get_attr(elem, "font-size", styles)
        fs_val = _parse_num(fs_raw)
        cur_fs = fs_val if fs_val is not None else inherited_fs

        if tag == "image":
            real_image_count += 1
            iw = _parse_num(elem.attrib.get("width")) or 0.0
            ih = _parse_num(elem.attrib.get("height")) or 0.0
            if iw > 0 and ih > 0:
                max_side_pt = max(iw * sx, ih * sy) * pt_per_unit
                in_micro_grid = bool(
                    merged_classes & {"cv-real-patch-grid", "cv-wavelet-stack", "cv-multiscale-strip"}
                )
                if not in_micro_grid and max_side_pt < 20.0:
                    postage_stamp_images.append(
                        f"image({iw:.0f}x{ih:.0f} -> {max_side_pt:.1f}pt < 20pt)"
                    )
                elif in_micro_grid and "cv-real-patch-grid" not in merged_classes and max_side_pt < 12.0:
                    postage_stamp_images.append(
                        f"subband/pyramid tile({iw:.0f}x{ih:.0f} -> {max_side_pt:.1f}pt < 12pt)"
                    )

        elif tag == "polygon":
            polygon_or_3d_count += 1

        elif tag in ("text", "tspan"):
            eff_pt = (cur_fs * sy * pt_per_unit) if cur_fs is not None else 7.5
            if fs_val is not None:
                pt = fs_val * sy * pt_per_unit
                font_pts.append(pt)
                txt = "".join(elem.itertext()).strip().replace("\n", " ")[:40]
                if pt < min_font_floor_pt and txt:
                    tiny_texts.append((txt, round(pt, 2)))
            tfill = _get_attr(elem, "fill", styles)
            hue_info = _chromatic_hue_bucket(tfill)
            if hue_info is not None:
                accent_hue_buckets.setdefault(hue_info[0], hue_info[1])
            if tag == "text":
                tx = _parse_num(elem.attrib.get("x"))
                ty = _parse_num(elem.attrib.get("y"))
                full_raw = "".join(elem.itertext())
                full_txt = " ".join(full_raw.split())
                short_txt = full_txt[:24]
                px, py = (0.0, 0.0)
                if tx is not None and ty is not None and short_txt:
                    px, py = _apply_mat(cur_ctm, tx, ty)
                    if (
                        px < min_x - bounds_tolerance
                        or px > max_x + bounds_tolerance
                        or py < min_y - bounds_tolerance
                        or py > max_y + bounds_tolerance
                    ):
                        out_of_bounds.append(
                            f"text({short_txt!r}) anchor=({px:.1f},{py:.1f}) outside viewBox"
                        )

                # Check 2 (Strict): Leaked LaTeX macros / bare braces / bare math subscripts
                leak_reason = _detect_leaked_macro(full_raw.strip())
                if leak_reason is not None:
                    leaked_macros.append((full_txt[:48], leak_reason))

                # Check 1 (De-AI): Prose bloat inside non-legend, non-top-title <text>
                in_legend = bool(merged_classes & {"legend-bar", "legend-card"})
                in_repeat = "stage-repeat" in merged_classes
                is_top_banner_title = (
                    tx is not None
                    and ty is not None
                    and py <= min_y + 36.0
                    and cur_layer != "layer-nodes"
                    and eff_pt >= 8.2
                )
                is_code_footer = "(" in full_txt and ("=" in full_txt or "'" in full_txt)
                if full_txt and not in_legend and not in_repeat and not is_top_banner_title and not is_code_footer:
                    en_words = _EN_WORD_RE.findall(full_txt)
                    if "cv-container-title" in merged_classes:
                        if len(full_txt) > 44 or len(en_words) >= 7:
                            prose_bloat_texts.append(full_txt[:56])
                    elif "cv-math-label" in merged_classes:
                        if len(en_words) >= 5:
                            prose_bloat_texts.append(full_txt[:56])
                    else:
                        is_prose_phrase = len(en_words) >= 4 and (
                            full_txt == full_txt.lower()
                            or any(w.lower() in _PROSE_STOPWORDS for w in en_words)
                        )
                        if (len(full_txt) > 26 and len(en_words) >= 3) or len(en_words) >= 5 or is_prose_phrase:
                            prose_bloat_texts.append(full_txt[:56])

        elif tag in ("path", "line") and cur_layer in ("layer-connectors", ""):
            lstroke = _get_attr(elem, "stroke", styles)
            hue_info = _chromatic_hue_bucket(lstroke)
            if hue_info is not None:
                accent_hue_buckets.setdefault(hue_info[0], hue_info[1])
            if _get_attr(elem, "marker-end", styles):
                connector_arrow_count += 1

        elif tag == "rect":
            rx0 = _parse_num(elem.attrib.get("x")) or 0.0
            ry0 = _parse_num(elem.attrib.get("y")) or 0.0
            rw = _parse_num(elem.attrib.get("width")) or 0.0
            rh = _parse_num(elem.attrib.get("height")) or 0.0
            rrx = _parse_num(_get_attr(elem, "rx", styles)) or 0.0

            stroke = _get_attr(elem, "stroke", styles).strip().lower()
            sw = _parse_num(_get_attr(elem, "stroke-width", styles)) or 0.0
            dash = _get_attr(elem, "stroke-dasharray", styles).strip().lower()
            fill = _get_attr(elem, "fill", styles).strip().lower()
            has_dash = bool(dash) and dash != "none"

            w_svg = rw * sx
            h_svg = rh * sy
            w_pt = w_svg * pt_per_unit
            h_pt = h_svg * pt_per_unit
            sw_pt = sw * ((sx + sy) / 2.0) * pt_per_unit

            # Allow crisp fine dark strokes (0.4-1.4 pt, e.g. FDMamba / PAN-Crafter);
            # only flag genuinely thick clumsy >= 1.5 pt pure-black boxes.
            if (
                w_pt >= 35.0
                and h_pt >= 18.0
                and fill not in ("", "none", "transparent")
                and stroke in _BLACK_STROKES
                and sw_pt >= 1.45
                and not has_dash
            ):
                heavy_black_cards.append(
                    f"rect({rw:.0f}x{rh:.0f}, fill={fill}, stroke={stroke}, sw={sw} [{sw_pt:.2f}pt])"
                )

            if cur_layer == "layer-nodes" and not has_dash and fill not in ("", "none", "transparent"):
                if w_pt >= 16.0 and h_pt >= 10.0:
                    filled_module_rects += 1
                in_composite = bool(
                    merged_classes
                    & {"cv-math-bg", "cv-real-patch-grid", "cv-wavelet-stack", "cv-multiscale-strip", "cv-mechanism-inset"}
                )
                if not in_composite and rrx >= 2.0:
                    if h_svg >= 34.0 and w_svg >= 12.0 and h_svg >= 1.8 * w_svg:
                        vertical_pill_count += 1
                    elif w_svg * h_svg >= 2000.0 and w_svg > 1.35 * h_svg:
                        horizontal_button_count += 1

            if rw > 0 and rh > 0:
                corners = [
                    _apply_mat(cur_ctm, rx0, ry0),
                    _apply_mat(cur_ctm, rx0 + rw, ry0),
                    _apply_mat(cur_ctm, rx0 + rw, ry0 + rh),
                    _apply_mat(cur_ctm, rx0, ry0 + rh),
                ]
                _check_bbox("rect", corners, f"{rx0:.0f},{ry0:.0f},{rw:.0f}x{rh:.0f}")
                if has_dash and "legend-card-frame" not in merged_classes and w_pt >= 35.0 and h_pt >= 20.0:
                    xs = [p[0] for p in corners]
                    ys = [p[1] for p in corners]
                    dashed_boxes.append(
                        (min(xs), min(ys), max(xs), max(ys), f"{rx0:.0f},{ry0:.0f},{rw:.0f}x{rh:.0f}")
                    )

        elif tag == "circle":
            cx = _parse_num(elem.attrib.get("cx"))
            cy = _parse_num(elem.attrib.get("cy"))
            r = _parse_num(elem.attrib.get("r"))
            if cx is not None and cy is not None and r is not None and r > 0:
                corners = [
                    _apply_mat(cur_ctm, cx - r, cy - r),
                    _apply_mat(cur_ctm, cx + r, cy - r),
                    _apply_mat(cur_ctm, cx + r, cy + r),
                    _apply_mat(cur_ctm, cx - r, cy + r),
                ]
                _check_bbox("circle", corners, f"cx={cx:.0f},cy={cy:.0f},r={r:.1f}")

        elif tag == "ellipse":
            cx = _parse_num(elem.attrib.get("cx"))
            cy = _parse_num(elem.attrib.get("cy"))
            erx = _parse_num(elem.attrib.get("rx"))
            ery = _parse_num(elem.attrib.get("ry"))
            if cx is not None and cy is not None and erx and ery:
                corners = [
                    _apply_mat(cur_ctm, cx - erx, cy - ery),
                    _apply_mat(cur_ctm, cx + erx, cy - ery),
                    _apply_mat(cur_ctm, cx + erx, cy + ery),
                    _apply_mat(cur_ctm, cx - erx, cy + ery),
                ]
                _check_bbox("ellipse", corners, f"cx={cx:.0f},cy={cy:.0f}")

        for child in elem:
            _walk(child, cur_ctm, cur_fs, cur_layer, merged_classes, inside_foreign=False)

    _walk(svg_root, _IDENTITY, None, "")

    nested_dashed_containers: list[str] = []
    max_dashed_depth = 1 if dashed_boxes else 0
    for i, (ax0, ay0, ax1, ay1, adesc) in enumerate(dashed_boxes):
        parents = 0
        for j, (bx0, by0, bx1, by1, _) in enumerate(dashed_boxes):
            if i == j:
                continue
            same_box = (
                abs(ax0 - bx0) < 2.0 and abs(ay0 - by0) < 2.0 and abs(ax1 - bx1) < 2.0 and abs(ay1 - by1) < 2.0
            )
            if not same_box and bx0 <= ax0 + 2.0 and by0 <= ay0 + 2.0 and bx1 >= ax1 - 2.0 and by1 >= ay1 - 2.0:
                parents += 1
        depth = parents + 1
        if depth > max_dashed_depth:
            max_dashed_depth = depth
        if depth >= 4:
            nested_dashed_containers.append(f"dashed rect({adesc}) nested at depth={depth}")

    # Check 5b: Cloned uniform dashed stage boxes (>= 4 boxes with identical w x h within < 1.0 SVG px)
    cloned_stage_boxes: list[str] = []
    for i, (ax0, ay0, ax1, ay1, _) in enumerate(dashed_boxes):
        aw, ah = ax1 - ax0, ay1 - ay0
        matches = [
            desc
            for (bx0, by0, bx1, by1, desc) in dashed_boxes
            if abs((bx1 - bx0) - aw) < 1.0 and abs((by1 - by0) - ah) < 1.0
        ]
        if len(matches) >= 4:
            cloned_stage_boxes = matches
            break

    accent_colors_used = sorted(accent_hue_buckets.values())
    horizontal_button_bias = horizontal_button_count >= 4 and horizontal_button_count > max(
        2, int(vertical_pill_count * 1.5)
    )
    pure_box_flowchart = (
        filled_module_rects >= 10
        and connector_arrow_count >= 9
        and real_image_count == 0
        and polygon_or_3d_count == 0
        and layer_stack_count == 0
    )

    de_ai_warnings: list[str] = []
    if prose_bloat_texts:
        sample = "; ".join(repr(s) for s in prose_bloat_texts[:3])
        de_ai_warnings.append(
            f"Prose bloat in figure ({len(prose_bloat_texts)} long/sentence label(s), e.g. {sample}): "
            "replace explanatory English phrases with math symbols or visual CV primitives"
        )
    if horizontal_button_bias:
        de_ai_warnings.append(
            f"Horizontal button bias ({horizontal_button_count} wide flat boxes vs {vertical_pill_count} vertical pills): "
            "convert horizontal-flow operators to -90 deg narrow vertical capsules (c.op_pill / c.layer_stack)"
        )
    if sublabel_count > 1:
        de_ai_warnings.append(
            f"Sublabel card abuse ({sublabel_count} two-line UI subtitle cards > 1): "
            "open modules with stage_group + internal op_pill/layer_stack instead of black-box subtitle cards"
        )
    if postage_stamp_images:
        de_ai_warnings.append(
            f"Postage-stamp primary image(s) ({len(postage_stamp_images)} image(s) < 20pt, e.g. {postage_stamp_images[0]}): "
            "enlarge input/output visual tiles to >= 20pt (>= 40 SVG units)"
        )
    if cloned_stage_boxes:
        de_ai_warnings.append(
            f"Cloned uniform dashed stage boxes ({len(cloned_stage_boxes)} boxes with identical dimensions): "
            "step stage heights across multi-scale pyramid resolutions or collapse via ×N repeat notation"
        )
    if nested_dashed_containers:
        de_ai_warnings.append(
            f"Extreme dashed container nesting (max depth={max_dashed_depth} >= 4): simplify container hierarchy"
        )
    if web_badge_icon_count > 3:
        de_ai_warnings.append(
            f"{web_badge_icon_count} circular Web-UI badge icons (> 3): avoid SaaS icon clutter"
        )
    if vector_proxy_count > 0:
        de_ai_warnings.append(
            f"{vector_proxy_count} synthetic vector image_card proxy(ies): use real images or cv_ops derived features"
        )
    if pure_box_flowchart:
        de_ai_warnings.append(
            f"Pure box-and-arrow flowchart ({filled_module_rects} boxes, {connector_arrow_count} arrows, 0 real images/3D tensors/layer_stacks): "
            "embed real/computed CV feature maps and pack sequential ops with layer_stack"
        )

    warnings: list[str] = []
    if tiny_texts:
        warnings.append(f"{len(tiny_texts)} text node(s) below {min_font_floor_pt:.1f}pt")
    if heavy_black_cards:
        warnings.append(f"{len(heavy_black_cards)} heavy thick-black card(s)")
    if out_of_bounds:
        warnings.append(f"{len(out_of_bounds)} out-of-bounds element(s)")
    if leaked_macros:
        sample_leak = "; ".join(f"{t!r} ({why})" for t, why in leaked_macros[:3])
        warnings.append(f"{len(leaked_macros)} leaked LaTeX/math token(s): {sample_leak}")
    if de_ai and de_ai_warnings:
        warnings.extend(de_ai_warnings)

    return {
        "viewBox": (vb_w, vb_h),
        "viewBox_full": (min_x, min_y, vb_w, vb_h),
        "width_pt": round(width_pt, 2),
        "height_pt": round(height_pt, 2),
        "width_in": round(width_pt / 72.0, 3),
        "height_in": round(height_pt / 72.0, 3),
        "pt_per_unit": round(pt_per_unit, 4),
        "font_count": len(font_pts),
        "min_font_pt": round(min(font_pts), 2) if font_pts else None,
        "median_font_pt": round(statistics.median(font_pts), 2) if font_pts else None,
        "max_font_pt": round(max(font_pts), 2) if font_pts else None,
        "tiny_texts": tiny_texts[:15],
        "heavy_black_cards": heavy_black_cards[:10],
        "out_of_bounds": out_of_bounds[:15],
        "leaked_macros": leaked_macros[:15],
        "prose_bloat_texts": prose_bloat_texts[:15],
        "horizontal_button_count": horizontal_button_count,
        "vertical_pill_count": vertical_pill_count,
        "horizontal_button_bias": horizontal_button_bias,
        "sublabel_count": sublabel_count,
        "postage_stamp_images": postage_stamp_images[:10],
        "cloned_stage_boxes": cloned_stage_boxes[:10],
        "nested_dashed_containers": nested_dashed_containers[:10],
        "max_dashed_depth": max_dashed_depth,
        "accent_colors_used": accent_colors_used,
        "web_badge_icon_count": web_badge_icon_count,
        "vector_proxy_count": vector_proxy_count,
        "real_image_count": real_image_count,
        "layer_stack_count": layer_stack_count,
        "pure_box_flowchart": pure_box_flowchart,
        "de_ai_warnings": de_ai_warnings,
        "warnings": warnings,
        "passed": len(warnings) == 0,
    }


def render_pdf_and_png(
    svg_path: Path,
    out_pdf: Path,
    out_png: Path | None,
    width_pt: float,
    dpi: int = 300,
    embed_images: bool = True,
    de_ai: bool = False,
) -> dict[str, Any]:
    """Render an SVG to exact-width vector PDF via Headless Chrome and rasterize PNG via pdftoppm."""
    raw_svg = svg_path.read_text(encoding="utf-8")
    if embed_images:
        raw_svg = inline_local_images(raw_svg, svg_path.parent)

    svg_root = ET.fromstring(raw_svg)
    report = audit_svg(svg_root, width_pt, de_ai=de_ai)
    height_pt = report["height_pt"]

    svg_clean = re.sub(r"<\?xml[^>]*\?>", "", raw_svg).strip()
    html_doc = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
@page {{ size: {width_pt:.3f}pt {height_pt:.3f}pt; margin: 0; }}
html, body {{
  margin: 0; padding: 0;
  width: {width_pt:.3f}pt; height: {height_pt:.3f}pt;
  overflow: hidden; background: transparent;
}}
svg {{
  display: block;
  width: {width_pt:.3f}pt; height: {height_pt:.3f}pt;
}}
</style>
</head>
<body>
{svg_clean}
</body>
</html>
"""

    chrome = find_chrome()
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    if out_png is not None:
        out_png.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="cv_arch_render_") as tmp:
        tmp_dir = Path(tmp)
        udd = tmp_dir / "chrome_profile"
        udd.mkdir()
        html_path = tmp_dir / "figure.html"
        html_path.write_text(html_doc, encoding="utf-8")

        env = dict(os.environ, HOME=str(tmp_dir), TMPDIR=str(tmp_dir))
        cmd = [
            chrome,
            "--headless=new",
            "--no-sandbox",
            "--disable-gpu",
            "--disable-crash-reporter",
            "--allow-file-access-from-files",
            f"--user-data-dir={udd}",
            "--no-pdf-header-footer",
            f"--print-to-pdf={out_pdf.resolve()}",
            html_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=60)
        if res.returncode != 0 or not out_pdf.is_file():
            raise RuntimeError(f"Chrome PDF export failed (rc={res.returncode}): {res.stderr[-500:]}")

    pdfinfo = shutil.which("pdfinfo")
    if pdfinfo:
        info = subprocess.run([pdfinfo, str(out_pdf)], capture_output=True, text=True, timeout=30)
        if info.returncode == 0:
            m_pages = re.search(r"Pages:\s+(\d+)", info.stdout)
            m_size = re.search(r"Page size:\s+([0-9.]+)\s+x\s+([0-9.]+)\s+pts", info.stdout)
            if m_pages:
                pages = int(m_pages.group(1))
                report["pdf_pages"] = pages
                if pages != 1:
                    report["warnings"].append(f"PDF has {pages} pages (expected 1)")
            if m_size:
                pw, ph = float(m_size.group(1)), float(m_size.group(2))
                report["pdf_page_pt"] = (pw, ph)
                if abs(pw - width_pt) > 1.5 or abs(ph - height_pt) > 1.5:
                    report["warnings"].append(
                        f"PDF page size ({pw:.2f}x{ph:.2f} pt) differs from target ({width_pt:.2f}x{height_pt:.2f} pt)"
                    )

    report["passed"] = len(report["warnings"]) == 0

    if out_png is not None:
        pdftoppm = shutil.which("pdftoppm")
        if not pdftoppm:
            raise FileNotFoundError("pdftoppm not found; install poppler or pass --no-png.")
        stem = out_png.with_suffix("")
        r_png = subprocess.run(
            [pdftoppm, "-png", "-r", str(dpi), "-singlefile", str(out_pdf), str(stem)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if r_png.returncode != 0 or not out_png.is_file():
            raise RuntimeError(f"pdftoppm failed (rc={r_png.returncode}): {r_png.stderr}")

    return report


def main(argv: list[str] | None = None) -> int:
    valid_venues = tuple(sorted(VENUE_LAYOUTS.keys()))
    valid_layouts = tuple(sorted({ly for layouts in VENUE_LAYOUTS.values() for ly in layouts.keys()}))
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("svg", type=Path, help="Input SVG file path")
    ap.add_argument(
        "--venue",
        choices=valid_venues,
        default="cvpr",
        help=f"Target conference/journal venue ({', '.join(valid_venues)}; default: cvpr)",
    )
    ap.add_argument(
        "--layout",
        choices=valid_layouts,
        default=None,
        help="Column/page layout (default: venue default)",
    )
    ap.add_argument("--width-pt", type=float, default=None, help="Override print width in pt")
    ap.add_argument("--out-pdf", type=Path, default=None, help="Output vector PDF path")
    ap.add_argument("--out-png", type=Path, default=None, help="Output inspection PNG path")
    ap.add_argument("--no-png", action="store_true", help="Skip PNG rasterization")
    ap.add_argument("--audit-only", action="store_true", help="Run static SVG audit only (no Chrome render)")
    ap.add_argument("--dpi", type=int, default=300, help="Inspection PNG DPI (default: 300)")
    ap.add_argument("--strict", action="store_true", help="Exit with code 1 if any audit warning occurs")
    ap.add_argument(
        "--de-ai",
        action="store_true",
        help="Check genuine AI-diagram smells (synthetic vector proxies, >3 circular web badges, depth>=4 dashed nesting, pure box flowcharts)",
    )
    ap.add_argument(
        "--no-embed-images",
        action="store_true",
        help="Do not inline local <image href=...> files as data URIs",
    )
    args = ap.parse_args(argv)

    width_pt = args.width_pt if args.width_pt is not None else get_width_pt(args.venue, args.layout)

    if args.audit_only:
        svg_root = ET.fromstring(args.svg.read_text(encoding="utf-8"))
        report = audit_svg(svg_root, width_pt, de_ai=args.de_ai)
        out_pdf = None
        out_png = None
    else:
        out_pdf = args.out_pdf or args.svg.with_suffix(".pdf")
        out_png = None if args.no_png else (args.out_png or args.svg.with_suffix(".png"))
        report = render_pdf_and_png(
            args.svg,
            out_pdf,
            out_png,
            width_pt,
            dpi=args.dpi,
            embed_images=not args.no_embed_images,
            de_ai=args.de_ai,
        )

    if out_pdf:
        print(
            f"PDF : {out_pdf} ({report['width_pt']} x {report['height_pt']} pt / "
            f"{report['width_in']} x {report['height_in']} in)"
        )
    if out_png:
        print(f"PNG : {out_png} ({args.dpi} DPI from PDF)")
    if report.get("pdf_pages") is not None:
        pg_size = report.get("pdf_page_pt")
        sz_str = f" ({pg_size[0]:.2f} x {pg_size[1]:.2f} pt)" if pg_size else ""
        print(f"Info: Pages={report['pdf_pages']}{sz_str}")
    if report["font_count"]:
        print(
            f"Text: {report['font_count']} nodes | "
            f"min={report['min_font_pt']}pt, median={report['median_font_pt']}pt, max={report['max_font_pt']}pt"
        )
    if report["tiny_texts"]:
        print("[WARN] Texts smaller than 5.5pt at target print width:")
        for txt, pt in report["tiny_texts"]:
            print(f"       - {pt}pt: {txt!r}")
    if report["heavy_black_cards"]:
        print("[WARN] Clumsy thick pure-black borders on large filled cards:")
        for card in report["heavy_black_cards"]:
            print(f"       - {card}")
    if report["out_of_bounds"]:
        print("[WARN] Elements extending outside SVG viewBox:")
        for oob in report["out_of_bounds"]:
            print(f"       - {oob}")
    if report["leaked_macros"]:
        print("[WARN] Leaked LaTeX macros / unparsed math tokens in SVG text:")
        for txt, why in report["leaked_macros"]:
            print(f"       - {txt!r} ({why})")
    if report["de_ai_warnings"]:
        prefix = "[WARN][DE-AI]" if args.de_ai else "[INFO][DE-AI]"
        for w in report["de_ai_warnings"]:
            print(f"{prefix} {w}")
    for w in report["warnings"]:
        if w.startswith("PDF "):
            print(f"[WARN] {w}")

    if args.strict and not report["passed"]:
        print("[FAIL] Strict audit failed.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
