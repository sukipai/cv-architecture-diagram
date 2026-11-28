"""CV 3D tensor, frequency, spectral, and operator primitives for ArchCanvas.

All 14 primitives use Python 3.9+ stdlib only and depend strictly on the locked
ArchCanvas & themes Shared Interface Contract:
    - canvas.theme, canvas.fonts, canvas.defs, canvas.add(svg, layer=...)
    - canvas.resolve_color(token_or_hex), canvas.resolve_stroke(token_or_hex)
    - themes.shade_hex(hex_color, factor)

Every primitive returns a uniform anchor dictionary containing:
    {"x", "y", "w", "h", "left", "right", "top", "bottom", "center"}
(plus "stage_anchors" for unet_pyramid, and "tl"/"tr"/"br"/"bl" for isometric_grid).
"""
from __future__ import annotations

import base64
import html
import itertools
import math
import mimetypes
import random
import re
from pathlib import Path
from typing import Any, Sequence

try:
    from .themes import shade_hex
except ImportError:
    from themes import shade_hex

_UID_COUNTER = itertools.count(1)


def _uid(prefix: str) -> str:
    return f"cvp_{prefix}_{next(_UID_COUNTER)}"


def _f(val: float) -> str:
    s = f"{val:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def _add_def(canvas: Any, key: str, svg_def: str) -> None:
    """Safely register an SVG <defs> snippet regardless of list/dict/set container."""
    defs = canvas.defs
    if isinstance(defs, list):
        defs.append(svg_def)
    elif isinstance(defs, dict):
        defs[key] = svg_def
    elif isinstance(defs, set):
        defs.add(svg_def)
    else:
        raise TypeError(f"Unsupported canvas.defs container type: {type(defs)!r}")


def _make_anchors(
    x: float,
    y: float,
    w: float,
    h: float,
    left: tuple[float, float] | None = None,
    right: tuple[float, float] | None = None,
    top: tuple[float, float] | None = None,
    bottom: tuple[float, float] | None = None,
    center: tuple[float, float] | None = None,
    **extra: Any,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "x": float(x),
        "y": float(y),
        "w": float(w),
        "h": float(h),
        "left": left if left is not None else (float(x), float(y + h / 2.0)),
        "right": right if right is not None else (float(x + w), float(y + h / 2.0)),
        "top": top if top is not None else (float(x + w / 2.0), float(y)),
        "bottom": bottom if bottom is not None else (float(x + w / 2.0), float(y + h)),
        "center": center if center is not None else (float(x + w / 2.0), float(y + h / 2.0)),
    }
    out.update(extra)
    return out


def _blend_hex(hex_a: str, hex_b: str, t: float) -> str:
    """Linear RGB blend between two #RRGGBB colors (t=0 -> hex_a, t=1 -> hex_b)."""
    t = max(0.0, min(1.0, float(t)))
    a = hex_a.lstrip("#")
    b = hex_b.lstrip("#")
    if len(a) == 3:
        a = "".join(c * 2 for c in a)
    if len(b) == 3:
        b = "".join(c * 2 for c in b)
    r = round(int(a[0:2], 16) * (1.0 - t) + int(b[0:2], 16) * t)
    g = round(int(a[2:4], 16) * (1.0 - t) + int(b[2:4], 16) * t)
    bl = round(int(a[4:6], 16) * (1.0 - t) + int(b[4:6], 16) * t)
    return f"#{r:02X}{g:02X}{bl:02X}"


def _edge_stroke(canvas: Any, color: str, fill_hex: str, darken: float = 0.74) -> str:
    """Resolve a crisp non-black face/card stroke that harmonizes with the theme."""
    if not str(color).strip().startswith("#"):
        try:
            resolved = canvas.resolve_stroke(color)
        except Exception:
            resolved = ""
        if (
            resolved
            and resolved.lower() not in ("none", "transparent", "#000", "#000000", "black")
            and resolved.lower() != fill_hex.lower()
        ):
            return resolved
    return shade_hex(fill_hex, darken)


_MATH_TOKEN_RE = re.compile(r"(_\{[^}]+\}|_[A-Za-z0-9]+|\^\{[^}]+\}|\^[A-Za-z0-9]+)")


def _render_rich_text(
    text: str,
    x: float,
    y: float,
    font_family: str,
    font_size: float,
    fill: str,
    anchor: str = "middle",
    baseline: str = "central",
    font_weight: str = "500",
    font_style: str = "normal",
    halo: bool = False,
) -> str:
    """Render SVG <text> with optional simple sub/superscripts staying >= 6.0pt."""
    fs = max(12.2, float(font_size))
    sub_fs = max(12.2, round(fs * 0.80, 1))
    parts = _MATH_TOKEN_RE.split(text)

    if len(parts) == 1:
        inner = html.escape(text)
    else:
        buf: list[str] = []
        pending_dy = 0.0
        for part in parts:
            if not part:
                continue
            if part.startswith("_"):
                tok = part[2:-1] if part.startswith("_{") else part[1:]
                shift = 3.0 - pending_dy
                buf.append(
                    f'<tspan font-size="{_f(sub_fs)}" dy="{_f(shift)}">{html.escape(tok)}</tspan>'
                )
                pending_dy = 3.0
            elif part.startswith("^"):
                tok = part[2:-1] if part.startswith("^{") else part[1:]
                shift = -3.4 - pending_dy
                buf.append(
                    f'<tspan font-size="{_f(sub_fs)}" dy="{_f(shift)}">{html.escape(tok)}</tspan>'
                )
                pending_dy = -3.4
            else:
                if abs(pending_dy) > 1e-6:
                    buf.append(f'<tspan dy="{_f(-pending_dy)}">{html.escape(part)}</tspan>')
                    pending_dy = 0.0
                else:
                    buf.append(html.escape(part))
        inner = "".join(buf)

    halo_attr = (
        ' stroke="#FFFFFF" stroke-width="2.6" stroke-linejoin="round" paint-order="stroke"'
        if halo
        else ""
    )
    return (
        f'<text x="{_f(x)}" y="{_f(y)}" '
        f'font-family="{html.escape(font_family, quote=True)}" '
        f'font-size="{_f(fs)}" font-weight="{font_weight}" font-style="{font_style}" '
        f'fill="{fill}" text-anchor="{anchor}" dominant-baseline="{baseline}"{halo_attr}>'
        f"{inner}</text>"
    )


def _add_caption(
    canvas: Any,
    text: str,
    cx: float,
    y_bottom: float,
    math_mode: bool = False,
    font_size: float = 13.0,
    color_token: str = "ink",
    weight: str = "600",
    dy: float = 13.5,
) -> None:
    font = canvas.fonts["math"] if math_mode else canvas.fonts["ui"]
    style = "italic" if math_mode else "normal"
    fill = canvas.resolve_color(color_token)
    svg = _render_rich_text(
        text,
        cx,
        y_bottom + dy,
        font_family=font,
        font_size=font_size,
        fill=fill,
        font_weight=weight,
        font_style=style,
    )
    canvas.add(svg, layer="labels")


# ---------------------------------------------------------------------------
# 1. cuboid_3d
# ---------------------------------------------------------------------------
def cuboid_3d(
    canvas: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    depth: float = 14.0,
    color: str = "sky",
    label: str | None = None,
    dims: str | None = None,
    opacity: float = 1.0,
) -> dict[str, Any]:
    """Oblique 3-face 3D feature tensor slab with automatic top/side shading."""
    dx = depth * 0.74
    dy = depth * 0.48

    front_fill = canvas.resolve_color(color)
    top_fill = _blend_hex(shade_hex(front_fill, 1.09), "#FFFFFF", 0.22)
    side_fill = shade_hex(front_fill, 0.84)
    edge = _edge_stroke(canvas, color, front_fill, darken=0.72)

    top_pts = (
        f"{_f(x)},{_f(y)} "
        f"{_f(x + dx)},{_f(y - dy)} "
        f"{_f(x + w + dx)},{_f(y - dy)} "
        f"{_f(x + w)},{_f(y)}"
    )
    side_pts = (
        f"{_f(x + w)},{_f(y)} "
        f"{_f(x + w + dx)},{_f(y - dy)} "
        f"{_f(x + w + dx)},{_f(y + h - dy)} "
        f"{_f(x + w)},{_f(y + h)}"
    )

    op_attr = f' opacity="{_f(opacity)}"' if opacity < 0.999 else ""
    parts = [
        f"<g{op_attr}>",
        f'  <polygon points="{top_pts}" fill="{top_fill}" stroke="{edge}" stroke-width="0.9" stroke-linejoin="round"/>',
        f'  <polygon points="{side_pts}" fill="{side_fill}" stroke="{edge}" stroke-width="0.9" stroke-linejoin="round"/>',
        f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="1.5" '
        f'fill="{front_fill}" stroke="{edge}" stroke-width="0.95"/>',
        f'  <line x1="{_f(x + 1.0)}" y1="{_f(y + 0.8)}" x2="{_f(x + w - 1.0)}" y2="{_f(y + 0.8)}" '
        f'stroke="#FFFFFF" stroke-opacity="0.65" stroke-width="0.9"/>',
        "</g>",
    ]
    canvas.add("\n".join(parts), layer="nodes")

    if label:
        ink = canvas.resolve_color("ink")
        is_math = "_" in label or "^" in label or len(label) <= 3
        font = canvas.fonts["math"] if is_math else canvas.fonts["ui"]
        style = "italic" if is_math else "normal"
        approx_w = max(1, len(label.replace("{", "").replace("}", ""))) * 7.2
        if approx_w <= w + 6.0 and h >= 22.0:
            lbl_svg = _render_rich_text(
                label,
                x + w / 2.0,
                y + h / 2.0,
                font_family=font,
                font_size=13.2,
                fill=ink,
                font_weight="600",
                font_style=style,
                halo=True,
            )
        else:
            lbl_svg = _render_rich_text(
                label,
                x + (w + dx) / 2.0,
                y - dy - 9.0,
                font_family=font,
                font_size=13.0,
                fill=ink,
                font_weight="600",
                font_style=style,
            )
        canvas.add(lbl_svg, layer="labels")

    if dims:
        _add_caption(
            canvas,
            dims,
            cx=x + (w + dx * 0.45) / 2.0,
            y_bottom=y + h,
            math_mode=True,
            font_size=12.4,
            color_token="muted",
            weight="500",
            dy=13.0,
        )

    return _make_anchors(
        x=x,
        y=y - dy,
        w=w + dx,
        h=h + dy,
        left=(x, y + h / 2.0),
        right=(x + w + dx, y + h / 2.0),
        top=(x + (w + dx) / 2.0, y - dy),
        bottom=(x + w / 2.0, y + h),
        center=(x + w / 2.0, y + h / 2.0),
        front_box=(x, y, w, h),
    )


# ---------------------------------------------------------------------------
# 2. feature_stack
# ---------------------------------------------------------------------------
def feature_stack(
    canvas: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    count: int = 4,
    dx: float = 6.0,
    dy: float = -5.0,
    color: str = "sky",
    label: str | None = None,
    dims: str | None = None,
    palette: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Staggered translucent multi-band / multi-channel slice stack."""
    n = max(1, int(count))
    base_fill = canvas.resolve_color(color)
    base_edge = _edge_stroke(canvas, color, base_fill, darken=0.72)

    parts = ["<g>"]
    for i in range(n - 1, -1, -1):
        sx = x + i * dx
        sy = y + i * dy
        if palette:
            tok = palette[i % len(palette)]
            s_fill = canvas.resolve_color(tok)
            s_edge = _edge_stroke(canvas, tok, s_fill, darken=0.72)
        else:
            factor = 1.0 - 0.055 * i
            s_fill = shade_hex(base_fill, factor)
            s_edge = base_edge
        slice_op = 0.96 if i == 0 else max(0.76, 0.94 - 0.045 * i)
        parts.append(
            f'  <rect x="{_f(sx)}" y="{_f(sy)}" width="{_f(w)}" height="{_f(h)}" rx="5.0" '
            f'fill="{s_fill}" fill-opacity="{_f(slice_op)}" stroke="{s_edge}" stroke-width="1.0"/>'
        )

    parts.append(
        f'  <line x1="{_f(x + 5.0)}" y1="{_f(y + 1.5)}" x2="{_f(x + w - 5.0)}" y2="{_f(y + 1.5)}" '
        f'stroke="#FFFFFF" stroke-opacity="0.7" stroke-width="1.1" stroke-linecap="round"/>'
    )
    parts.append("</g>")
    canvas.add("\n".join(parts), layer="nodes")

    min_x = min(x, x + (n - 1) * dx)
    max_x = max(x + w, x + (n - 1) * dx + w)
    min_y = min(y, y + (n - 1) * dy)
    max_y = max(y + h, y + (n - 1) * dy + h)

    if label:
        ink = canvas.resolve_color("ink")
        lbl_svg = _render_rich_text(
            label,
            x + w / 2.0,
            y + h / 2.0,
            font_family=canvas.fonts["ui"],
            font_size=13.0,
            fill=ink,
            font_weight="600",
            halo=True,
        )
        canvas.add(lbl_svg, layer="labels")

    if dims:
        _add_caption(
            canvas,
            dims,
            cx=(min_x + max_x) / 2.0,
            y_bottom=max_y,
            math_mode=True,
            font_size=12.4,
            color_token="muted",
            weight="500",
            dy=13.0,
        )

    return _make_anchors(
        x=min_x,
        y=min_y,
        w=max_x - min_x,
        h=max_y - min_y,
        left=(min_x, y + h / 2.0),
        right=(max_x, y + h / 2.0),
        top=((min_x + max_x) / 2.0, min_y),
        bottom=((min_x + max_x) / 2.0, max_y),
        center=(x + w / 2.0, y + h / 2.0),
    )


# ---------------------------------------------------------------------------
# 3. unet_pyramid
# ---------------------------------------------------------------------------
def unet_pyramid(
    canvas: Any,
    x: float,
    y: float,
    stages: int = 4,
    mode: str = "encoder",
    base_w: float = 16.0,
    base_h: float = 78.0,
    color: str = "sky",
    gap: float = 13.0,
    depth: float = 12.0,
    labels: Sequence[str] | None = None,
    stage_colors: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Multi-scale 3D cuboid pyramid for U-Net encoders and decoders."""
    if mode not in ("encoder", "decoder"):
        raise ValueError(f"unet_pyramid mode must be 'encoder' or 'decoder', got {mode!r}")
    n = max(1, int(stages))
    base_fill = canvas.resolve_color(color)
    cy = y + base_h / 2.0

    stage_anchors: list[dict[str, Any]] = []
    cur_x = float(x)

    for i in range(n):
        t = (i / (n - 1)) if n > 1 else 0.0
        if mode == "decoder":
            t = 1.0 - t

        h_ratio = 1.0 - 0.58 * (t ** 0.85)
        w_ratio = 1.0 + 0.65 * t
        sh = base_h * h_ratio
        sw = base_w * w_ratio
        sd = depth * (0.85 + 0.25 * h_ratio)
        sy = cy - sh / 2.0

        if stage_colors:
            s_color = stage_colors[i % len(stage_colors)]
        else:
            s_color = shade_hex(base_fill, 1.0 - 0.08 * t)

        s_label = labels[i] if (labels and i < len(labels)) else None
        anc = cuboid_3d(canvas, cur_x, sy, sw, sh, depth=sd, color=s_color, label=s_label)
        stage_anchors.append(anc)

        if i > 0:
            prev = stage_anchors[i - 1]
            x1 = prev["right"][0] + 2.0
            x2 = anc["left"][0] - 2.5
            if x2 > x1 + 3.0:
                muted = canvas.resolve_color("muted")
                arr_svg = (
                    f'<g stroke="{muted}" stroke-width="1.2" fill="none" stroke-linecap="round">'
                    f'<line x1="{_f(x1)}" y1="{_f(cy)}" x2="{_f(x2)}" y2="{_f(cy)}"/>'
                    f'<polyline points="{_f(x2 - 3.2)},{_f(cy - 2.6)} {_f(x2)},{_f(cy)} {_f(x2 - 3.2)},{_f(cy + 2.6)}"/>'
                    f"</g>"
                )
                canvas.add(arr_svg, layer="connectors")

        cur_x = anc["x"] + anc["w"] + gap

    min_x = min(a["x"] for a in stage_anchors)
    min_y = min(a["y"] for a in stage_anchors)
    max_x = max(a["x"] + a["w"] for a in stage_anchors)
    max_y = max(a["y"] + a["h"] for a in stage_anchors)

    return _make_anchors(
        x=min_x,
        y=min_y,
        w=max_x - min_x,
        h=max_y - min_y,
        left=(min_x, cy),
        right=(max_x, cy),
        top=((min_x + max_x) / 2.0, min_y),
        bottom=((min_x + max_x) / 2.0, max_y),
        center=((min_x + max_x) / 2.0, cy),
        stage_anchors=stage_anchors,
    )


# ---------------------------------------------------------------------------
# 4. freq_spectrum_card
# ---------------------------------------------------------------------------
def freq_spectrum_card(
    canvas: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    mode: str = "fft",
    label: str | None = None,
    color: str | None = None,
) -> dict[str, Any]:
    """Crisp vector 2D FFT amplitude spectrum, DWT 4-quadrant, or high-pass edge card."""
    if mode not in ("fft", "wavelet", "highpass"):
        raise ValueError(f"freq_spectrum_card mode must be 'fft', 'wavelet', or 'highpass', got {mode!r}")

    rx = min(6.5, min(w, h) * 0.14)
    clip_id = _uid("freq_clip")
    _add_def(
        canvas,
        clip_id,
        f'<clipPath id="{clip_id}"><rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{_f(rx)}"/></clipPath>',
    )

    cx, cy = x + w / 2.0, y + h / 2.0
    parts: list[str] = [f'<g clip-path="url(#{clip_id})">']

    if mode == "fft":
        grad_id = _uid("fft_bg")
        glow_id = _uid("fft_glow")
        _add_def(
            canvas,
            grad_id,
            f'<radialGradient id="{grad_id}" cx="50%" cy="50%" r="72%">'
            f'<stop offset="0%" stop-color="#312E81"/>'
            f'<stop offset="55%" stop-color="#1E293B"/>'
            f'<stop offset="100%" stop-color="#0F172A"/>'
            f"</radialGradient>",
        )
        _add_def(
            canvas,
            glow_id,
            f'<radialGradient id="{glow_id}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#FEF08A" stop-opacity="1.0"/>'
            f'<stop offset="28%" stop-color="#38BDF8" stop-opacity="0.88"/>'
            f'<stop offset="65%" stop-color="#6366F1" stop-opacity="0.38"/>'
            f'<stop offset="100%" stop-color="#312E81" stop-opacity="0.0"/>'
            f"</radialGradient>",
        )
        r_glow = min(w, h) * 0.44
        r_ring = min(w, h) * 0.30
        parts.append(f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="url(#{grad_id})"/>')
        parts.append(
            f'  <line x1="{_f(x + 3)}" y1="{_f(cy)}" x2="{_f(x + w - 3)}" y2="{_f(cy)}" '
            f'stroke="#93C5FD" stroke-opacity="0.45" stroke-width="1.1"/>'
        )
        parts.append(
            f'  <line x1="{_f(cx)}" y1="{_f(y + 3)}" x2="{_f(cx)}" y2="{_f(y + h - 3)}" '
            f'stroke="#93C5FD" stroke-opacity="0.45" stroke-width="1.1"/>'
        )
        d_arm = min(w, h) * 0.36
        parts.append(
            f'  <line x1="{_f(cx - d_arm)}" y1="{_f(cy - d_arm * 0.65)}" x2="{_f(cx + d_arm)}" y2="{_f(cy + d_arm * 0.65)}" '
            f'stroke="#818CF8" stroke-opacity="0.32" stroke-width="0.85"/>'
        )
        parts.append(
            f'  <line x1="{_f(cx - d_arm * 0.65)}" y1="{_f(cy + d_arm)}" x2="{_f(cx + d_arm * 0.65)}" y2="{_f(cy - d_arm)}" '
            f'stroke="#818CF8" stroke-opacity="0.32" stroke-width="0.85"/>'
        )
        parts.append(f'  <circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r_glow)}" fill="url(#{glow_id})"/>')
        parts.append(
            f'  <circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(r_ring)}" fill="none" '
            f'stroke="#BAE6FD" stroke-opacity="0.72" stroke-width="0.95" stroke-dasharray="3 2.5"/>'
        )
        parts.append(f'  <circle cx="{_f(cx)}" cy="{_f(cy)}" r="{_f(max(2.4, min(w, h) * 0.06))}" fill="#FEF9C3"/>')
        for ox, oy, rr in ((-0.26, -0.22, 1.3), (0.26, 0.22, 1.3), (-0.20, 0.25, 1.1), (0.20, -0.25, 1.1)):
            parts.append(
                f'  <circle cx="{_f(cx + ox * w)}" cy="{_f(cy + oy * h)}" r="{_f(rr)}" '
                f'fill="#7DD3FC" fill-opacity="0.7"/>'
            )
        border_stroke = color if (color and color.startswith("#")) else "#6366F1"

    elif mode == "wavelet":
        hw, hh = w / 2.0, h / 2.0
        parts.append(f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(hw)}" height="{_f(hh)}" fill="#DBEAFE"/>')
        parts.append(f'  <rect x="{_f(x + hw)}" y="{_f(y)}" width="{_f(hw)}" height="{_f(hh)}" fill="#EDE9FE"/>')
        parts.append(f'  <rect x="{_f(x)}" y="{_f(y + hh)}" width="{_f(hw)}" height="{_f(hh)}" fill="#DCFCE7"/>')
        parts.append(f'  <rect x="{_f(x + hw)}" y="{_f(y + hh)}" width="{_f(hw)}" height="{_f(hh)}" fill="#FFEDD5"/>')

        parts.append(
            f'  <rect x="{_f(x + hw * 0.18)}" y="{_f(y + hh * 0.18)}" '
            f'width="{_f(hw * 0.64)}" height="{_f(hh * 0.64)}" rx="2.5" '
            f'fill="#60A5FA" fill-opacity="0.55"/>'
        )
        for k in range(1, 5):
            lx = x + hw + hw * (k / 5.0)
            parts.append(
                f'  <line x1="{_f(lx)}" y1="{_f(y + 4)}" x2="{_f(lx)}" y2="{_f(y + hh - 4)}" '
                f'stroke="#7C3AED" stroke-opacity="0.45" stroke-width="1.2"/>'
            )
        for k in range(1, 5):
            ly = y + hh + hh * (k / 5.0)
            parts.append(
                f'  <line x1="{_f(x + 4)}" y1="{_f(ly)}" x2="{_f(x + hw - 4)}" y2="{_f(ly)}" '
                f'stroke="#15803D" stroke-opacity="0.45" stroke-width="1.2"/>'
            )
        for k in range(-1, 3):
            sx1 = x + hw + 3 + max(0, k) * (hw * 0.28)
            sy1 = y + hh + 3 + max(0, -k) * (hh * 0.28)
            sx2 = x + w - 3 - max(0, -k) * (hw * 0.28)
            sy2 = y + h - 3 - max(0, k) * (hh * 0.28)
            parts.append(
                f'  <line x1="{_f(sx1)}" y1="{_f(sy1)}" x2="{_f(sx2)}" y2="{_f(sy2)}" '
                f'stroke="#EA580C" stroke-opacity="0.48" stroke-width="1.15"/>'
            )
        parts.append(
            f'  <line x1="{_f(cx)}" y1="{_f(y)}" x2="{_f(cx)}" y2="{_f(y + h)}" stroke="#64748B" stroke-width="1.0"/>'
        )
        parts.append(
            f'  <line x1="{_f(x)}" y1="{_f(cy)}" x2="{_f(x + w)}" y2="{_f(cy)}" stroke="#64748B" stroke-width="1.0"/>'
        )
        border_stroke = color if (color and color.startswith("#")) else "#64748B"

    else:  # highpass
        parts.append(f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="#1E293B"/>')
        parts.append(
            f'  <path d="M{_f(x + w*0.10)},{_f(y + h*0.78)} L{_f(x + w*0.30)},{_f(y + h*0.36)} '
            f'L{_f(x + w*0.50)},{_f(y + h*0.52)} L{_f(x + w*0.72)},{_f(y + h*0.22)} L{_f(x + w*0.92)},{_f(y + h*0.72)}" '
            f'fill="none" stroke="#38BDF8" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/>'
        )
        parts.append(
            f'  <rect x="{_f(x + w*0.16)}" y="{_f(y + h*0.50)}" width="{_f(w*0.24)}" height="{_f(h*0.34)}" '
            f'fill="none" stroke="#E0F2FE" stroke-width="1.25"/>'
        )
        parts.append(
            f'  <rect x="{_f(x + w*0.54)}" y="{_f(y + h*0.34)}" width="{_f(w*0.28)}" height="{_f(h*0.50)}" '
            f'fill="none" stroke="#BAE6FD" stroke-width="1.25"/>'
        )
        parts.append(
            f'  <line x1="{_f(x + w*0.60)}" y1="{_f(y + h*0.44)}" x2="{_f(x + w*0.76)}" y2="{_f(y + h*0.44)}" '
            f'stroke="#F472B6" stroke-width="1.15"/>'
        )
        parts.append(
            f'  <line x1="{_f(x + w*0.60)}" y1="{_f(y + h*0.56)}" x2="{_f(x + w*0.76)}" y2="{_f(y + h*0.56)}" '
            f'stroke="#F472B6" stroke-width="1.15"/>'
        )
        parts.append(
            f'  <line x1="{_f(x + w*0.10)}" y1="{_f(y + h*0.84)}" x2="{_f(x + w*0.90)}" y2="{_f(y + h*0.84)}" '
            f'stroke="#94A3B8" stroke-width="1.0" stroke-dasharray="3 2"/>'
        )
        border_stroke = color if (color and color.startswith("#")) else "#38BDF8"

    parts.append("</g>")
    parts.append(
        f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{_f(rx)}" '
        f'fill="none" stroke="{border_stroke}" stroke-width="1.1"/>'
    )
    canvas.add("\n".join(parts), layer="nodes")

    if label:
        _add_caption(canvas, label, cx=cx, y_bottom=y + h, font_size=13.0, weight="600")

    return _make_anchors(x, y, w, h)


# ---------------------------------------------------------------------------
# 5. channel_weights
# ---------------------------------------------------------------------------
def channel_weights(
    canvas: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    bars: int = 6,
    color: str = "accent",
    vertical: bool = True,
    weights: Sequence[float] | None = None,
    label: str | None = None,
) -> dict[str, Any]:
    """Compact colorful bar/slot vector visualizing channel or spectral attention weights."""
    n = max(1, int(bars))
    default_w = (0.94, 0.36, 0.78, 0.24, 0.86, 0.56, 0.98, 0.42, 0.70, 0.48)
    vals = [max(0.12, min(1.0, float(weights[i]))) for i in range(min(n, len(weights)))] if weights else []
    while len(vals) < n:
        vals.append(default_w[len(vals) % len(default_w)])

    accent = canvas.resolve_color(color)
    soft_bg = canvas.resolve_color("surface")
    frame_stroke = _edge_stroke(canvas, "mist", "#CBD5E1", darken=0.82)

    pad = 2.6
    gap = 2.0
    parts = [
        "<g>",
        f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="4.5" '
        f'fill="{soft_bg}" stroke="{frame_stroke}" stroke-width="0.95"/>',
    ]

    if vertical:
        inner_w = max(4.0, w - 2 * pad)
        cell_h = max(2.5, (h - 2 * pad - gap * (n - 1)) / n)
        for i, wt in enumerate(vals):
            cy_top = y + pad + i * (cell_h + gap)
            bar_fill = _blend_hex("#FFFFFF", accent, 0.18 + 0.82 * wt)
            if inner_w >= 26.0:
                parts.append(
                    f'  <rect x="{_f(x + pad)}" y="{_f(cy_top)}" width="{_f(inner_w)}" height="{_f(cell_h)}" '
                    f'rx="2.0" fill="#E2E8F0" fill-opacity="0.55"/>'
                )
                parts.append(
                    f'  <rect x="{_f(x + pad)}" y="{_f(cy_top)}" width="{_f(inner_w * wt)}" height="{_f(cell_h)}" '
                    f'rx="2.0" fill="{bar_fill}"/>'
                )
            else:
                parts.append(
                    f'  <rect x="{_f(x + pad)}" y="{_f(cy_top)}" width="{_f(inner_w)}" height="{_f(cell_h)}" '
                    f'rx="2.0" fill="{bar_fill}" stroke="{accent}" stroke-opacity="0.28" stroke-width="0.5"/>'
                )
    else:
        inner_h = max(4.0, h - 2 * pad)
        cell_w = max(2.5, (w - 2 * pad - gap * (n - 1)) / n)
        for i, wt in enumerate(vals):
            cx_left = x + pad + i * (cell_w + gap)
            bh = inner_h * wt
            by_top = y + pad + (inner_h - bh)
            bar_fill = _blend_hex("#FFFFFF", accent, 0.25 + 0.75 * wt)
            parts.append(
                f'  <rect x="{_f(cx_left)}" y="{_f(y + pad)}" width="{_f(cell_w)}" height="{_f(inner_h)}" '
                f'rx="2.0" fill="#E2E8F0" fill-opacity="0.45"/>'
            )
            parts.append(
                f'  <rect x="{_f(cx_left)}" y="{_f(by_top)}" width="{_f(cell_w)}" height="{_f(bh)}" '
                f'rx="2.0" fill="{bar_fill}"/>'
            )

    parts.append("</g>")
    canvas.add("\n".join(parts), layer="nodes")

    if label:
        _add_caption(canvas, label, cx=x + w / 2.0, y_bottom=y + h, font_size=12.8, weight="600")

    return _make_anchors(x, y, w, h)


# ---------------------------------------------------------------------------
# 6. blur_kernel_card
# ---------------------------------------------------------------------------
def blur_kernel_card(
    canvas: Any,
    x: float,
    y: float,
    size: float = 34.0,
    mode: str = "mtf",
    label: str | None = None,
    color: str = "accent",
) -> dict[str, Any]:
    """2D MTF/Gaussian PSF blur kernel heatmap or 2x2 sub-pixel PixelShuffle grid."""
    if mode not in ("mtf", "gaussian", "pixel_shuffle"):
        raise ValueError(
            f"blur_kernel_card mode must be 'mtf', 'gaussian', or 'pixel_shuffle', got {mode!r}"
        )

    rx = min(6.0, size * 0.14)
    clip_id = _uid("blur_clip")
    _add_def(
        canvas,
        clip_id,
        f'<clipPath id="{clip_id}"><rect x="{_f(x)}" y="{_f(y)}" width="{_f(size)}" height="{_f(size)}" rx="{_f(rx)}"/></clipPath>',
    )

    parts = [f'<g clip-path="url(#{clip_id})">']

    if mode in ("mtf", "gaussian"):
        n = 7 if size >= 38.0 else 5
        cell = size / n
        mid = (n - 1) / 2.0
        sigma = n * (0.24 if mode == "gaussian" else 0.27)
        ramp = ("#0F172A", "#1D4ED8", "#0EA5E9", "#F59E0B", "#FEF3C7")

        def _ramp_color(val: float) -> str:
            v = max(0.0, min(1.0, val)) * (len(ramp) - 1)
            idx = min(len(ramp) - 2, int(v))
            return _blend_hex(ramp[idx], ramp[idx + 1], v - idx)

        for r in range(n):
            for c in range(n):
                dr = r - mid
                dc = c - mid
                dist2 = dr * dr + dc * dc
                if mode == "mtf":
                    d_ell = (dr * 0.92) ** 2 + (dc * 1.08) ** 2
                    val = math.exp(-d_ell / (2.0 * sigma * sigma))
                    ring = 0.08 * math.cos(math.sqrt(dist2) * 2.1) * math.exp(-dist2 / (4.5 * sigma * sigma))
                    val = max(0.03, min(1.0, val + ring))
                else:
                    val = math.exp(-dist2 / (2.0 * sigma * sigma))
                parts.append(
                    f'  <rect x="{_f(x + c * cell)}" y="{_f(y + r * cell)}" '
                    f'width="{_f(cell + 0.35)}" height="{_f(cell + 0.35)}" fill="{_ramp_color(val)}"/>'
                )
        if mode == "mtf":
            parts.append(
                f'  <circle cx="{_f(x + size / 2.0)}" cy="{_f(y + size / 2.0)}" r="{_f(size * 0.31)}" '
                f'fill="none" stroke="#FFFFFF" stroke-opacity="0.6" stroke-width="0.9" stroke-dasharray="2.5 2"/>'
            )
        border = "#475569"
    else:  # pixel_shuffle
        n = 4
        cell = size / n
        sub_colors = (
            ("#60A5FA", "#34D399"),
            ("#FB923C", "#A78BFA"),
        )
        parts.append(f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(size)}" height="{_f(size)}" fill="#FFFFFF"/>')
        for r in range(n):
            for c in range(n):
                fill = sub_colors[r % 2][c % 2]
                parts.append(
                    f'  <rect x="{_f(x + c * cell + 0.8)}" y="{_f(y + r * cell + 0.8)}" '
                    f'width="{_f(cell - 1.6)}" height="{_f(cell - 1.6)}" rx="1.8" fill="{fill}"/>'
                )
        half = size / 2.0
        parts.append(
            f'  <line x1="{_f(x + half)}" y1="{_f(y)}" x2="{_f(x + half)}" y2="{_f(y + size)}" '
            f'stroke="#334155" stroke-opacity="0.55" stroke-width="1.05"/>'
        )
        parts.append(
            f'  <line x1="{_f(x)}" y1="{_f(y + half)}" x2="{_f(x + size)}" y2="{_f(y + half)}" '
            f'stroke="#334155" stroke-opacity="0.55" stroke-width="1.05"/>'
        )
        border = canvas.resolve_color(color)

    parts.append("</g>")
    parts.append(
        f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(size)}" height="{_f(size)}" rx="{_f(rx)}" '
        f'fill="none" stroke="{border}" stroke-width="1.05"/>'
    )
    canvas.add("\n".join(parts), layer="nodes")

    if label:
        _add_caption(canvas, label, cx=x + size / 2.0, y_bottom=y + size, font_size=12.8, weight="600")

    return _make_anchors(x, y, size, size)


# ---------------------------------------------------------------------------
# 7. patch_grid
# ---------------------------------------------------------------------------
def patch_grid(
    canvas: Any,
    x: float,
    y: float,
    size: float = 60.0,
    rows: int = 4,
    cols: int = 4,
    highlight: Sequence[tuple[int, int]] = (),
    color: str = "sky",
    highlight_color: str = "accent",
    label: str | None = None,
    w: float | None = None,
    h: float | None = None,
) -> dict[str, Any]:
    """ViT / Swin patch & shifted-window grid with optional highlighted cells."""
    gw = float(w if w is not None else size)
    gh = float(h if h is not None else size)
    hl_set = {(int(r), int(c)) for r, c in highlight}

    base_fill = canvas.resolve_color(color)
    base_alt = shade_hex(base_fill, 0.94)
    base_edge = _edge_stroke(canvas, color, base_fill, darken=0.76)
    hl_stroke = canvas.resolve_color(highlight_color)
    hl_fill = _blend_hex(hl_stroke, "#FFFFFF", 0.52)

    pad = 2.5
    gap = 2.2
    cw = (gw - 2 * pad - gap * (cols - 1)) / max(1, cols)
    ch = (gh - 2 * pad - gap * (rows - 1)) / max(1, rows)

    parts = [
        "<g>",
        f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(gw)}" height="{_f(gh)}" rx="5.5" '
        f'fill="#FFFFFF" stroke="{base_edge}" stroke-opacity="0.55" stroke-width="0.9"/>',
    ]
    for r in range(rows):
        for c in range(cols):
            cx = x + pad + c * (cw + gap)
            cy = y + pad + r * (ch + gap)
            if (r, c) in hl_set:
                parts.append(
                    f'  <rect x="{_f(cx)}" y="{_f(cy)}" width="{_f(cw)}" height="{_f(ch)}" rx="2.4" '
                    f'fill="{hl_fill}" stroke="{hl_stroke}" stroke-width="1.3"/>'
                )
            else:
                cell_fill = base_fill if (r + c) % 2 == 0 else base_alt
                parts.append(
                    f'  <rect x="{_f(cx)}" y="{_f(cy)}" width="{_f(cw)}" height="{_f(ch)}" rx="2.4" '
                    f'fill="{cell_fill}" stroke="{base_edge}" stroke-opacity="0.65" stroke-width="0.7"/>'
                )
    parts.append("</g>")
    canvas.add("\n".join(parts), layer="nodes")

    if label:
        _add_caption(canvas, label, cx=x + gw / 2.0, y_bottom=y + gh, font_size=12.8, weight="600")

    return _make_anchors(x, y, gw, gh)


# ---------------------------------------------------------------------------
# 8. masked_grid
# ---------------------------------------------------------------------------
def masked_grid(
    canvas: Any,
    x: float,
    y: float,
    size: float = 60.0,
    rows: int = 4,
    cols: int = 4,
    mask_indices: Sequence[tuple[int, int]] = (),
    color: str = "sky",
    label: str | None = None,
    w: float | None = None,
    h: float | None = None,
) -> dict[str, Any]:
    """Patch grid with soft dashed neutral masked tiles (MAE / masked modeling)."""
    gw = float(w if w is not None else size)
    gh = float(h if h is not None else size)
    mask_set = {(int(r), int(c)) for r, c in mask_indices}

    base_fill = canvas.resolve_color(color)
    base_alt = shade_hex(base_fill, 0.94)
    base_edge = _edge_stroke(canvas, color, base_fill, darken=0.75)

    pad = 2.5
    gap = 2.2
    cw = (gw - 2 * pad - gap * (cols - 1)) / max(1, cols)
    ch = (gh - 2 * pad - gap * (rows - 1)) / max(1, rows)

    parts = [
        "<g>",
        f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(gw)}" height="{_f(gh)}" rx="5.5" '
        f'fill="#FFFFFF" stroke="#CBD5E1" stroke-width="0.9"/>',
    ]
    for r in range(rows):
        for c in range(cols):
            cx = x + pad + c * (cw + gap)
            cy = y + pad + r * (ch + gap)
            if (r, c) in mask_set:
                parts.append(
                    f'  <rect x="{_f(cx)}" y="{_f(cy)}" width="{_f(cw)}" height="{_f(ch)}" rx="2.4" '
                    f'fill="#F1F5F9" stroke="#94A3B8" stroke-width="0.95" stroke-dasharray="2.4 1.8"/>'
                )
                parts.append(
                    f'  <line x1="{_f(cx + 2.5)}" y1="{_f(cy + ch - 2.5)}" '
                    f'x2="{_f(cx + cw - 2.5)}" y2="{_f(cy + 2.5)}" '
                    f'stroke="#CBD5E1" stroke-width="0.9" stroke-linecap="round"/>'
                )
            else:
                cell_fill = base_fill if (r + c) % 2 == 0 else base_alt
                parts.append(
                    f'  <rect x="{_f(cx)}" y="{_f(cy)}" width="{_f(cw)}" height="{_f(ch)}" rx="2.4" '
                    f'fill="{cell_fill}" stroke="{base_edge}" stroke-opacity="0.7" stroke-width="0.75"/>'
                )
    parts.append("</g>")
    canvas.add("\n".join(parts), layer="nodes")

    if label:
        _add_caption(canvas, label, cx=x + gw / 2.0, y_bottom=y + gh, font_size=12.8, weight="600")

    return _make_anchors(x, y, gw, gh)


# ---------------------------------------------------------------------------
# 9. token_strip
# ---------------------------------------------------------------------------
def token_strip(
    canvas: Any,
    x: float,
    y: float,
    count: int = 6,
    cell_w: float = 12.0,
    cell_h: float = 22.0,
    cls_token: bool = False,
    palette: Sequence[str] | None = None,
    vertical: bool = False,
    gap: float = 3.0,
    label: str | None = None,
) -> dict[str, Any]:
    """Colorful rounded token / sequence strip for Transformer or Mamba blocks."""
    n = max(1, int(count))
    pal = list(palette) if palette else ["sky", "mint", "butter", "peach", "lavender", "blush"]
    accent = canvas.resolve_color("accent")

    parts = ["<g>"]
    slots: list[tuple[float, float, float, float, bool, str]] = []
    cur = 0.0
    if cls_token:
        slots.append((0.0, 0.0, cell_w, cell_h, True, accent))
        cur += (cell_h if vertical else cell_w) + gap + 2.5

    for i in range(n):
        tok = pal[i % len(pal)]
        if vertical:
            slots.append((0.0, cur, cell_w, cell_h, False, tok))
            cur += cell_h + gap
        else:
            slots.append((cur, 0.0, cell_w, cell_h, False, tok))
            cur += cell_w + gap

    total_w = max(sx + sw for sx, _, sw, _, _, _ in slots)
    total_h = max(sy + sh for _, sy, _, sh, _, _ in slots)

    for sx, sy, sw, sh, is_cls, tok in slots:
        rx = min(3.5, min(sw, sh) * 0.28)
        px, py = x + sx, y + sy
        if is_cls:
            cls_fill = _blend_hex(accent, "#FFFFFF", 0.72)
            parts.append(
                f'  <rect x="{_f(px)}" y="{_f(py)}" width="{_f(sw)}" height="{_f(sh)}" rx="{_f(rx)}" '
                f'fill="{cls_fill}" stroke="{accent}" stroke-width="1.35"/>'
            )
            parts.append(
                f'  <circle cx="{_f(px + sw / 2.0)}" cy="{_f(py + sh / 2.0)}" '
                f'r="{_f(min(sw, sh) * 0.22)}" fill="{accent}"/>'
            )
        else:
            fill = canvas.resolve_color(tok)
            edge = _edge_stroke(canvas, tok, fill, darken=0.72)
            parts.append(
                f'  <rect x="{_f(px)}" y="{_f(py)}" width="{_f(sw)}" height="{_f(sh)}" rx="{_f(rx)}" '
                f'fill="{fill}" stroke="{edge}" stroke-width="0.9"/>'
            )
            if sh >= 16.0 and sw >= 9.0:
                parts.append(
                    f'  <line x1="{_f(px + sw * 0.28)}" y1="{_f(py + sh * 0.35)}" '
                    f'x2="{_f(px + sw * 0.72)}" y2="{_f(py + sh * 0.35)}" '
                    f'stroke="{edge}" stroke-opacity="0.45" stroke-width="0.9" stroke-linecap="round"/>'
                )
                parts.append(
                    f'  <line x1="{_f(px + sw * 0.28)}" y1="{_f(py + sh * 0.65)}" '
                    f'x2="{_f(px + sw * 0.72)}" y2="{_f(py + sh * 0.65)}" '
                    f'stroke="{edge}" stroke-opacity="0.45" stroke-width="0.9" stroke-linecap="round"/>'
                )

    parts.append("</g>")
    canvas.add("\n".join(parts), layer="nodes")

    if label:
        _add_caption(canvas, label, cx=x + total_w / 2.0, y_bottom=y + total_h, font_size=12.8, weight="600")

    return _make_anchors(x, y, total_w, total_h)


# ---------------------------------------------------------------------------
# 10. isometric_grid
# ---------------------------------------------------------------------------
def isometric_grid(
    canvas: Any,
    x: float,
    y: float,
    rows: int = 4,
    cols: int = 4,
    highlight_region: tuple[Any, ...] | None = None,
    dots: bool = True,
    cell_size: float = 16.0,
    color: str = "surface",
    label: str | None = None,
) -> dict[str, Any]:
    """Tilted 3D isometric spatial-spectral feature plane."""
    ux, uy = cell_size * 1.12, -cell_size * 0.32
    vx, vy = cell_size * 0.56, cell_size * 0.70

    def pt(r: float, c: float) -> tuple[float, float]:
        return (x + c * ux + r * vx, y + c * uy + r * vy)

    tl = pt(0, 0)
    tr = pt(0, cols)
    br = pt(rows, cols)
    bl = pt(rows, 0)
    center = pt(rows / 2.0, cols / 2.0)

    hl_bounds: tuple[int, int, int, int] | None = None
    hl_fill = canvas.resolve_color("sky")
    hl_edge = canvas.resolve_color("accent")
    if highlight_region is not None:
        r0, c0, r1, c1 = (int(highlight_region[0]), int(highlight_region[1]), int(highlight_region[2]), int(highlight_region[3]))
        hl_bounds = (r0, c0, r1, c1)
        if len(highlight_region) >= 5 and highlight_region[4]:
            hl_fill = canvas.resolve_color(str(highlight_region[4]))
            hl_edge = _edge_stroke(canvas, str(highlight_region[4]), hl_fill, darken=0.68)

    base_fill = canvas.resolve_color(color)
    base_edge = "#94A3B8"
    slab_h = 4.2

    parts = ["<g>"]
    front_slab = (
        f"{_f(bl[0])},{_f(bl[1])} {_f(br[0])},{_f(br[1])} "
        f"{_f(br[0])},{_f(br[1] + slab_h)} {_f(bl[0])},{_f(bl[1] + slab_h)}"
    )
    right_slab = (
        f"{_f(br[0])},{_f(br[1])} {_f(tr[0])},{_f(tr[1])} "
        f"{_f(tr[0])},{_f(tr[1] + slab_h)} {_f(br[0])},{_f(br[1] + slab_h)}"
    )
    parts.append(f'  <polygon points="{front_slab}" fill="#CBD5E1" stroke="{base_edge}" stroke-width="0.75" stroke-linejoin="round"/>')
    parts.append(f'  <polygon points="{right_slab}" fill="#94A3B8" stroke="#64748B" stroke-width="0.75" stroke-linejoin="round"/>')

    for r in range(rows):
        for c in range(cols):
            p00, p01, p11, p10 = pt(r, c), pt(r, c + 1), pt(r + 1, c + 1), pt(r + 1, c)
            poly = " ".join(f"{_f(px)},{_f(py)}" for px, py in (p00, p01, p11, p10))
            in_hl = hl_bounds is not None and (hl_bounds[0] <= r < hl_bounds[2] and hl_bounds[1] <= c < hl_bounds[3])
            c_fill = hl_fill if in_hl else (base_fill if (r + c) % 2 == 0 else shade_hex(base_fill, 0.96))
            parts.append(
                f'  <polygon points="{poly}" fill="{c_fill}" stroke="{base_edge}" stroke-width="0.7" stroke-linejoin="round"/>'
            )
            if dots:
                dcx, dcy = pt(r + 0.5, c + 0.5)
                dot_col = hl_edge if in_hl else "#94A3B8"
                dot_r = 2.1 if in_hl else 1.5
                parts.append(f'  <circle cx="{_f(dcx)}" cy="{_f(dcy)}" r="{_f(dot_r)}" fill="{dot_col}"/>')

    if hl_bounds is not None:
        r0, c0, r1, c1 = hl_bounds
        hp = " ".join(f"{_f(px)},{_f(py)}" for px, py in (pt(r0, c0), pt(r0, c1), pt(r1, c1), pt(r1, c0)))
        parts.append(f'  <polygon points="{hp}" fill="none" stroke="{hl_edge}" stroke-width="1.35" stroke-linejoin="round"/>')

    outer_poly = " ".join(f"{_f(px)},{_f(py)}" for px, py in (tl, tr, br, bl))
    parts.append(f'  <polygon points="{outer_poly}" fill="none" stroke="#64748B" stroke-width="1.0" stroke-linejoin="round"/>')
    parts.append("</g>")
    canvas.add("\n".join(parts), layer="nodes")

    xs = [tl[0], tr[0], br[0], bl[0]]
    ys = [tl[1], tr[1], br[1] + slab_h, bl[1] + slab_h]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    if label:
        _add_caption(canvas, label, cx=(min_x + max_x) / 2.0, y_bottom=max_y, font_size=12.8, weight="600")

    return _make_anchors(
        x=min_x,
        y=min_y,
        w=max_x - min_x,
        h=max_y - min_y,
        left=(min_x, center[1]),
        right=(max_x, center[1]),
        top=(center[0], min_y),
        bottom=(center[0], max_y),
        center=center,
        tl=tl,
        tr=tr,
        br=br,
        bl=bl,
    )


# ---------------------------------------------------------------------------
# 11. attention_matrix
# ---------------------------------------------------------------------------
def attention_matrix(
    canvas: Any,
    x: float,
    y: float,
    size: float = 60.0,
    n: int = 5,
    mode: str = "full",
    color: str = "accent",
    label: str | None = None,
) -> dict[str, Any]:
    """Soft academic heatmap matrix visualizing QK^T attention maps."""
    if mode not in ("full", "causal", "diagonal"):
        raise ValueError(f"attention_matrix mode must be 'full', 'causal', or 'diagonal', got {mode!r}")

    k = max(2, int(n))
    accent = canvas.resolve_color(color)
    pad = 2.6
    gap = 1.6
    cell = (size - 2 * pad - gap * (k - 1)) / k

    parts = [
        "<g>",
        f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(size)}" height="{_f(size)}" rx="5.0" '
        f'fill="#FFFFFF" stroke="#CBD5E1" stroke-width="0.95"/>',
    ]

    for r in range(k):
        for c in range(k):
            cx = x + pad + c * (cell + gap)
            cy = y + pad + r * (cell + gap)
            if mode == "causal" and c > r:
                parts.append(
                    f'  <rect x="{_f(cx)}" y="{_f(cy)}" width="{_f(cell)}" height="{_f(cell)}" rx="1.6" '
                    f'fill="#F1F5F9" stroke="#E2E8F0" stroke-width="0.5"/>'
                )
                continue

            if mode == "diagonal":
                d = abs(r - c)
                wt = 0.94 if d == 0 else (0.48 if d == 1 else max(0.08, 0.20 - 0.04 * d))
            elif mode == "causal":
                d = r - c
                wt = 0.92 if d == 0 else (0.58 if c == 0 else max(0.16, 0.72 - 0.16 * d))
            else:  # full
                wt = 0.42 + 0.34 * math.cos((r - c) * 0.95) + 0.20 * math.sin((r * 1.7 + c * 2.3))
                wt = max(0.10, min(0.96, wt))

            fill = _blend_hex("#F8FAFC", accent, wt)
            parts.append(
                f'  <rect x="{_f(cx)}" y="{_f(cy)}" width="{_f(cell)}" height="{_f(cell)}" rx="1.6" fill="{fill}"/>'
            )

    parts.append("</g>")
    canvas.add("\n".join(parts), layer="nodes")

    if label:
        _add_caption(canvas, label, cx=x + size / 2.0, y_bottom=y + size, font_size=12.8, weight="600")

    return _make_anchors(x, y, size, size)


# ---------------------------------------------------------------------------
# 12. noise_map
# ---------------------------------------------------------------------------
def noise_map(
    canvas: Any,
    x: float,
    y: float,
    w: float = 56.0,
    h: float = 56.0,
    seed: int = 42,
    intensity: float = 0.85,
    label: str | None = "x_T",
    cells: int = 12,
) -> dict[str, Any]:
    """Deterministic speckled Gaussian noise block (pure vector SVG)."""
    rx = min(6.0, min(w, h) * 0.14)
    clip_id = _uid("noise_clip")
    _add_def(
        canvas,
        clip_id,
        f'<clipPath id="{clip_id}"><rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{_f(rx)}"/></clipPath>',
    )

    cols = max(4, int(cells))
    rows = max(4, round(cols * (h / max(1.0, w))))
    cw = w / cols
    ch = h / rows
    rng = random.Random(seed)
    sigma = 0.25 * max(0.2, min(1.5, float(intensity)))

    parts = [f'<g clip-path="url(#{clip_id})">']
    for r in range(rows):
        for c in range(cols):
            g_val = max(0.08, min(0.96, rng.gauss(0.54, sigma)))
            fill = _blend_hex("#1E293B", "#F8FAFC", g_val)
            parts.append(
                f'  <rect x="{_f(x + c * cw)}" y="{_f(y + r * ch)}" '
                f'width="{_f(cw + 0.3)}" height="{_f(ch + 0.3)}" fill="{fill}"/>'
            )
    parts.append("</g>")
    parts.append(
        f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{_f(rx)}" '
        f'fill="none" stroke="#64748B" stroke-width="1.05"/>'
    )
    canvas.add("\n".join(parts), layer="nodes")

    if label:
        _add_caption(
            canvas,
            label,
            cx=x + w / 2.0,
            y_bottom=y + h,
            math_mode=("_" in label or "^" in label or len(label) <= 4),
            font_size=13.2,
            weight="600",
        )

    return _make_anchors(x, y, w, h)


# ---------------------------------------------------------------------------
# 13a. image_card (real Base64 image + domain-authentic CV synthetic proxies)
# ---------------------------------------------------------------------------
def _render_domain_proxy(proxy: str, x: float, y: float, w: float, h: float, canvas: Any) -> tuple[str, str]:
    """Return (inner_svg_elements, frame_stroke_hex) for synthetic domain proxies."""
    p = proxy.lower()
    if p == "pan":
        el = [
            f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="#E2E8F0"/>',
            f'  <polygon points="{_f(x)},{_f(y + h*0.62)} {_f(x + w)},{_f(y + h*0.26)} '
            f'{_f(x + w)},{_f(y + h*0.42)} {_f(x)},{_f(y + h*0.78)}" fill="#94A3B8"/>',
            f'  <line x1="{_f(x)}" y1="{_f(y + h*0.70)}" x2="{_f(x + w)}" y2="{_f(y + h*0.34)}" '
            f'stroke="#F8FAFC" stroke-width="0.9" stroke-dasharray="3.5 2.5"/>',
            f'  <rect x="{_f(x + w*0.10)}" y="{_f(y + h*0.12)}" width="{_f(w*0.28)}" height="{_f(h*0.32)}" fill="#475569"/>',
            f'  <rect x="{_f(x + w*0.08)}" y="{_f(y + h*0.10)}" width="{_f(w*0.26)}" height="{_f(h*0.30)}" fill="#F8FAFC" stroke="#64748B" stroke-width="0.6"/>',
            f'  <rect x="{_f(x + w*0.44)}" y="{_f(y + h*0.08)}" width="{_f(w*0.24)}" height="{_f(h*0.20)}" fill="#64748B"/>',
            f'  <rect x="{_f(x + w*0.42)}" y="{_f(y + h*0.06)}" width="{_f(w*0.22)}" height="{_f(h*0.18)}" fill="#CBD5E1" stroke="#475569" stroke-width="0.6"/>',
            f'  <rect x="{_f(x + w*0.56)}" y="{_f(y + h*0.54)}" width="{_f(w*0.32)}" height="{_f(h*0.32)}" fill="#334155"/>',
            f'  <rect x="{_f(x + w*0.54)}" y="{_f(y + h*0.52)}" width="{_f(w*0.30)}" height="{_f(h*0.30)}" fill="#E2E8F0" stroke="#475569" stroke-width="0.6"/>',
            f'  <rect x="{_f(x + w*0.60)}" y="{_f(y + h*0.58)}" width="{_f(w*0.18)}" height="{_f(h*0.16)}" fill="#94A3B8"/>',
            f'  <rect x="{_f(x + w*0.14)}" y="{_f(y + h*0.76)}" width="{_f(w*0.24)}" height="{_f(h*0.14)}" fill="#64748B"/>',
        ]
        return "\n".join(el), "#64748B"

    if p == "lrms":
        grid_colors = (
            ("#FB923C", "#FDBA74", "#4ADE80", "#22C55E", "#38BDF8"),
            ("#F87171", "#FDE047", "#86EFAC", "#60A5FA", "#38BDF8"),
            ("#4ADE80", "#86EFAC", "#93C5FD", "#60A5FA", "#FDBA74"),
            ("#38BDF8", "#93C5FD", "#FDE047", "#FB923C", "#F87171"),
            ("#22C55E", "#4ADE80", "#FDBA74", "#EF4444", "#FCA5A5"),
        )
        n = 5
        cw, ch = w / n, h / n
        el = []
        for r in range(n):
            for c in range(n):
                el.append(
                    f'  <rect x="{_f(x + c * cw)}" y="{_f(y + r * ch)}" '
                    f'width="{_f(cw + 0.35)}" height="{_f(ch + 0.35)}" fill="{grid_colors[r][c]}"/>'
                )
        return "\n".join(el), "#3B82F6"

    if p == "hrms":
        # Sharp high-res remote-sensing geometry fused with muted multispectral bands
        el = [
            f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="#7BB686"/>',
            f'  <rect x="{_f(x + w*0.54)}" y="{_f(y)}" width="{_f(w*0.46)}" height="{_f(h*0.36)}" fill="#4A8CC7"/>',
            f'  <rect x="{_f(x)}" y="{_f(y + h*0.64)}" width="{_f(w*0.48)}" height="{_f(h*0.36)}" fill="#5E9E6E"/>',
            f'  <polygon points="{_f(x)},{_f(y + h*0.62)} {_f(x + w)},{_f(y + h*0.26)} '
            f'{_f(x + w)},{_f(y + h*0.42)} {_f(x)},{_f(y + h*0.78)}" fill="#CBD5E1"/>',
            f'  <line x1="{_f(x)}" y1="{_f(y + h*0.70)}" x2="{_f(x + w)}" y2="{_f(y + h*0.34)}" '
            f'stroke="#F8FAFC" stroke-width="0.85" stroke-dasharray="3.5 2.5"/>',
            f'  <rect x="{_f(x + w*0.08)}" y="{_f(y + h*0.10)}" width="{_f(w*0.28)}" height="{_f(h*0.30)}" fill="#D98254" stroke="#8F4A28" stroke-width="0.65"/>',
            f'  <rect x="{_f(x + w*0.42)}" y="{_f(y + h*0.06)}" width="{_f(w*0.22)}" height="{_f(h*0.18)}" fill="#D6BE6B" stroke="#8C7834" stroke-width="0.6"/>',
            f'  <rect x="{_f(x + w*0.54)}" y="{_f(y + h*0.52)}" width="{_f(w*0.32)}" height="{_f(h*0.32)}" fill="#C96A63" stroke="#7F3B36" stroke-width="0.65"/>',
            f'  <rect x="{_f(x + w*0.60)}" y="{_f(y + h*0.58)}" width="{_f(w*0.18)}" height="{_f(h*0.16)}" fill="#E2A49F"/>',
        ]
        return "\n".join(el), "#0D9488"

    if p == "ir":
        # Scientific inferno/plasma multi-Gaussian thermal intensity field + isothermal contours
        bg_id = _uid("ir_bg")
        plume_a = _uid("ir_pa")
        plume_b = _uid("ir_pb")
        _add_def(
            canvas,
            bg_id,
            f'<linearGradient id="{bg_id}" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="#0D0829"/>'
            f'<stop offset="52%" stop-color="#221150"/>'
            f'<stop offset="100%" stop-color="#3E116E"/>'
            f"</linearGradient>",
        )
        _add_def(
            canvas,
            plume_a,
            f'<radialGradient id="{plume_a}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#FCFDBF" stop-opacity="1.0"/>'
            f'<stop offset="28%" stop-color="#FEAF77" stop-opacity="0.95"/>'
            f'<stop offset="58%" stop-color="#D3436E" stop-opacity="0.72"/>'
            f'<stop offset="84%" stop-color="#5F187F" stop-opacity="0.32"/>'
            f'<stop offset="100%" stop-color="#221150" stop-opacity="0.0"/>'
            f"</radialGradient>",
        )
        _add_def(
            canvas,
            plume_b,
            f'<radialGradient id="{plume_b}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#FEE8A8" stop-opacity="0.95"/>'
            f'<stop offset="36%" stop-color="#F1605D" stop-opacity="0.78"/>'
            f'<stop offset="72%" stop-color="#721F81" stop-opacity="0.38"/>'
            f'<stop offset="100%" stop-color="#221150" stop-opacity="0.0"/>'
            f"</radialGradient>",
        )
        cx1, cy1 = x + w * 0.36, y + h * 0.44
        cx2, cy2 = x + w * 0.69, y + h * 0.64
        el = [
            f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="url(#{bg_id})"/>',
            # Subtle ambient structural backdrop band
            f'  <rect x="{_f(x)}" y="{_f(y + h*0.66)}" width="{_f(w)}" height="{_f(h*0.34)}" fill="#2C115F" fill-opacity="0.55"/>',
            f'  <line x1="{_f(x)}" y1="{_f(y + h*0.66)}" x2="{_f(x + w)}" y2="{_f(y + h*0.66)}" stroke="#721F81" stroke-opacity="0.45" stroke-width="0.7"/>',
            # Smooth multi-Gaussian thermal plumes
            f'  <ellipse cx="{_f(cx1)}" cy="{_f(cy1)}" rx="{_f(w*0.34)}" ry="{_f(h*0.38)}" fill="url(#{plume_a})"/>',
            f'  <ellipse cx="{_f(cx2)}" cy="{_f(cy2)}" rx="{_f(w*0.30)}" ry="{_f(h*0.24)}" fill="url(#{plume_b})"/>',
            # Subtle scientific isothermal contour rings
            f'  <ellipse cx="{_f(cx1)}" cy="{_f(cy1)}" rx="{_f(w*0.13)}" ry="{_f(h*0.15)}" fill="none" stroke="#FCFDBF" stroke-opacity="0.55" stroke-width="0.65"/>',
            f'  <ellipse cx="{_f(cx1)}" cy="{_f(cy1)}" rx="{_f(w*0.24)}" ry="{_f(h*0.27)}" fill="none" stroke="#FEAF77" stroke-opacity="0.38" stroke-width="0.6" stroke-dasharray="2.5 1.8"/>',
            f'  <ellipse cx="{_f(cx2)}" cy="{_f(cy2)}" rx="{_f(w*0.16)}" ry="{_f(h*0.12)}" fill="none" stroke="#FD9A6A" stroke-opacity="0.45" stroke-width="0.6" stroke-dasharray="2.2 1.6"/>',
        ]
        return "\n".join(el), "#C2410C"

    if p == "vi":
        # Crisp natural-luminance urban/architectural photography proxy (zero cartoon clip-art)
        sky_id = _uid("vi_sky")
        facade_id = _uid("vi_fac")
        _add_def(
            canvas,
            sky_id,
            f'<linearGradient id="{sky_id}" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="#94AFC9"/>'
            f'<stop offset="100%" stop-color="#DCE5EE"/>'
            f"</linearGradient>",
        )
        _add_def(
            canvas,
            facade_id,
            f'<linearGradient id="{facade_id}" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="#E2E8F0"/>'
            f'<stop offset="100%" stop-color="#B6C2CF"/>'
            f"</linearGradient>",
        )
        el = [
            f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h*0.58)}" fill="url(#{sky_id})"/>',
            # Urban asphalt foreground & receding curb
            f'  <rect x="{_f(x)}" y="{_f(y + h*0.58)}" width="{_f(w)}" height="{_f(h*0.42)}" fill="#64748B"/>',
            f'  <polygon points="{_f(x)},{_f(y + h*0.76)} {_f(x + w)},{_f(y + h*0.64)} '
            f'{_f(x + w)},{_f(y + h)} {_f(x)},{_f(y + h)}" fill="#475569"/>',
            f'  <line x1="{_f(x)}" y1="{_f(y + h*0.86)}" x2="{_f(x + w)}" y2="{_f(y + h*0.73)}" '
            f'stroke="#CBD5E1" stroke-opacity="0.7" stroke-width="0.85" stroke-dasharray="4 3"/>',
            # Modern geometric architectural block (left foreground)
            f'  <polygon points="{_f(x + w*0.04)},{_f(y + h*0.16)} {_f(x + w*0.44)},{_f(y + h*0.24)} '
            f'{_f(x + w*0.44)},{_f(y + h*0.72)} {_f(x + w*0.04)},{_f(y + h*0.76)}" fill="url(#{facade_id})" stroke="#64748B" stroke-width="0.65"/>',
            # Shaded architectural side plane (depth & luminance contrast)
            f'  <polygon points="{_f(x + w*0.44)},{_f(y + h*0.24)} {_f(x + w*0.56)},{_f(y + h*0.28)} '
            f'{_f(x + w*0.56)},{_f(y + h*0.68)} {_f(x + w*0.44)},{_f(y + h*0.72)}" fill="#7A8B9E"/>',
            # Secondary distant tower
            f'  <rect x="{_f(x + w*0.62)}" y="{_f(y + h*0.14)}" width="{_f(w*0.30)}" height="{_f(h*0.50)}" fill="#CBD5E1" stroke="#64748B" stroke-width="0.6"/>',
            # Subtle muted foliage strip along street level
            f'  <rect x="{_f(x + w*0.56)}" y="{_f(y + h*0.54)}" width="{_f(w*0.44)}" height="{_f(h*0.11)}" fill="#4D705B" fill-opacity="0.88"/>',
        ]
        # Crisp facade structural window rhythm
        for r in range(3):
            wy = y + h * (0.28 + r * 0.13)
            el.append(
                f'  <line x1="{_f(x + w*0.09)}" y1="{_f(wy)}" x2="{_f(x + w*0.39)}" y2="{_f(wy + h*0.04)}" '
                f'stroke="#475569" stroke-opacity="0.72" stroke-width="1.4"/>'
            )
        for c in range(3):
            wx = x + w * (0.68 + c * 0.08)
            el.append(
                f'  <line x1="{_f(wx)}" y1="{_f(y + h*0.19)}" x2="{_f(wx)}" y2="{_f(y + h*0.52)}" '
                f'stroke="#64748B" stroke-opacity="0.65" stroke-width="0.85"/>'
            )
        return "\n".join(el), "#3B82F6"

    if p == "sr_hr":
        # Urban100-style high-frequency architectural facade & diagonal louver structure
        sky_id = _uid("srhr_sky")
        _add_def(
            canvas,
            sky_id,
            f'<linearGradient id="{sky_id}" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="#89AECB"/>'
            f'<stop offset="100%" stop-color="#D9E6F2"/>'
            f"</linearGradient>",
        )
        el = [
            f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" fill="url(#{sky_id})"/>',
            # Primary sunlit high-rise facade (sharp diagonal perspective)
            f'  <polygon points="{_f(x)},{_f(y + h*0.34)} {_f(x + w*0.64)},{_f(y + h*0.10)} '
            f'{_f(x + w*0.64)},{_f(y + h)} {_f(x)},{_f(y + h)}" fill="#EDF2F7" stroke="#475569" stroke-width="0.75"/>',
            # Deep cool-slate side facade (strong structural edge)
            f'  <polygon points="{_f(x + w*0.64)},{_f(y + h*0.10)} {_f(x + w)},{_f(y + h*0.26)} '
            f'{_f(x + w)},{_f(y + h)} {_f(x + w*0.64)},{_f(y + h)}" fill="#475569"/>',
        ]
        # High-frequency parallel architectural ribs / louvers on sunlit face
        for k in range(1, 8):
            frac = k / 8.0
            y_left = y + h * (0.34 + 0.66 * frac)
            y_mid = y + h * (0.10 + 0.90 * frac)
            el.append(
                f'  <line x1="{_f(x + 1)}" y1="{_f(y_left)}" x2="{_f(x + w*0.63)}" y2="{_f(y_mid)}" '
                f'stroke="#334155" stroke-opacity="0.78" stroke-width="0.95"/>'
            )
        # Fine vertical steel mullions on sunlit face
        for k in range(1, 5):
            vx = x + w * (0.64 * k / 5.0)
            vy_top = y + h * (0.34 - 0.24 * (k / 5.0))
            el.append(
                f'  <line x1="{_f(vx)}" y1="{_f(vy_top)}" x2="{_f(vx)}" y2="{_f(y + h)}" '
                f'stroke="#64748B" stroke-opacity="0.72" stroke-width="0.75"/>'
            )
        # Crisp window bands on shaded side face
        for k in range(1, 6):
            frac = k / 6.0
            y1 = y + h * (0.14 + 0.84 * frac)
            y2 = y + h * (0.28 + 0.72 * frac)
            el.append(
                f'  <line x1="{_f(x + w*0.66)}" y1="{_f(y1)}" x2="{_f(x + w - 1)}" y2="{_f(y2)}" '
                f'stroke="#94A3B8" stroke-opacity="0.72" stroke-width="0.85"/>'
            )
        return "\n".join(el), "#0D9488"

    if p == "sr_lr":
        # Coarse 6x6 downsampled/aliased low-frequency mosaic of the exact sr_hr Urban100 scene
        grid = (
            ("#91B4CF", "#9DBCD5", "#AFC9DD", "#B7CEE0", "#9CBAD2", "#B5CDE0"),
            ("#9DBCD5", "#B3CBE0", "#CBD7E2", "#94A3B8", "#64748B", "#94AFC9"),
            ("#C8D4DF", "#D8E0E8", "#B9C5D1", "#A8B6C4", "#55657B", "#5E6E84"),
            ("#D5DEE7", "#B8C4D0", "#CBD5E1", "#9AA8B8", "#4F5F75", "#56667C"),
            ("#BCC8D4", "#CED8E2", "#A8B5C4", "#C3CED9", "#4B5B71", "#526278"),
            ("#CBD5E1", "#B0BCC9", "#C5CFD9", "#9EAAB9", "#46566C", "#4E5E74"),
        )
        n = 6
        cw, ch = w / n, h / n
        el = []
        for r in range(n):
            for c in range(n):
                el.append(
                    f'  <rect x="{_f(x + c * cw)}" y="{_f(y + r * ch)}" '
                    f'width="{_f(cw + 0.35)}" height="{_f(ch + 0.35)}" fill="{grid[r][c]}"/>'
                )
        return "\n".join(el), "#64748B"

    raise ValueError(
        f"Unknown image_card proxy {proxy!r}. Expected one of: "
        "'pan', 'lrms', 'hrms', 'ir', 'vi', 'sr_hr', 'sr_lr'."
    )


def image_card(
    canvas: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    img_path: str | Path | None = None,
    proxy: str = "pan",
    stacked: int = 0,
    caption: str | None = None,
    rx: float = 5.5,
) -> dict[str, Any]:
    """Rounded image thumbnail supporting Base64 real photos, domain proxies, and multi-band stacking."""
    n_stack = max(0, int(stacked))
    dx, dy = 4.5, -4.0

    is_proxy = img_path is None
    parts = ['<g class="cv-image-proxy">' if is_proxy else '<g class="cv-image-real">']
    if n_stack > 0:
        band_fills = (
            ("#FCA5A5", "#FDBA74", "#86EFAC", "#93C5FD")
            if proxy.lower() in ("lrms", "hrms")
            else ("#CBD5E1", "#DBEAFE", "#E2E8F0", "#CBD5E1")
        )
        for i in range(n_stack, 0, -1):
            sx = x + i * dx
            sy = y + i * dy
            bfill = band_fills[(i - 1) % len(band_fills)]
            bedge = shade_hex(bfill, 0.72)
            parts.append(
                f'  <rect x="{_f(sx)}" y="{_f(sy)}" width="{_f(w)}" height="{_f(h)}" rx="{_f(rx)}" '
                f'fill="{bfill}" fill-opacity="0.88" stroke="{bedge}" stroke-width="0.95"/>'
            )

    clip_id = _uid("img_clip")
    _add_def(
        canvas,
        clip_id,
        f'<clipPath id="{clip_id}"><rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{_f(rx)}"/></clipPath>',
    )

    if img_path is not None:
        p = Path(img_path)
        if not p.is_file():
            raise FileNotFoundError(f"image_card img_path not found: {p}")
        mime, _ = mimetypes.guess_type(str(p))
        mime = mime or "image/png"
        b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        parts.append(
            f'  <image x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" '
            f'href="data:{mime};base64,{b64}" preserveAspectRatio="xMidYMid slice" '
            f'clip-path="url(#{clip_id})"/>'
        )
        border = "#64748B"
    else:
        inner, border = _render_domain_proxy(proxy, x, y, w, h, canvas)
        parts.append(f'  <g clip-path="url(#{clip_id})">\n{inner}\n  </g>')

    parts.append(
        f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{_f(rx)}" '
        f'fill="none" stroke="{border}" stroke-width="1.1"/>'
    )
    parts.append("</g>")
    canvas.add("\n".join(parts), layer="nodes")

    min_x = x
    max_x = x + w + n_stack * dx
    min_y = y + n_stack * dy
    max_y = y + h

    if caption:
        _add_caption(canvas, caption, cx=x + w / 2.0, y_bottom=y + h, font_size=13.0, weight="600")

    return _make_anchors(
        x=min_x,
        y=min_y,
        w=max_x - min_x,
        h=max_y - min_y,
        left=(min_x, y + h / 2.0),
        right=(max_x, y + h / 2.0),
        top=((min_x + max_x) / 2.0, min_y),
        bottom=(x + w / 2.0, max_y),
        center=(x + w / 2.0, y + h / 2.0),
    )


# ---------------------------------------------------------------------------
# 13b. zoom_callout
# ---------------------------------------------------------------------------
def zoom_callout(
    canvas: Any,
    source_box: dict[str, Any],
    target_box: dict[str, Any],
    color: str = "accent",
    fill_cone: bool = True,
    opacity: float = 0.13,
    dashed: bool = True,
    direction: str = "auto",
) -> dict[str, Any]:
    """Translucent projection cone + twin dashed guides from a compact block to its zoom-in."""
    if "front_box" in source_box and len(source_box["front_box"]) == 4:
        sx, sy, sw, sh = (float(v) for v in source_box["front_box"])
    else:
        sx, sy, sw, sh = float(source_box["x"]), float(source_box["y"]), float(source_box["w"]), float(source_box["h"])
    tx, ty, tw, th = float(target_box["x"]), float(target_box["y"]), float(target_box["w"]), float(target_box["h"])

    scx, scy = sx + sw / 2.0, sy + sh / 2.0
    tcx, tcy = tx + tw / 2.0, ty + th / 2.0

    dir_mode = direction
    if dir_mode == "auto":
        dx = tcx - scx
        dy = tcy - scy
        if ty >= sy + sh - 4.0:
            dir_mode = "down"
        elif ty + th <= sy + 4.0:
            dir_mode = "up"
        elif tx >= sx + sw - 4.0:
            dir_mode = "right"
        elif tx + tw <= sx + 4.0:
            dir_mode = "left"
        else:
            dir_mode = ("down" if dy >= 0 else "up") if abs(dy) >= abs(dx) else ("right" if dx >= 0 else "left")

    if dir_mode == "down":
        p1, p2 = (sx, sy + sh), (sx + sw, sy + sh)
        q1, q2 = (tx, ty), (tx + tw, ty)
        g_coords = 'x1="0%" y1="0%" x2="0%" y2="100%"'
    elif dir_mode == "up":
        p1, p2 = (sx, sy), (sx + sw, sy)
        q1, q2 = (tx, ty + th), (tx + tw, ty + th)
        g_coords = 'x1="0%" y1="100%" x2="0%" y2="0%"'
    elif dir_mode == "right":
        p1, p2 = (sx + sw, sy), (sx + sw, sy + sh)
        q1, q2 = (tx, ty), (tx, ty + th)
        g_coords = 'x1="0%" y1="0%" x2="100%" y2="0%"'
    elif dir_mode == "left":
        p1, p2 = (sx, sy), (sx, sy + sh)
        q1, q2 = (tx + tw, ty), (tx + tw, ty + th)
        g_coords = 'x1="100%" y1="0%" x2="0%" y2="0%"'
    else:
        raise ValueError(f"zoom_callout direction must be auto/down/up/right/left, got {direction!r}")

    col = canvas.resolve_color(color)

    if fill_cone:
        grad_id = _uid("zoom_grad")
        _add_def(
            canvas,
            grad_id,
            f'<linearGradient id="{grad_id}" {g_coords}>'
            f'<stop offset="0%" stop-color="{col}" stop-opacity="{_f(opacity * 1.15)}"/>'
            f'<stop offset="100%" stop-color="{col}" stop-opacity="{_f(opacity * 0.25)}"/>'
            f"</linearGradient>",
        )
        poly_pts = f"{_f(p1[0])},{_f(p1[1])} {_f(p2[0])},{_f(p2[1])} {_f(q2[0])},{_f(q2[1])} {_f(q1[0])},{_f(q1[1])}"
        canvas.add(f'<polygon points="{poly_pts}" fill="url(#{grad_id})" stroke="none"/>', layer="containers")

    dash_attr = ' stroke-dasharray="4.5 3.2"' if dashed else ""
    guides = (
        f'<g stroke="{col}" stroke-width="1.2" stroke-opacity="0.78" stroke-linecap="round"{dash_attr}>'
        f'<line x1="{_f(p1[0])}" y1="{_f(p1[1])}" x2="{_f(q1[0])}" y2="{_f(q1[1])}"/>'
        f'<line x1="{_f(p2[0])}" y1="{_f(p2[1])}" x2="{_f(q2[0])}" y2="{_f(q2[1])}"/>'
        f"</g>"
    )
    canvas.add(guides, layer="connectors")

    xs = [p1[0], p2[0], q1[0], q2[0]]
    ys = [p1[1], p2[1], q1[1], q2[1]]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    return _make_anchors(
        x=min_x,
        y=min_y,
        w=max_x - min_x,
        h=max_y - min_y,
        direction=dir_mode,
        p1=p1,
        p2=p2,
        q1=q1,
        q2=q2,
        source=source_box,
        target=target_box,
    )


# ---------------------------------------------------------------------------
# 14. grid_cube_3d (LGTEUN / ScaleFormer 3D Rubik-style partitioned tensor)
# ---------------------------------------------------------------------------
def grid_cube_3d(
    canvas: Any,
    x: float,
    y: float,
    w: float = 48.0,
    h: float = 48.0,
    depth: float = 18.0,
    rows: int = 3,
    cols: int = 3,
    slices: int = 3,
    palette: Sequence[str] | None = None,
    color: str = "sky",
    label: str | None = None,
    dims: str | None = None,
) -> dict[str, Any]:
    """Crisp 3D Rubik-style partitioned channel/window tensor cube across front, top, and side faces."""
    n_rows = max(1, int(rows))
    n_cols = max(1, int(cols))
    n_slices = max(1, int(slices))

    dx = depth * 0.78
    dy = depth * 0.50
    cw = w / n_cols
    ch = h / n_rows
    sdx = dx / n_slices
    sdy = dy / n_slices

    if palette:
        resolved_pal = [canvas.resolve_color(tok) for tok in palette]
    else:
        default_tokens = [color] + [
            t for t in ("mint", "lavender", "peach", "butter", "sky") if t != color
        ]
        resolved_pal = [canvas.resolve_color(t) for t in default_tokens]

    # Slice colors along the channel depth axis (front slice leads with primary color)
    slice_colors = [resolved_pal[s % len(resolved_pal)] for s in range(n_slices)]
    grid_stroke = "#475569"
    outer_stroke = "#334155"

    parts = ["<g>"]

    # Top face sub-cells (back-to-front along depth slices, left-to-right across cols)
    for s in range(n_slices - 1, -1, -1):
        base_s = slice_colors[s]
        for c in range(n_cols):
            # Subtle harmonic column lightness modulation on top face
            cell_base = (
                resolved_pal[(c + s) % len(resolved_pal)]
                if (len(resolved_pal) > 1 and s == 0)
                else base_s
            )
            top_fill = _blend_hex(shade_hex(cell_base, 1.07), "#FFFFFF", 0.16)
            x0 = x + c * cw + s * sdx
            y0 = y - s * sdy
            pts = (
                f"{_f(x0)},{_f(y0)} "
                f"{_f(x0 + sdx)},{_f(y0 - sdy)} "
                f"{_f(x0 + cw + sdx)},{_f(y0 - sdy)} "
                f"{_f(x0 + cw)},{_f(y0)}"
            )
            parts.append(
                f'  <polygon points="{pts}" fill="{top_fill}" stroke="{grid_stroke}" '
                f'stroke-opacity="0.72" stroke-width="0.75" stroke-linejoin="round"/>'
            )

    # Right face sub-cells (back-to-front along depth slices, top-to-bottom across rows)
    for s in range(n_slices - 1, -1, -1):
        base_s = slice_colors[s]
        for r in range(n_rows):
            side_tone = shade_hex(base_s, 0.88 - 0.03 * (r % 2))
            x0 = x + w + s * sdx
            y0 = y + r * ch - s * sdy
            pts = (
                f"{_f(x0)},{_f(y0)} "
                f"{_f(x0 + sdx)},{_f(y0 - sdy)} "
                f"{_f(x0 + sdx)},{_f(y0 + ch - sdy)} "
                f"{_f(x0)},{_f(y0 + ch)}"
            )
            parts.append(
                f'  <polygon points="{pts}" fill="{side_tone}" stroke="{grid_stroke}" '
                f'stroke-opacity="0.75" stroke-width="0.75" stroke-linejoin="round"/>'
            )

    # Front face spatial/window partition grid
    for r in range(n_rows):
        for c in range(n_cols):
            if len(resolved_pal) == 1:
                front_fill = resolved_pal[0] if (r + c) % 2 == 0 else shade_hex(resolved_pal[0], 0.93)
            else:
                # Subtle Rubik harmonic quadrant/stripe partitioning inspired by LGTEUN
                idx = (r * 2 + c) % min(4, len(resolved_pal))
                front_fill = resolved_pal[idx]
                if (r + c) % 2 == 1:
                    front_fill = shade_hex(front_fill, 0.96)
            parts.append(
                f'  <rect x="{_f(x + c * cw)}" y="{_f(y + r * ch)}" width="{_f(cw)}" height="{_f(ch)}" '
                f'fill="{front_fill}" stroke="{grid_stroke}" stroke-opacity="0.75" stroke-width="0.75"/>'
            )

    # Clean outer silhouette ridges for crisp 3D depth definition
    outer_top = (
        f"{_f(x)},{_f(y)} {_f(x + dx)},{_f(y - dy)} "
        f"{_f(x + w + dx)},{_f(y - dy)} {_f(x + w)},{_f(y)}"
    )
    outer_side = (
        f"{_f(x + w)},{_f(y)} {_f(x + w + dx)},{_f(y - dy)} "
        f"{_f(x + w + dx)},{_f(y + h - dy)} {_f(x + w)},{_f(y + h)}"
    )
    parts.append(
        f'  <polygon points="{outer_top}" fill="none" stroke="{outer_stroke}" stroke-width="0.95" stroke-linejoin="round"/>'
    )
    parts.append(
        f'  <polygon points="{outer_side}" fill="none" stroke="{outer_stroke}" stroke-width="0.95" stroke-linejoin="round"/>'
    )
    parts.append(
        f'  <rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" '
        f'fill="none" stroke="{outer_stroke}" stroke-width="1.0"/>'
    )
    parts.append("</g>")
    canvas.add("\n".join(parts), layer="nodes")

    if label and dims:
        ink = canvas.resolve_color("ink")
        is_math = "_" in label or "^" in label or len(label) <= 4
        canvas.add(
            _render_rich_text(
                label,
                x + (w + dx) / 2.0,
                y - dy - 9.0,
                font_family=canvas.fonts["math"] if is_math else canvas.fonts["ui"],
                font_size=13.0,
                fill=ink,
                font_weight="600",
                font_style="italic" if is_math else "normal",
            ),
            layer="labels",
        )
        _add_caption(
            canvas,
            dims,
            cx=x + (w + dx * 0.45) / 2.0,
            y_bottom=y + h,
            math_mode=True,
            font_size=12.4,
            color_token="muted",
            weight="500",
            dy=13.0,
        )
    elif label:
        _add_caption(
            canvas,
            label,
            cx=x + (w + dx * 0.4) / 2.0,
            y_bottom=y + h,
            math_mode=("_" in label or "^" in label or len(label) <= 4),
            font_size=13.0,
            weight="600",
            dy=13.5,
        )
    elif dims:
        _add_caption(
            canvas,
            dims,
            cx=x + (w + dx * 0.45) / 2.0,
            y_bottom=y + h,
            math_mode=True,
            font_size=12.4,
            color_token="muted",
            weight="500",
            dy=13.0,
        )

    return _make_anchors(
        x=x,
        y=y - dy,
        w=w + dx,
        h=h + dy,
        left=(x, y + h / 2.0),
        right=(x + w + dx, y + h / 2.0),
        top=(x + (w + dx) / 2.0, y - dy),
        bottom=(x + w / 2.0, y + h),
        center=(x + w / 2.0, y + h / 2.0),
        front_box=(x, y, w, h),
    )


__all__ = [
    "cuboid_3d",
    "feature_stack",
    "unet_pyramid",
    "freq_spectrum_card",
    "channel_weights",
    "blur_kernel_card",
    "patch_grid",
    "masked_grid",
    "token_strip",
    "isometric_grid",
    "attention_matrix",
    "noise_map",
    "image_card",
    "zoom_callout",
    "grid_cube_3d",
]
