"""Physical LaTeX print geometry & reference-driven style presets for CV diagrams.

Separates two orthogonal concerns:
1. **Exact Venue Print Width (`venue` + `layout`)**: Locks exact physical LaTeX
   column/page widths (`2 SVG units = 1 CSS/PDF pt`, `1 in = 72 pt`) across 8
   conferences and IEEE journals (CVPR, ICCV, ECCV, NeurIPS, ICML, ICLR, TPAMI, TGRS).
2. **Reference-Driven Visual Craft (`STYLE_PRESETS` + custom overrides)**: Visual
   strokes, typography (serif vs. sans), corner radii (`rx`), shadows, and color
   palettes should match the chosen reference paper figure (`FDMamba`, `PAN-Crafter`,
   `S2BNet`, `ARNet`, `ScaleFormer`, etc.) rather than forcing one house style per venue.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, Dict, Mapping, Optional

SANS_FONTS: Dict[str, str] = {
    "ui": "'Helvetica Neue', Arial, sans-serif",
    "title": "'STIXGeneral', 'Times New Roman', Georgia, serif",
    "math": "'STIXGeneral', 'Times New Roman', Georgia, serif",
}

SERIF_FONTS: Dict[str, str] = {
    "ui": "'Times New Roman', 'STIXGeneral', Georgia, serif",
    "title": "'Times New Roman', 'STIXGeneral', Georgia, serif",
    "math": "'STIXGeneral', 'Times New Roman', Georgia, serif",
}

# Academic serif is the global default across presets & venues; use font_mode="sans" to opt into sans UI labels.
DEFAULT_FONTS: Dict[str, str] = dict(SERIF_FONTS)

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
    """Visual configuration & defaults (can be overridden per reference figure)."""

    venue: str
    display_name: str
    archetype: str
    default_layout: str
    palette: Dict[str, str]
    strokes: Dict[str, str]
    module_rx: float
    module_stroke_mode: str  # "ink" | "tinted" | "none" | "white_card" | "neutral_hero"
    module_stroke_width: float
    shadow_enabled: bool
    fonts: Dict[str, str]
    bg: str = "#FFFFFF"


# ---------------------------------------------------------------------------
# Reference-Driven Craft Presets (match your chosen reference figure first!)
# ---------------------------------------------------------------------------
STYLE_PRESETS: Dict[str, VenueTheme] = {
    # 1. FDMamba / PAN-Crafter / DDIF Visio-Illustrator classic:
    # Crisp thin dark ink borders (~0.5pt) + whisper-pastel fills + Times/STIX serif labels.
    "classic_ink": VenueTheme(
        venue="custom",
        display_name="Classic Ink & Serif (FDMamba / PAN-Crafter)",
        archetype="Crisp Fine Dark Ink Stroke + Serif Typography",
        default_layout="double",
        palette={
            "sky": "#DCEBFA",
            "butter": "#FDF0C4",
            "mint": "#DDF0E2",
            "blush": "#FAE4EA",
            "lavender": "#EAE4F8",
            "peach": "#FDE8D6",
            "mist": "#ECEFF3",
            "surface": "#F7F9FB",
            "neutral": "#F4F5F7",
            "primary": "#DCEBFA",
            "mat_cream": "#FFF9EB",
            "mat_sky": "#EBF5FC",
            "mat_peach": "#FDF1E6",
            "ink": "#14171A",
            "muted": "#4E5661",
            "accent": "#1D5FA7",
            "accent2": "#D96B27",
            "crimson": "#C92A2A",
            "stage_border": "#3F4752",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#3B78B8",
            "butter": "#C29B38",
            "mint": "#4B8F69",
            "blush": "#C46B84",
            "lavender": "#7A68B8",
            "peach": "#D47A3E",
            "mist": "#8B95A2",
            "surface": "#B8C0CC",
            "neutral": "#9AA3AF",
            "primary": "#1D5FA7",
            "mat_cream": "#D9C282",
            "mat_sky": "#5B9BD5",
            "mat_peach": "#E08E55",
            "ink": "#14171A",
            "muted": "#4E5661",
            "accent": "#1D5FA7",
            "accent2": "#D96B27",
            "crimson": "#C92A2A",
            "stage_border": "#3F4752",
        },
        module_rx=2.4,
        module_stroke_mode="ink",
        module_stroke_width=1.00,
        shadow_enabled=False,
        fonts=dict(SERIF_FONTS),
    ),
    # 2. S2BNet / OTFM / QuatPanNet style:
    # Distinct saturated tone-on-tone borders + crisp capsules (flat print, zero SaaS drop shadow).
    "tinted_crisp": VenueTheme(
        venue="custom",
        display_name="Tinted Crisp Capsules (S2BNet / OTFM)",
        archetype="Distinct Tinted Borders + Subtle Card Depth",
        default_layout="double",
        palette={
            "sky": "#E4EFFC",
            "butter": "#FDF5D2",
            "mint": "#E3F4EA",
            "blush": "#FBE5EA",
            "lavender": "#EFEAF9",
            "peach": "#FCE8D8",
            "mist": "#ECEEF1",
            "surface": "#F7F8FA",
            "neutral": "#F1F3F6",
            "primary": "#E4EFFC",
            "ink": "#1B1F24",
            "muted": "#525A65",
            "accent": "#285EA8",
            "accent2": "#C93B4B",
            "stage_border": "#22324A",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#3A72B8",
            "butter": "#C4952B",
            "mint": "#3E8E68",
            "blush": "#C93B4B",
            "lavender": "#7660B5",
            "peach": "#C86B36",
            "mist": "#8D95A0",
            "surface": "#BFC6D0",
            "neutral": "#9AA2AE",
            "primary": "#285EA8",
            "ink": "#1B1F24",
            "muted": "#525A65",
            "accent": "#285EA8",
            "accent2": "#C93B4B",
            "stage_border": "#22324A",
        },
        module_rx=3.0,
        module_stroke_mode="tinted",
        module_stroke_width=1.15,
        shadow_enabled=False,
        fonts=dict(SERIF_FONTS),
    ),
    # 3. ARNet / TOP / PanBase style:
    # Crisp white cards with clean colored borders and airy contrast.
    "white_card": VenueTheme(
        venue="custom",
        display_name="White Card + Colored Stroke (ARNet / TOP)",
        archetype="Crisp White Cards with Semantic Colored Outlines",
        default_layout="double",
        palette={
            "sky": "#EEF5FC",
            "butter": "#FEF9E6",
            "mint": "#ECF8F2",
            "blush": "#FDF0F3",
            "lavender": "#F3EFFB",
            "peach": "#FEF2EB",
            "mist": "#F3F5F8",
            "surface": "#F8FAFC",
            "neutral": "#FFFFFF",
            "primary": "#EEF5FC",
            "ink": "#1C2026",
            "muted": "#57606A",
            "accent": "#2E6DA4",
            "accent2": "#D9654C",
            "stage_border": "#5C6672",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#5B94C6",
            "butter": "#C89D3C",
            "mint": "#439284",
            "blush": "#D9654C",
            "lavender": "#7D66B5",
            "peach": "#D97948",
            "mist": "#9AA4B2",
            "surface": "#C4CBD4",
            "neutral": "#9AA4B2",
            "primary": "#2E6DA4",
            "ink": "#1C2026",
            "muted": "#57606A",
            "accent": "#2E6DA4",
            "accent2": "#D9654C",
            "stage_border": "#5C6672",
        },
        module_rx=2.6,
        module_stroke_mode="white_card",
        module_stroke_width=1.25,
        shadow_enabled=False,
        fonts=dict(DEFAULT_FONTS),
    ),
    # 4. ScaleFormer / Pan-Mamba style:
    # Borderless soft pastel capsules on pure white with thin dashed stage frames.
    "soft_pill": VenueTheme(
        venue="custom",
        display_name="Borderless Pastel Pill (ScaleFormer / Pan-Mamba)",
        archetype="Soft Borderless Capsules + Dashed Group Frames",
        default_layout="double",
        palette={
            "sky": "#DBEAFE",
            "butter": "#FEF3C7",
            "mint": "#DCFCE7",
            "blush": "#FCE7F3",
            "lavender": "#EDE9FE",
            "peach": "#FFEDD5",
            "mist": "#F1F5F9",
            "surface": "#F8FAFC",
            "neutral": "#F8FAFC",
            "primary": "#DBEAFE",
            "ink": "#1E2329",
            "muted": "#5C6470",
            "accent": "#2B5F9E",
            "accent2": "#C0392B",
            "stage_border": "#374151",
            "white": "#FFFFFF",
        },
        strokes={
            "sky": "#7BA7E0",
            "butter": "#D4AB4C",
            "mint": "#68B888",
            "blush": "#D484A8",
            "lavender": "#9884D4",
            "peach": "#DA9260",
            "mist": "#CBD5E1",
            "surface": "#CBD5E1",
            "neutral": "#CBD5E1",
            "primary": "#2B5F9E",
            "ink": "#1E2329",
            "muted": "#5C6470",
            "accent": "#2B5F9E",
            "accent2": "#C0392B",
            "stage_border": "#374151",
        },
        module_rx=3.8,
        module_stroke_mode="none",
        module_stroke_width=0.0,
        shadow_enabled=False,
        fonts=dict(DEFAULT_FONTS),
    ),
}


# ---------------------------------------------------------------------------
# Default Venue Baselines (Crisp academic ink/tinted strokes, zero SaaS softness)
# ---------------------------------------------------------------------------
THEMES: Dict[str, VenueTheme] = {
    "cvpr": VenueTheme(
        venue="cvpr",
        display_name="CVPR",
        archetype="Crisp Academic Ink",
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
        module_rx=2.4,
        module_stroke_mode="ink",
        module_stroke_width=1.00,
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
        module_rx=2.6,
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
        module_rx=2.4,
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
        module_rx=2.8,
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
        module_rx=2.6,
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
        module_rx=2.8,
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
        module_rx=2.2,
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
        module_rx=2.4,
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
    """Return the baseline VenueTheme for the requested venue."""
    v = _normalize_venue(venue)
    if layout is not None:
        resolve_layout(v, layout)
    return THEMES[v]


def get_style_preset(style_name: str) -> VenueTheme:
    """Return one of the reference-driven craft presets in ``STYLE_PRESETS``."""
    key = style_name.strip().lower()
    if key == "academic_serif":
        return STYLE_PRESETS["classic_ink"]
    if key in STYLE_PRESETS:
        return STYLE_PRESETS[key]
    if key in THEMES:
        return THEMES[key]
    valid = ", ".join(sorted(STYLE_PRESETS.keys()))
    raise ValueError(f"Unknown style preset {style_name!r}. Valid presets: {valid}")


def build_reference_theme(
    venue: str = "cvpr",
    style: Optional[Any] = None,
    palette: Optional[Mapping[str, str]] = None,
    strokes: Optional[Mapping[str, str]] = None,
    font_mode: Optional[str] = None,
    fonts: Optional[Mapping[str, str]] = None,
    module_rx: Optional[float] = None,
    stroke_mode: Optional[str] = None,
    stroke_width: Optional[float] = None,
    shadow_enabled: Optional[bool] = None,
    bg: Optional[str] = None,
) -> VenueTheme:
    """Compose a custom theme matching a specific reference figure's Style DNA.

    Keeps ``venue`` solely for physical print geometry while letting ``style``
    (e.g., ``'classic_ink'``, ``'tinted_crisp'``, ``'white_card'``, ``'soft_pill'``,
    or a custom dict/VenueTheme) and explicit overrides dictate visual aesthetics.
    """
    base_venue = get_theme(venue)
    if style is None:
        cur = base_venue
    elif isinstance(style, VenueTheme):
        cur = replace(style, venue=base_venue.venue, default_layout=base_venue.default_layout)
    elif isinstance(style, str):
        preset = get_style_preset(style)
        cur = replace(
            preset,
            venue=base_venue.venue,
            display_name=f"{base_venue.display_name} ({preset.display_name})",
            default_layout=base_venue.default_layout,
        )
    elif isinstance(style, Mapping):
        cur = base_venue
        palette = dict(style.get("palette", {})) if palette is None else {**style.get("palette", {}), **palette}
        strokes = dict(style.get("strokes", {})) if strokes is None else {**style.get("strokes", {}), **strokes}
        font_mode = style.get("font_mode", font_mode)
        module_rx = style.get("module_rx", module_rx)
        stroke_mode = style.get("stroke_mode", stroke_mode)
        stroke_width = style.get("stroke_width", stroke_width)
        shadow_enabled = style.get("shadow_enabled", shadow_enabled)
        bg = style.get("bg", bg)
    else:
        raise TypeError(f"Unsupported style type: {type(style)!r}")

    merged_pal = dict(cur.palette)
    if palette:
        merged_pal.update({str(k).lower(): str(v) for k, v in palette.items()})

    merged_strokes = dict(cur.strokes)
    if strokes:
        merged_strokes.update({str(k).lower(): str(v) for k, v in strokes.items()})

    merged_fonts = dict(cur.fonts)
    if font_mode is not None:
        fm = font_mode.strip().lower()
        if fm in ("serif", "academic_serif"):
            merged_fonts = dict(SERIF_FONTS)
        elif fm == "sans":
            merged_fonts = dict(SANS_FONTS)
        else:
            raise ValueError(f"Invalid font_mode {font_mode!r}. Expected 'serif' or 'sans'.")
    if fonts:
        merged_fonts.update({str(k): str(v) for k, v in fonts.items()})

    return VenueTheme(
        venue=base_venue.venue,
        display_name=cur.display_name,
        archetype=cur.archetype,
        default_layout=base_venue.default_layout,
        palette=merged_pal,
        strokes=merged_strokes,
        module_rx=cur.module_rx if module_rx is None else float(module_rx),
        module_stroke_mode=cur.module_stroke_mode if stroke_mode is None else str(stroke_mode).strip().lower(),
        module_stroke_width=cur.module_stroke_width if stroke_width is None else float(stroke_width),
        shadow_enabled=cur.shadow_enabled if shadow_enabled is None else bool(shadow_enabled),
        fonts=merged_fonts,
        bg=cur.bg if bg is None else str(bg),
    )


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
    "SERIF_FONTS",
    "STYLE_PRESETS",
    "THEMES",
    "VENUE_LAYOUTS",
    "VenueTheme",
    "build_reference_theme",
    "get_style_preset",
    "get_theme",
    "get_width_pt",
    "resolve_layout",
    "shade_hex",
]
