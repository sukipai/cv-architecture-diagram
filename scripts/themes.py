"""Multi-venue theme system for modern CV neural network architecture diagrams.

Provides exact physical LaTeX print geometry (2 SVG units = 1 CSS/PDF pt) and
contemporary academic palettes across 8 top-tier AI/CV conferences & IEEE
journals (CVPR, ICCV, ECCV, NeurIPS, ICML, ICLR, IEEE TPAMI, IEEE TGRS)—with
crisp Illustrator/PowerPoint corner proportions (rx 4.5–6.0) and zero heavy
solid black borders on any venue.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

DEFAULT_FONTS: Dict[str, str] = {
    "ui": "'Avenir Next', 'Helvetica Neue', Arial, sans-serif",
    "title": "'Avenir Next', 'Helvetica Neue', Arial, sans-serif",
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
            "sky": "#D7E8FF",
            "butter": "#FEF2CE",
            "mint": "#DFF3E4",
            "blush": "#FDE8EE",
            "lavender": "#EDE8FA",
            "peach": "#FDE6D2",
            "mist": "#F1F5F9",
            "surface": "#F8FAFC",
            "neutral": "#F8FAFC",
            "primary": "#D7E8FF",
            "ink": "#1E293B",
            "muted": "#64748B",
            "accent": "#2563EB",
            "accent2": "#D9483B",
            "stage_border": "#475569",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#7EB3F5",
            "butter": "#E5C05C",
            "mint": "#6EC48F",
            "blush": "#E890A8",
            "lavender": "#A793E0",
            "peach": "#EA9D64",
            "mist": "#CBD5E1",
            "surface": "#CBD5E1",
            "neutral": "#CBD5E1",
            "primary": "#2563EB",
            "ink": "#1E293B",
            "muted": "#64748B",
            "accent": "#2563EB",
            "accent2": "#D9483B",
            "stage_border": "#475569",
        },
        module_rx=6.0,
        module_stroke_mode="none",
        module_stroke_width=0.0,
        shadow_enabled=True,
        fonts=dict(DEFAULT_FONTS),
    ),
    "iccv": VenueTheme(
        venue="iccv",
        display_name="ICCV",
        archetype="Crisp Tinted-Border Multi-Stream",
        default_layout="double",
        palette={
            "sky": "#EBF4FF",
            "peach": "#FFF2E6",
            "mint": "#EAF9F0",
            "lavender": "#F3EEFF",
            "blush": "#FEF0F5",
            "butter": "#FEF9E7",
            "mist": "#F1F5F9",
            "surface": "#F8FAFC",
            "neutral": "#F8FAFC",
            "primary": "#DBEAFE",
            "ink": "#1E293B",
            "muted": "#64748B",
            "accent": "#1D4ED8",
            "accent2": "#EA580C",
            "stage_border": "#64748B",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#60A5FA",
            "peach": "#F97316",
            "mint": "#34D399",
            "lavender": "#A78BFA",
            "blush": "#F472B6",
            "butter": "#EAB308",
            "mist": "#94A3B8",
            "surface": "#CBD5E1",
            "neutral": "#CBD5E1",
            "primary": "#1D4ED8",
            "ink": "#1E293B",
            "muted": "#64748B",
            "accent": "#1D4ED8",
            "accent2": "#EA580C",
            "stage_border": "#64748B",
        },
        module_rx=5.5,
        module_stroke_mode="tinted",
        module_stroke_width=1.1,
        shadow_enabled=True,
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
            "surface": "#F8FAFC",
            "neutral": "#F8FAFC",
            "primary": "#DCEAF7",
            "ink": "#1F2328",
            "muted": "#5A6577",
            "accent": "#2B6CB0",
            "accent2": "#C05621",
            "stage_border": "#64748B",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#7BAAD6",
            "butter": "#D4B560",
            "mint": "#6EB594",
            "lavender": "#A392C7",
            "peach": "#D6946B",
            "blush": "#D488A0",
            "mist": "#9AA8B8",
            "surface": "#CBD5E1",
            "neutral": "#CBD5E1",
            "primary": "#2B6CB0",
            "ink": "#1F2328",
            "muted": "#5A6577",
            "accent": "#2B6CB0",
            "accent2": "#C05621",
            "stage_border": "#64748B",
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
            "mint": "#DCFCE7",
            "sky": "#E0F2FE",
            "butter": "#FEF9C3",
            "blush": "#FCE7F3",
            "lavender": "#EDE9FE",
            "mist": "#F1F5F9",
            "surface": "#F8FAFC",
            "ink": "#1E293B",
            "muted": "#64748B",
            "accent": "#4F46E5",
            "accent2": "#EA580C",
            "stage_border": "#94A3B8",
            "white": "#FFFFFF",
        },
        strokes={
            "neutral": "#CBD5E1",
            "primary": "#4F46E5",
            "peach": "#EA580C",
            "mint": "#16A34A",
            "sky": "#0284C7",
            "butter": "#CA8A04",
            "blush": "#DB2777",
            "lavender": "#7C3AED",
            "mist": "#CBD5E1",
            "surface": "#CBD5E1",
            "ink": "#1E293B",
            "muted": "#64748B",
            "accent": "#4F46E5",
            "accent2": "#EA580C",
            "stage_border": "#94A3B8",
        },
        module_rx=5.5,
        module_stroke_mode="neutral_hero",
        module_stroke_width=1.0,
        shadow_enabled=True,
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
            "stage_border": "#64748B",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#3B82B6",
            "mint": "#0D9488",
            "lavender": "#7C5CBF",
            "peach": "#D96B27",
            "mist": "#94A3B8",
            "butter": "#C69214",
            "blush": "#CC79A7",
            "surface": "#CBD5E1",
            "neutral": "#94A3B8",
            "primary": "#0072B2",
            "ink": "#1F2328",
            "muted": "#57606A",
            "accent": "#0072B2",
            "accent2": "#D55E00",
            "stage_border": "#64748B",
        },
        module_rx=5.0,
        module_stroke_mode="tinted",
        module_stroke_width=1.1,
        shadow_enabled=False,
        fonts=dict(DEFAULT_FONTS),
    ),
    "iclr": VenueTheme(
        venue="iclr",
        display_name="ICLR",
        archetype="Modern Airy Representation",
        default_layout="full",
        palette={
            "sky": "#E8F1FD",
            "mint": "#E6F7EE",
            "lavender": "#F2ECFE",
            "butter": "#FEF6DC",
            "blush": "#FCECEF",
            "peach": "#FFF0E6",
            "mist": "#F1F5F9",
            "surface": "#F8FAFC",
            "neutral": "#F8FAFC",
            "primary": "#E8F1FD",
            "ink": "#1E293B",
            "muted": "#64748B",
            "accent": "#3B71E8",
            "accent2": "#E05A7A",
            "stage_border": "#64748B",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#5B8DEF",
            "mint": "#2EAE78",
            "lavender": "#8B6BE8",
            "butter": "#D99B26",
            "blush": "#E05A7A",
            "peach": "#E8834A",
            "mist": "#94A3B8",
            "surface": "#CBD5E1",
            "neutral": "#CBD5E1",
            "primary": "#3B71E8",
            "ink": "#1E293B",
            "muted": "#64748B",
            "accent": "#3B71E8",
            "accent2": "#E05A7A",
            "stage_border": "#64748B",
        },
        module_rx=5.5,
        module_stroke_mode="tinted",
        module_stroke_width=0.95,
        shadow_enabled=True,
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
            "primary": "#EFF6FF",
            "ink": "#1E293B",
            "muted": "#5A6577",
            "accent": "#1D4ED8",
            "accent2": "#C2410C",
            "stage_border": "#64748B",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#3B76B8",
            "mint": "#2B8A5B",
            "lavender": "#6E52B8",
            "peach": "#C86A2B",
            "butter": "#B7831C",
            "blush": "#BD4871",
            "mist": "#94A3B8",
            "surface": "#CBD5E1",
            "neutral": "#CBD5E1",
            "primary": "#1D4ED8",
            "ink": "#1E293B",
            "muted": "#5A6577",
            "accent": "#1D4ED8",
            "accent2": "#C2410C",
            "stage_border": "#64748B",
        },
        module_rx=4.5,
        module_stroke_mode="tinted",
        module_stroke_width=1.05,
        shadow_enabled=False,
        fonts=dict(DEFAULT_FONTS),
    ),
    "tgrs": VenueTheme(
        venue="tgrs",
        display_name="IEEE TGRS",
        archetype="Remote-Sensing Spatial-Spectral Pastel",
        default_layout="double",
        palette={
            "sky": "#E6F1FA",
            "mint": "#E3F5ED",
            "peach": "#FFF1E6",
            "lavender": "#F0ECFC",
            "butter": "#FEF7DE",
            "blush": "#FCECEF",
            "mist": "#F1F5F9",
            "surface": "#F8FAFC",
            "neutral": "#F8FAFC",
            "primary": "#E6F1FA",
            "ink": "#1E293B",
            "muted": "#57606A",
            "accent": "#0369A1",
            "accent2": "#C2410C",
            "stage_border": "#64748B",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#3B82B6",
            "mint": "#15803D",
            "peach": "#D97706",
            "lavender": "#7C3AED",
            "butter": "#CA8A04",
            "blush": "#DB2777",
            "mist": "#94A3B8",
            "surface": "#CBD5E1",
            "neutral": "#CBD5E1",
            "primary": "#0369A1",
            "ink": "#1E293B",
            "muted": "#57606A",
            "accent": "#0369A1",
            "accent2": "#C2410C",
            "stage_border": "#64748B",
        },
        module_rx=5.0,
        module_stroke_mode="tinted",
        module_stroke_width=1.05,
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
