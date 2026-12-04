"""4 academic parameter-state micro-icons for CV architecture diagrams.

Restricted intentionally to parameter/training state indicators (``snowflake``,
``flame``, ``lock``, ``unlock``). Draw neural operators as clean vector geometry
and real ``cv_ops`` signal maps rather than SaaS/Lucide web icon clutter.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple
from xml.sax.saxutils import escape

# Each entry maps canonical icon name -> (default_fg, default_bg, svg_inner_markup)
_ICON_SPECS: Dict[str, Tuple[str, str, str]] = {
    "snowflake": (
        "#0284C7",
        "#E0F2FE",
        (
            '<g fill="none" stroke="{fg}" stroke-width="1.95" stroke-linecap="round" stroke-linejoin="round">'
            '<line x1="12" y1="3.0" x2="12" y2="21.0"/>'
            '<line x1="4.2" y1="7.5" x2="19.8" y2="16.5"/>'
            '<line x1="19.8" y1="7.5" x2="4.2" y2="16.5"/>'
            '<path d="M9.6 5.2 L12 7.2 L14.4 5.2"/>'
            '<path d="M9.6 18.8 L12 16.8 L14.4 18.8"/>'
            '<path d="M5.2 10.6 L7.8 9.6 L7.0 6.8"/>'
            '<path d="M18.8 13.4 L16.2 14.4 L17.0 17.2"/>'
            '<path d="M17.0 6.8 L16.2 9.6 L18.8 10.6"/>'
            '<path d="M7.0 17.2 L7.8 14.4 L5.2 13.4"/>'
            '</g>'
            '<circle cx="12" cy="12" r="1.4" fill="{fg}"/>'
        ),
    ),
    "flame": (
        "#EA580C",
        "#FFEDD5",
        (
            '<path d="M12.2 2.8 C12.2 2.8 18.4 7.8 18.4 13.8 A6.4 6.4 0 1 1 5.6 13.8 '
            'C5.6 10.8 7.1 8.4 8.5 7.0 C8.4 8.9 9.5 10.1 10.4 10.3 '
            'C9.8 7.7 10.6 4.8 12.2 2.8 Z" '
            'fill="{fg}" fill-opacity="0.18" stroke="{fg}" stroke-width="1.95" '
            'stroke-linecap="round" stroke-linejoin="round"/>'
            '<path d="M12.1 12.0 C13.9 13.6 14.6 15.0 14.6 16.4 A2.6 2.6 0 0 1 9.4 16.4 '
            'C9.4 14.9 10.6 13.4 12.1 12.0 Z" '
            'fill="{fg}" fill-opacity="0.42" stroke="none"/>'
        ),
    ),
    "lock": (
        "#D97706",
        "#FEF3C7",
        (
            '<rect x="5.0" y="10.8" width="14.0" height="9.8" rx="2.0" '
            'fill="{fg}" fill-opacity="0.16" stroke="{fg}" stroke-width="2.0" stroke-linejoin="round"/>'
            '<path d="M8.0 10.8 V7.8 A4.0 4.0 0 0 1 16.0 7.8 V10.8" '
            'fill="none" stroke="{fg}" stroke-width="2.0" stroke-linecap="round"/>'
            '<circle cx="12" cy="15.0" r="1.35" fill="{fg}"/>'
            '<line x1="12" y1="15.8" x2="12" y2="17.9" stroke="{fg}" stroke-width="1.9" stroke-linecap="round"/>'
        ),
    ),
    "unlock": (
        "#16A34A",
        "#DCFCE7",
        (
            '<rect x="5.0" y="10.8" width="14.0" height="9.8" rx="2.0" '
            'fill="{fg}" fill-opacity="0.16" stroke="{fg}" stroke-width="2.0" stroke-linejoin="round"/>'
            '<path d="M8.0 10.8 V7.6 A4.0 4.0 0 0 1 15.6 6.0" '
            'fill="none" stroke="{fg}" stroke-width="2.0" stroke-linecap="round"/>'
            '<circle cx="12" cy="15.0" r="1.35" fill="{fg}"/>'
            '<line x1="12" y1="15.8" x2="12" y2="17.9" stroke="{fg}" stroke-width="1.9" stroke-linecap="round"/>'
        ),
    ),
}

ICON_NAMES: Tuple[str, ...] = tuple(_ICON_SPECS.keys())


def list_icons() -> List[str]:
    """Return the ordered list of the 4 academic parameter-state icon names."""
    return list(ICON_NAMES)


def render_icon(
    name: str,
    x: float,
    y: float,
    size: float = 16.0,
    variant: str = "outline",
    color: Optional[str] = None,
    bg: Optional[str] = None,
) -> str:
    """Render a normalized 24x24 pure-SVG state indicator icon at ``(x, y)``.

    Parameters
    ----------
    name:
        Canonical icon name from ``ICON_NAMES`` (``snowflake``, ``flame``, ``lock``, ``unlock``).
    x, y:
        Top-left position in SVG user coordinates.
    size:
        Icon bounding box width & height in SVG units (default 16.0 = 8 pt).
    variant:
        ``"outline"`` (default, clean academic glyph) or ``"badge"`` (opt-in tinted circle).
    color:
        Optional foreground stroke/fill hex override.
    bg:
        Optional badge circle fill hex override.
    """
    key = name.strip().lower()
    if key not in _ICON_SPECS:
        valid = ", ".join(ICON_NAMES)
        raise ValueError(f"Unknown icon {name!r}. Valid icons: {valid}")
    if variant not in ("outline", "badge"):
        raise ValueError(f"Invalid variant {variant!r}. Expected 'outline' or 'badge'.")

    default_fg, default_bg, inner_tpl = _ICON_SPECS[key]
    fg_hex = escape(color if color is not None else default_fg)
    bg_hex = escape(bg if bg is not None else default_bg)
    inner_svg = inner_tpl.format(fg=fg_hex)

    if variant == "outline":
        scale = size / 24.0
        return (
            f'<g class="cv-icon cv-icon-{key}" '
            f'transform="translate({x:.2f},{y:.2f}) scale({scale:.4f})">'
            f"{inner_svg}</g>"
        )

    cx = x + size * 0.5
    cy = y + size * 0.5
    r = max(1.0, size * 0.5 - 0.5)
    ring_sw = max(0.8, min(1.25, size * 0.048))
    inner_size = size * 0.64
    offset = (size - inner_size) * 0.5
    scale = inner_size / 24.0
    return (
        f'<g class="cv-icon-badge cv-icon-{key}">'
        f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" '
        f'fill="{bg_hex}" stroke="{fg_hex}" stroke-opacity="0.30" stroke-width="{ring_sw:.2f}"/>'
        f'<g transform="translate({x + offset:.2f},{y + offset:.2f}) scale({scale:.4f})">'
        f"{inner_svg}</g>"
        f"</g>"
    )


__all__ = ["ICON_NAMES", "list_icons", "render_icon"]
