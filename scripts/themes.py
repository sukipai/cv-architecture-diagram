"""Multi-venue theme system for hand-crafted academic CV architecture diagrams.

Provides exact physical LaTeX print geometry (2 SVG units = 1 CSS/PDF pt) and
restrained, Illustrator/PowerPoint-grade academic palettes across 8 top-tier
AI/CV conferences & IEEE journals (CVPR, ICCV, ECCV, NeurIPS, ICML, ICLR,
IEEE TPAMI, IEEE TGRS)—using serif publication titles/math, crisp sans module
labels, academic corner radii (rx 4.5–6.0), and zero heavy solid black borders.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

DEFAULT_FONTS: Dict[str, str] = {
    "ui": "'Helvetica Neue', Arial, sans-serif",
    "title": "'STIXGeneral', 'Times New Roman', Georgia, serif",
    "math": "'STIXGeneral', 'Times New Roman', Georgia, serif",
}

VENUE_LAYOUTS: Dict[str, Dict[str, float]] = {
    "cvpr": {"double": 495.0, "single": 236.25},
    "iccv": {"double": 495.0, "single": 236.25},
    "eccv": {"full": 345.8, "half": 168.0},
    "neurips": {"full": 396.0, "half": 190.8},
    "icml": {"double": 486.0, "single": 234.0},
    "iclr": {"full": 396.0, "half": 190.8},
    "tpami": {"double": 515.5, "single": 252.0},
    "tgrs": {"double": 515.5, "single": 252.0},
}

DEFAULT_LAYOUT: Dict[str, str] = {
    "cvpr": "double",
    "iccv": "double",
    "eccv": "full",
    "neurips": "full",
    "icml": "double",
    "iclr": "full",
    "tpami": "double",
    "tgrs": "double",
}

_LAYOUT_ALIASES: Dict[str, str] = {
    "double": "full",
    "full": "double",
    "single": "half",
    "half": "single",
}


@dataclass(frozen=True)
class VenueTheme:
    """Visual identity and print geometry configuration for one publication venue."""

    venue: str
    display_name: str
    archetype: str
    default_layout: str
    palette: Dict[str, str]
    strokes: Dict[str, str]
    module_rx: float
    module_stroke_mode: str  # "none" | "tinted" | "neutral_hero"
    module_stroke_width: float
    shadow_enabled: bool
    fonts: Dict[str, str]
    bg: str = "#FFFFFF"


THEMES: Dict[str, VenueTheme] = {
    "cvpr": VenueTheme(
        venue="cvpr",
        display_name="CVPR",
        archetype="Soft Morandi Borderless",
        default_layout="double",
        palette={
            "sky": "#DCEAF7",
            "butter": "#FDF2D0",
            "mint": "#E1F1E4",
            "blush": "#FBE8ED",
            "lavender": "#ECE7F8",
            "peach": "#FCE8D5",
            "mist": "#F2F4F7",
            "surface": "#F8F9FB",
            "neutral": "#F8F9FB",
            "primary": "#DCEAF7",
            "ink": "#1F2328",
            "muted": "#5C6470",
            "accent": "#335C81",
            "accent2": "#B83B3A",
            "stage_border": "#525B66",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#7EA3C9",
            "butter": "#D1B360",
            "mint": "#74AE87",
            "blush": "#CE8A9E",
            "lavender": "#9C8CC9",
            "peach": "#D49668",
            "mist": "#C4CBD4",
            "surface": "#C4CBD4",
            "neutral": "#C4CBD4",
            "primary": "#335C81",
            "ink": "#1F2328",
            "muted": "#5C6470",
            "accent": "#335C81",
            "accent2": "#B83B3A",
            "stage_border": "#525B66",
        },
        module_rx=6.0,
        module_stroke_mode="none",
        module_stroke_width=0.0,
        shadow_enabled=False,
        fonts=dict(DEFAULT_FONTS),
    ),
    "iccv": VenueTheme(
        venue="iccv",
        display_name="ICCV",
        archetype="Crisp Tinted-Border Multi-Stream",
        default_layout="double",
        palette={
            "sky": "#EAF3FC",
            "peach": "#FDF1E6",
            "mint": "#E9F5EE",
            "lavender": "#F1ECFA",
            "blush": "#FBF0F4",
            "butter": "#FDF7E2",
            "mist": "#F2F4F7",
            "surface": "#F8F9FB",
            "neutral": "#F8F9FB",
            "primary": "#DFEBF8",
            "ink": "#1F2328",
            "muted": "#5C6470",
            "accent": "#2E5B88",
            "accent2": "#B84A2E",
            "stage_border": "#5C6470",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#6B9BD2",
            "peach": "#D48455",
            "mint": "#5CA37E",
            "lavender": "#8E7CC3",
            "blush": "#C87A98",
            "butter": "#C7A144",
            "mist": "#9CA5B1",
            "surface": "#C4CBD4",
            "neutral": "#C4CBD4",
            "primary": "#2E5B88",
            "ink": "#1F2328",
            "muted": "#5C6470",
            "accent": "#2E5B88",
            "accent2": "#B84A2E",
            "stage_border": "#5C6470",
        },
        module_rx=5.5,
        module_stroke_mode="tinted",
        module_stroke_width=1.05,
        shadow_enabled=False,
        fonts=dict(DEFAULT_FONTS),
    ),
    "eccv": VenueTheme(
        venue="eccv",
        display_name="ECCV",
        archetype="Compact LNCS Editorial",
        default_layout="full",
        palette={
            "sky": "#E3EEF9",
            "butter": "#FBF3DC",
            "mint": "#E4F2EB",
            "lavender": "#EEEAF6",
            "peach": "#F9EAE0",
            "blush": "#F8E6EC",
            "mist": "#F1F5F8",
            "surface": "#F8F9FB",
            "neutral": "#F8F9FB",
            "primary": "#DCEAF7",
            "ink": "#1F2328",
            "muted": "#5A6577",
            "accent": "#2B608C",
            "accent2": "#B5522B",
            "stage_border": "#606B78",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#79A3CC",
            "butter": "#CCA958",
            "mint": "#6CAD8E",
            "lavender": "#9C8BC0",
            "peach": "#CC8E68",
            "blush": "#C88299",
            "mist": "#9AA8B8",
            "surface": "#C4CBD4",
            "neutral": "#C4CBD4",
            "primary": "#2B608C",
            "ink": "#1F2328",
            "muted": "#5A6577",
            "accent": "#2B608C",
            "accent2": "#B5522B",
            "stage_border": "#606B78",
        },
        module_rx=5.0,
        module_stroke_mode="tinted",
        module_stroke_width=0.95,
        shadow_enabled=False,
        fonts=dict(DEFAULT_FONTS),
    ),
    "neurips": VenueTheme(
        venue="neurips",
        display_name="NeurIPS",
        archetype="Modern Neutral Canvas + Hero Accent",
        default_layout="full",
        palette={
            "neutral": "#F8FAFC",
            "primary": "#E0E7FF",
            "peach": "#FFEDD5",
            "mint": "#E4F4EA",
            "sky": "#E3F0FA",
            "butter": "#FCF6D8",
            "blush": "#F9E8F0",
            "lavender": "#ECE8F9",
            "mist": "#F1F5F9",
            "surface": "#F8FAFC",
            "ink": "#1F2328",
            "muted": "#5C6470",
            "accent": "#3F4B8E",
            "accent2": "#C05A2B",
            "stage_border": "#8892A0",
            "white": "#FFFFFF",
        },
        strokes={
            "neutral": "#C4CBD4",
            "primary": "#4A5899",
            "peach": "#C05A2B",
            "mint": "#468362",
            "sky": "#3E7BA8",
            "butter": "#B58E2D",
            "blush": "#AE4B73",
            "lavender": "#6F59A8",
            "mist": "#C4CBD4",
            "surface": "#C4CBD4",
            "ink": "#1F2328",
            "muted": "#5C6470",
            "accent": "#3F4B8E",
            "accent2": "#C05A2B",
            "stage_border": "#8892A0",
        },
        module_rx=5.5,
        module_stroke_mode="neutral_hero",
        module_stroke_width=1.0,
        shadow_enabled=False,
        fonts=dict(DEFAULT_FONTS),
    ),
    "icml": VenueTheme(
        venue="icml",
        display_name="ICML",
        archetype="Modern Scientific Cool-Slate",
        default_layout="double",
        palette={
            "sky": "#E6F2FA",
            "mint": "#E3F6F1",
            "lavender": "#EFEBFD",
            "peach": "#FFF1E6",
            "mist": "#F1F5F9",
            "butter": "#FDF6E3",
            "blush": "#FCECF0",
            "surface": "#F8FAFC",
            "neutral": "#F1F5F9",
            "primary": "#E6F2FA",
            "ink": "#1F2328",
            "muted": "#57606A",
            "accent": "#0072B2",
            "accent2": "#D55E00",
            "stage_border": "#606B78",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#3B82B6",
            "mint": "#2A857C",
            "lavender": "#785FB5",
            "peach": "#C96A2A",
            "mist": "#94A3B8",
            "butter": "#B88C22",
            "blush": "#BD719A",
            "surface": "#C4CBD4",
            "neutral": "#94A3B8",
            "primary": "#0072B2",
            "ink": "#1F2328",
            "muted": "#57606A",
            "accent": "#0072B2",
            "accent2": "#D55E00",
            "stage_border": "#606B78",
        },
        module_rx=5.0,
        module_stroke_mode="tinted",
        module_stroke_width=1.05,
        shadow_enabled=False,
        fonts=dict(DEFAULT_FONTS),
    ),
    "iclr": VenueTheme(
        venue="iclr",
        display_name="ICLR",
        archetype="Modern Airy Representation",
        default_layout="full",
        palette={
            "sky": "#E8F1FB",
            "mint": "#E7F5EE",
            "lavender": "#F0EBFA",
            "butter": "#FCF4DC",
            "blush": "#FAECF0",
            "peach": "#FCEEE5",
            "mist": "#F2F4F7",
            "surface": "#F8F9FB",
            "neutral": "#F8F9FB",
            "primary": "#E8F1FB",
            "ink": "#1F2328",
            "muted": "#5C6470",
            "accent": "#3B66A8",
            "accent2": "#BD4E68",
            "stage_border": "#606B78",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#668EC9",
            "mint": "#4F9977",
            "lavender": "#856EC4",
            "butter": "#C4953A",
            "blush": "#BD5E76",
            "peach": "#CC7D52",
            "mist": "#9CA5B1",
            "surface": "#C4CBD4",
            "neutral": "#C4CBD4",
            "primary": "#3B66A8",
            "ink": "#1F2328",
            "muted": "#5C6470",
            "accent": "#3B66A8",
            "accent2": "#BD4E68",
            "stage_border": "#606B78",
        },
        module_rx=5.5,
        module_stroke_mode="tinted",
        module_stroke_width=0.95,
        shadow_enabled=False,
        fonts=dict(DEFAULT_FONTS),
    ),
    "tpami": VenueTheme(
        venue="tpami",
        display_name="IEEE TPAMI",
        archetype="Crisp IEEE Editorial Ultra-Pale Card",
        default_layout="double",
        palette={
            "sky": "#F2F7FD",
            "mint": "#F2FBF6",
            "lavender": "#F6F3FD",
            "peach": "#FFF6EE",
            "butter": "#FEFBE8",
            "blush": "#FDF2F5",
            "mist": "#F5F7FA",
            "surface": "#FAFBFD",
            "neutral": "#FFFFFF",
            "primary": "#EFF5FC",
            "ink": "#1F2328",
            "muted": "#5A6577",
            "accent": "#2D5586",
            "accent2": "#A9442A",
            "stage_border": "#606B78",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#4F7EAD",
            "mint": "#3E8662",
            "lavender": "#735CA8",
            "peach": "#BE6E38",
            "butter": "#AE832B",
            "blush": "#B05574",
            "mist": "#9CA5B1",
            "surface": "#C4CBD4",
            "neutral": "#C4CBD4",
            "primary": "#2D5586",
            "ink": "#1F2328",
            "muted": "#5A6577",
            "accent": "#2D5586",
            "accent2": "#A9442A",
            "stage_border": "#606B78",
        },
        module_rx=4.5,
        module_stroke_mode="tinted",
        module_stroke_width=1.0,
        shadow_enabled=False,
        fonts=dict(DEFAULT_FONTS),
    ),
    "tgrs": VenueTheme(
        venue="tgrs",
        display_name="IEEE TGRS",
        archetype="Remote-Sensing Spatial-Spectral Pastel",
        default_layout="double",
        palette={
            "sky": "#E7F1FA",
            "mint": "#E5F3EC",
            "peach": "#FCF0E4",
            "lavender": "#EFEBF9",
            "butter": "#FDF5DC",
            "blush": "#FAECF0",
            "mist": "#F2F4F7",
            "surface": "#F8F9FB",
            "neutral": "#F8F9FB",
            "primary": "#E7F1FA",
            "ink": "#1F2328",
            "muted": "#57606A",
            "accent": "#2B628C",
            "accent2": "#B04632",
            "stage_border": "#606B78",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#4C7FA8",
            "mint": "#468362",
            "peach": "#C77C3A",
            "lavender": "#7563A8",
            "butter": "#B89438",
            "blush": "#B8657F",
            "mist": "#9CA5B1",
            "surface": "#C4CBD4",
            "neutral": "#C4CBD4",
            "primary": "#2B628C",
            "ink": "#1F2328",
            "muted": "#57606A",
            "accent": "#2B628C",
            "accent2": "#B04632",
            "stage_border": "#606B78",
        },
        module_rx=5.0,
        module_stroke_mode="tinted",
        module_stroke_width=1.0,
        shadow_enabled=False,
        fonts=dict(DEFAULT_FONTS),
    ),
}


def _normalize_venue(venue: str) -> str:
    key = venue.strip().lower()
    if key not in THEMES:
        valid = ", ".join(sorted(THEMES.keys()))
        raise ValueError(f"Unknown venue {venue!r}. Valid venues: {valid}")
    return key


def resolve_layout(venue: str, layout: Optional[str] = None) -> str:
    """Resolve and validate the canonical layout key for a publication venue."""
    v = _normalize_venue(venue)
    layouts = VENUE_LAYOUTS[v]
    if layout is None:
        return DEFAULT_LAYOUT[v]
    key = layout.strip().lower()
    if key in layouts:
        return key
    alias = _LAYOUT_ALIASES.get(key)
    if alias and alias in layouts:
        return alias
    valid = ", ".join(layouts.keys())
    raise ValueError(f"Invalid layout {layout!r} for venue {v!r}. Valid layouts: {valid}")


def get_theme(venue: str, layout: Optional[str] = None) -> VenueTheme:
    """Return the VenueTheme for the requested venue (validating layout if given)."""
    v = _normalize_venue(venue)
    if layout is not None:
        resolve_layout(v, layout)
    return THEMES[v]


def get_width_pt(venue: str, layout: Optional[str] = None) -> float:
    """Return the exact physical LaTeX print width in pt (1 in = 72 pt)."""
    v = _normalize_venue(venue)
    resolved = resolve_layout(v, layout)
    return VENUE_LAYOUTS[v][resolved]


def shade_hex(hex_color: str, factor: float) -> str:
    """Scale RGB channels of a hex color by ``factor`` and clamp into [0, 255]."""
    raw = hex_color.strip()
    if raw.startswith("#"):
        raw = raw[1:]
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    if len(raw) != 6:
        raise ValueError(f"Invalid hex color: {hex_color!r}")
    try:
        r = int(raw[0:2], 16)
        g = int(raw[2:4], 16)
        b = int(raw[4:6], 16)
    except ValueError as exc:
        raise ValueError(f"Invalid hex color: {hex_color!r}") from exc

    r_out = min(255, max(0, int(round(r * factor))))
    g_out = min(255, max(0, int(round(g * factor))))
    b_out = min(255, max(0, int(round(b * factor))))
    return f"#{r_out:02X}{g_out:02X}{b_out:02X}"


__all__ = [
    "DEFAULT_FONTS",
    "DEFAULT_LAYOUT",
    "THEMES",
    "VENUE_LAYOUTS",
    "VenueTheme",
    "get_theme",
    "get_width_pt",
    "resolve_layout",
    "shade_hex",
]
