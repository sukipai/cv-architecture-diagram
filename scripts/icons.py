"""30 handcrafted pure-SVG micro-icons for CV, image fusion, SR, and MTF diagrams.

All vector paths are normalized onto a 24x24 coordinate grid with rounded line
caps/joins and crisp silhouettes that stay legible down to 8 pt print size.
Supports both ``outline`` and ``badge`` rendering variants.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple
from xml.sax.saxutils import escape

# Each entry maps canonical icon name -> (default_fg, default_bg, svg_inner_markup)
# Markup uses `{fg}` placeholder so custom foreground colors apply consistently.
_ICON_SPECS: Dict[str, Tuple[str, str, str]] = {
    # ------------------------------------------------------------------
    # 1. Parameter / Training State (4)
    # ------------------------------------------------------------------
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
            '<rect x="5.0" y="10.8" width="14.0" height="9.8" rx="2.4" '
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
            '<rect x="5.0" y="10.8" width="14.0" height="9.8" rx="2.4" '
            'fill="{fg}" fill-opacity="0.16" stroke="{fg}" stroke-width="2.0" stroke-linejoin="round"/>'
            '<path d="M8.0 10.8 V7.6 A4.0 4.0 0 0 1 15.6 6.0" '
            'fill="none" stroke="{fg}" stroke-width="2.0" stroke-linecap="round"/>'
            '<circle cx="12" cy="15.0" r="1.35" fill="{fg}"/>'
            '<line x1="12" y1="15.8" x2="12" y2="17.9" stroke="{fg}" stroke-width="1.9" stroke-linecap="round"/>'
        ),
    ),
    # ------------------------------------------------------------------
    # 2. Modality & Vision Inputs (6)
    # ------------------------------------------------------------------
    "image": (
        "#2563EB",
        "#DBEAFE",
        (
            '<rect x="3.2" y="4.2" width="17.6" height="15.6" rx="2.4" '
            'fill="{fg}" fill-opacity="0.10" stroke="{fg}" stroke-width="1.95" stroke-linejoin="round"/>'
            '<circle cx="8.5" cy="9.0" r="1.7" fill="{fg}"/>'
            '<path d="M3.8 17.5 L8.8 12.6 L12.5 16.1 L15.8 13.0 L20.2 17.5" '
            'fill="none" stroke="{fg}" stroke-width="1.95" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
    ),
    "spectrum": (
        "#15803D",
        "#DCFCE7",
        (
            '<path d="M12 3.4 L20.4 7.7 L12 12.0 L3.6 7.7 Z" '
            'fill="{fg}" fill-opacity="0.22" stroke="{fg}" stroke-width="1.95" stroke-linejoin="round"/>'
            '<path d="M3.6 12.0 L12 16.3 L20.4 12.0" '
            'fill="none" stroke="{fg}" stroke-width="1.95" stroke-linecap="round" stroke-linejoin="round"/>'
            '<path d="M3.6 16.2 L12 20.5 L20.4 16.2" '
            'fill="none" stroke="{fg}" stroke-width="1.95" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
    ),
    "infrared": (
        "#DC2626",
        "#FEE2E2",
        (
            '<path d="M7.2 12.9 V5.6 A2.1 2.1 0 0 1 11.4 5.6 V12.9 A3.7 3.7 0 1 1 7.2 12.9 Z" '
            'fill="{fg}" fill-opacity="0.14" stroke="{fg}" stroke-width="1.9" stroke-linejoin="round"/>'
            '<circle cx="9.3" cy="16.2" r="1.75" fill="{fg}"/>'
            '<line x1="9.3" y1="10.0" x2="9.3" y2="15.0" stroke="{fg}" stroke-width="1.9" stroke-linecap="round"/>'
            '<path d="M15.0 8.0 A5.8 5.8 0 0 1 15.0 16.0" fill="none" stroke="{fg}" stroke-width="1.9" stroke-linecap="round"/>'
            '<path d="M18.0 5.4 A9.2 9.2 0 0 1 18.0 18.6" fill="none" stroke="{fg}" stroke-width="1.9" stroke-linecap="round"/>'
        ),
    ),
    "video": (
        "#4F46E5",
        "#E0E7FF",
        (
            '<rect x="3.0" y="6.2" width="12.6" height="11.6" rx="2.3" '
            'fill="{fg}" fill-opacity="0.15" stroke="{fg}" stroke-width="1.95" stroke-linejoin="round"/>'
            '<path d="M15.6 10.2 L20.8 7.3 V16.7 L15.6 13.8 Z" '
            'fill="{fg}" fill-opacity="0.24" stroke="{fg}" stroke-width="1.95" stroke-linejoin="round"/>'
            '<polygon points="8.0,9.6 12.0,12.0 8.0,14.4" fill="{fg}"/>'
        ),
    ),
    "eye": (
        "#0D9488",
        "#CCFBF1",
        (
            '<path d="M2.6 12 C5.2 6.8 8.7 5.2 12 5.2 C15.3 5.2 18.8 6.8 21.4 12 '
            'C18.8 17.2 15.3 18.8 12 18.8 C8.7 18.8 5.2 17.2 2.6 12 Z" '
            'fill="{fg}" fill-opacity="0.12" stroke="{fg}" stroke-width="1.95" stroke-linejoin="round"/>'
            '<circle cx="12" cy="12" r="3.4" fill="none" stroke="{fg}" stroke-width="1.95"/>'
            '<circle cx="12" cy="12" r="1.4" fill="{fg}"/>'
        ),
    ),
    "text": (
        "#475569",
        "#F1F5F9",
        (
            '<rect x="4.0" y="3.4" width="16.0" height="17.2" rx="2.4" '
            'fill="{fg}" fill-opacity="0.10" stroke="{fg}" stroke-width="1.95" stroke-linejoin="round"/>'
            '<line x1="7.4" y1="8.2" x2="16.6" y2="8.2" stroke="{fg}" stroke-width="2.0" stroke-linecap="round"/>'
            '<line x1="7.4" y1="12.0" x2="16.6" y2="12.0" stroke="{fg}" stroke-width="2.0" stroke-linecap="round"/>'
            '<line x1="7.4" y1="15.8" x2="13.2" y2="15.8" stroke="{fg}" stroke-width="2.0" stroke-linecap="round"/>'
        ),
    ),
    # ------------------------------------------------------------------
    # 3. Low-Level CV, Frequency & Restoration Operators (10)
    # ------------------------------------------------------------------
    "fft": (
        "#7C3AED",
        "#EDE9FE",
        (
            '<circle cx="12" cy="12" r="8.2" fill="{fg}" fill-opacity="0.10" '
            'stroke="{fg}" stroke-width="1.4" stroke-dasharray="2.4 2.0"/>'
            '<line x1="12" y1="3.2" x2="12" y2="20.8" stroke="{fg}" stroke-width="1.4" stroke-opacity="0.55" stroke-linecap="round"/>'
            '<line x1="3.2" y1="12" x2="20.8" y2="12" stroke="{fg}" stroke-width="1.4" stroke-opacity="0.55" stroke-linecap="round"/>'
            '<path d="M12 5.0 L13.8 10.2 L19.0 12 L13.8 13.8 L12 19.0 L10.2 13.8 L5.0 12 L10.2 10.2 Z" '
            'fill="{fg}" fill-opacity="0.34" stroke="{fg}" stroke-width="1.7" stroke-linejoin="round"/>'
            '<circle cx="12" cy="12" r="1.5" fill="{fg}"/>'
        ),
    ),
    "wavelet": (
        "#2563EB",
        "#DBEAFE",
        (
            '<rect x="3.6" y="3.6" width="16.8" height="16.8" rx="2.2" '
            'fill="none" stroke="{fg}" stroke-width="1.95" stroke-linejoin="round"/>'
            '<rect x="3.6" y="3.6" width="8.4" height="8.4" fill="{fg}" fill-opacity="0.24"/>'
            '<line x1="12" y1="3.6" x2="12" y2="20.4" stroke="{fg}" stroke-width="1.8"/>'
            '<line x1="3.6" y1="12" x2="20.4" y2="12" stroke="{fg}" stroke-width="1.8"/>'
            '<line x1="14.2" y1="6.6" x2="18.2" y2="6.6" stroke="{fg}" stroke-width="1.6" stroke-linecap="round"/>'
            '<line x1="14.2" y1="9.4" x2="18.2" y2="9.4" stroke="{fg}" stroke-width="1.6" stroke-linecap="round"/>'
            '<line x1="6.6" y1="14.2" x2="6.6" y2="18.2" stroke="{fg}" stroke-width="1.6" stroke-linecap="round"/>'
            '<line x1="9.4" y1="14.2" x2="9.4" y2="18.2" stroke="{fg}" stroke-width="1.6" stroke-linecap="round"/>'
            '<line x1="14.4" y1="14.4" x2="18.0" y2="18.0" stroke="{fg}" stroke-width="1.6" stroke-linecap="round"/>'
            '<line x1="18.0" y1="14.4" x2="14.4" y2="18.0" stroke="{fg}" stroke-width="1.6" stroke-linecap="round"/>'
        ),
    ),
    "highpass": (
        "#0891B2",
        "#CFFAFE",
        (
            '<line x1="3.2" y1="18.2" x2="20.8" y2="18.2" stroke="{fg}" stroke-width="1.4" stroke-opacity="0.45" stroke-linecap="round"/>'
            '<path d="M3.4 14.8 H6.4 L8.6 5.8 L11.1 16.4 L13.8 5.2 L16.4 15.8 L18.5 9.6 L20.6 13.4" '
            'fill="none" stroke="{fg}" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
    ),
    "blur_kernel": (
        "#9333EA",
        "#F3E8FF",
        (
            '<circle cx="12" cy="12" r="8.4" fill="{fg}" fill-opacity="0.10" '
            'stroke="{fg}" stroke-width="1.6" stroke-dasharray="2.6 2.0"/>'
            '<circle cx="12" cy="12" r="5.2" fill="{fg}" fill-opacity="0.22" '
            'stroke="{fg}" stroke-width="1.75"/>'
            '<circle cx="12" cy="12" r="2.2" fill="{fg}"/>'
        ),
    ),
    "patch_grid": (
        "#2563EB",
        "#DBEAFE",
        (
            '<g stroke="{fg}" stroke-width="1.6" stroke-linejoin="round">'
            '<rect x="4.0" y="4.0" width="4.4" height="4.4" rx="0.9" fill="none"/>'
            '<rect x="9.8" y="4.0" width="4.4" height="4.4" rx="0.9" fill="none"/>'
            '<rect x="15.6" y="4.0" width="4.4" height="4.4" rx="0.9" fill="none"/>'
            '<rect x="4.0" y="9.8" width="4.4" height="4.4" rx="0.9" fill="none"/>'
            '<rect x="9.8" y="9.8" width="4.4" height="4.4" rx="0.9" fill="{fg}" fill-opacity="0.35"/>'
            '<rect x="15.6" y="9.8" width="4.4" height="4.4" rx="0.9" fill="none"/>'
            '<rect x="4.0" y="15.6" width="4.4" height="4.4" rx="0.9" fill="none"/>'
            '<rect x="9.8" y="15.6" width="4.4" height="4.4" rx="0.9" fill="none"/>'
            '<rect x="15.6" y="15.6" width="4.4" height="4.4" rx="0.9" fill="none"/>'
            '</g>'
        ),
    ),
    "mask": (
        "#64748B",
        "#F1F5F9",
        (
            '<rect x="4.0" y="4.0" width="7.0" height="7.0" rx="1.4" '
            'fill="{fg}" fill-opacity="0.25" stroke="{fg}" stroke-width="1.8"/>'
            '<rect x="13.0" y="13.0" width="7.0" height="7.0" rx="1.4" '
            'fill="{fg}" fill-opacity="0.25" stroke="{fg}" stroke-width="1.8"/>'
            '<rect x="13.0" y="4.0" width="7.0" height="7.0" rx="1.4" '
            'fill="none" stroke="{fg}" stroke-width="1.65" stroke-dasharray="2.4 1.8"/>'
            '<rect x="4.0" y="13.0" width="7.0" height="7.0" rx="1.4" '
            'fill="none" stroke="{fg}" stroke-width="1.65" stroke-dasharray="2.4 1.8"/>'
            '<line x1="14.6" y1="5.6" x2="18.4" y2="9.4" stroke="{fg}" stroke-width="1.5" stroke-linecap="round"/>'
            '<line x1="5.6" y1="14.6" x2="9.4" y2="18.4" stroke="{fg}" stroke-width="1.5" stroke-linecap="round"/>'
        ),
    ),
    "noise": (
        "#475569",
        "#E2E8F0",
        (
            '<rect x="3.4" y="3.4" width="17.2" height="17.2" rx="2.4" '
            'fill="none" stroke="{fg}" stroke-width="1.8"/>'
            '<rect x="5.2" y="5.2" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.85"/>'
            '<rect x="8.7" y="5.2" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.20"/>'
            '<rect x="12.2" y="5.2" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.65"/>'
            '<rect x="15.7" y="5.2" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.35"/>'
            '<rect x="5.2" y="8.7" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.30"/>'
            '<rect x="8.7" y="8.7" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.90"/>'
            '<rect x="12.2" y="8.7" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.25"/>'
            '<rect x="15.7" y="8.7" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.75"/>'
            '<rect x="5.2" y="12.2" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.70"/>'
            '<rect x="8.7" y="12.2" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.25"/>'
            '<rect x="12.2" y="12.2" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.88"/>'
            '<rect x="15.7" y="12.2" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.22"/>'
            '<rect x="5.2" y="15.7" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.20"/>'
            '<rect x="8.7" y="15.7" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.65"/>'
            '<rect x="12.2" y="15.7" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.35"/>'
            '<rect x="15.7" y="15.7" width="3.0" height="3.0" rx="0.5" fill="{fg}" fill-opacity="0.85"/>'
        ),
    ),
    "sparkles": (
        "#D97706",
        "#FEF3C7",
        (
            '<path d="M10.2 3.2 C10.8 7.8 12.2 9.2 16.8 9.8 C12.2 10.4 10.8 11.8 10.2 16.4 '
            'C9.6 11.8 8.2 10.4 3.6 9.8 C8.2 9.2 9.6 7.8 10.2 3.2 Z" '
            'fill="{fg}" fill-opacity="0.22" stroke="{fg}" stroke-width="1.85" stroke-linejoin="round"/>'
            '<path d="M17.4 13.8 C17.7 15.8 18.4 16.5 20.4 16.8 C18.4 17.1 17.7 17.8 17.4 19.8 '
            'C17.1 17.8 16.4 17.1 14.4 16.8 C16.4 16.5 17.1 15.8 17.4 13.8 Z" '
            'fill="{fg}" stroke="{fg}" stroke-width="1.2" stroke-linejoin="round"/>'
            '<circle cx="18.2" cy="5.8" r="1.2" fill="{fg}"/>'
        ),
    ),
    "zoom": (
        "#0284C7",
        "#E0F2FE",
        (
            '<circle cx="10.4" cy="10.4" r="6.2" fill="{fg}" fill-opacity="0.14" '
            'stroke="{fg}" stroke-width="2.0"/>'
            '<line x1="15.0" y1="15.0" x2="20.2" y2="20.2" stroke="{fg}" stroke-width="2.2" stroke-linecap="round"/>'
            '<line x1="10.4" y1="7.8" x2="10.4" y2="13.0" stroke="{fg}" stroke-width="1.85" stroke-linecap="round"/>'
            '<line x1="7.8" y1="10.4" x2="13.0" y2="10.4" stroke="{fg}" stroke-width="1.85" stroke-linecap="round"/>'
        ),
    ),
    "conv": (
        "#0F766E",
        "#CCFBF1",
        (
            '<rect x="3.8" y="3.8" width="16.4" height="16.4" rx="2.2" '
            'fill="{fg}" fill-opacity="0.08" stroke="{fg}" stroke-width="1.9" stroke-linejoin="round"/>'
            '<line x1="9.27" y1="3.8" x2="9.27" y2="20.2" stroke="{fg}" stroke-width="1.4" stroke-opacity="0.7"/>'
            '<line x1="14.73" y1="3.8" x2="14.73" y2="20.2" stroke="{fg}" stroke-width="1.4" stroke-opacity="0.7"/>'
            '<line x1="3.8" y1="9.27" x2="20.2" y2="9.27" stroke="{fg}" stroke-width="1.4" stroke-opacity="0.7"/>'
            '<line x1="3.8" y1="14.73" x2="20.2" y2="14.73" stroke="{fg}" stroke-width="1.4" stroke-opacity="0.7"/>'
            '<rect x="9.27" y="9.27" width="5.46" height="5.46" fill="{fg}" fill-opacity="0.34"/>'
            '<circle cx="12" cy="12" r="1.45" fill="{fg}"/>'
        ),
    ),
    # ------------------------------------------------------------------
    # 4. Tensor Flow, Gating & Math Symbols (10)
    # ------------------------------------------------------------------
    "add": (
        "#1E293B",
        "#F1F5F9",
        (
            '<circle cx="12" cy="12" r="8.4" fill="{fg}" fill-opacity="0.08" '
            'stroke="{fg}" stroke-width="1.95"/>'
            '<line x1="12" y1="7.4" x2="12" y2="16.6" stroke="{fg}" stroke-width="2.1" stroke-linecap="round"/>'
            '<line x1="7.4" y1="12" x2="16.6" y2="12" stroke="{fg}" stroke-width="2.1" stroke-linecap="round"/>'
        ),
    ),
    "mul": (
        "#1E293B",
        "#F1F5F9",
        (
            '<circle cx="12" cy="12" r="8.4" fill="{fg}" fill-opacity="0.08" '
            'stroke="{fg}" stroke-width="1.95"/>'
            '<line x1="8.5" y1="8.5" x2="15.5" y2="15.5" stroke="{fg}" stroke-width="2.1" stroke-linecap="round"/>'
            '<line x1="15.5" y1="8.5" x2="8.5" y2="15.5" stroke="{fg}" stroke-width="2.1" stroke-linecap="round"/>'
        ),
    ),
    "concat": (
        "#0F766E",
        "#CCFBF1",
        (
            '<rect x="4.4" y="4.8" width="6.4" height="14.4" rx="2.0" '
            'fill="{fg}" fill-opacity="0.16" stroke="{fg}" stroke-width="1.9"/>'
            '<rect x="13.2" y="4.8" width="6.4" height="14.4" rx="2.0" '
            'fill="{fg}" fill-opacity="0.36" stroke="{fg}" stroke-width="1.9"/>'
            '<line x1="10.8" y1="9.2" x2="13.2" y2="9.2" stroke="{fg}" stroke-width="2.0" stroke-linecap="round"/>'
            '<line x1="10.8" y1="14.8" x2="13.2" y2="14.8" stroke="{fg}" stroke-width="2.0" stroke-linecap="round"/>'
        ),
    ),
    "split": (
        "#4F46E5",
        "#E0E7FF",
        (
            '<g fill="none" stroke="{fg}" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round">'
            '<line x1="3.6" y1="12" x2="9.8" y2="12"/>'
            '<path d="M9.8 12 C12.4 12 12.8 7.0 16.0 7.0 H19.6"/>'
            '<path d="M9.8 12 C12.4 12 12.8 17.0 16.0 17.0 H19.6"/>'
            '<path d="M17.0 4.6 L19.8 7.0 L17.0 9.4"/>'
            '<path d="M17.0 14.6 L19.8 17.0 L17.0 19.4"/>'
            '</g>'
        ),
    ),
    "downsample": (
        "#2563EB",
        "#DBEAFE",
        (
            '<g fill="none" stroke="{fg}" stroke-width="2.05" stroke-linecap="round" stroke-linejoin="round">'
            '<line x1="4.8" y1="4.8" x2="19.2" y2="4.8"/>'
            '<line x1="12" y1="8.0" x2="12" y2="19.0"/>'
            '<path d="M7.4 14.4 L12 19.2 L16.6 14.4"/>'
            '</g>'
        ),
    ),
    "upsample": (
        "#EA580C",
        "#FFEDD5",
        (
            '<g fill="none" stroke="{fg}" stroke-width="2.05" stroke-linecap="round" stroke-linejoin="round">'
            '<line x1="12" y1="16.0" x2="12" y2="5.0"/>'
            '<path d="M7.4 9.6 L12 4.8 L16.6 9.6"/>'
            '<line x1="4.8" y1="19.2" x2="19.2" y2="19.2"/>'
            '</g>'
        ),
    ),
    "gate": (
        "#7C3AED",
        "#EDE9FE",
        (
            '<line x1="3.6" y1="12" x2="20.4" y2="12" stroke="{fg}" stroke-width="1.35" stroke-opacity="0.38" stroke-linecap="round"/>'
            '<line x1="12" y1="3.6" x2="12" y2="20.4" stroke="{fg}" stroke-width="1.35" stroke-opacity="0.38" stroke-linecap="round"/>'
            '<path d="M4.2 18.6 C9.6 18.6 10.2 5.4 19.8 5.4" '
            'fill="none" stroke="{fg}" stroke-width="2.1" stroke-linecap="round"/>'
            '<circle cx="12" cy="12" r="1.65" fill="{fg}"/>'
        ),
    ),
    "norm": (
        "#0284C7",
        "#E0F2FE",
        (
            '<line x1="3.2" y1="18.2" x2="20.8" y2="18.2" stroke="{fg}" stroke-width="1.75" stroke-linecap="round"/>'
            '<line x1="12" y1="5.4" x2="12" y2="18.2" stroke="{fg}" stroke-width="1.4" stroke-dasharray="2.2 1.8" stroke-opacity="0.65"/>'
            '<path d="M3.6 18.2 C7.2 18.2 8.7 5.4 12 5.4 C15.3 5.4 16.8 18.2 20.4 18.2" '
            'fill="{fg}" fill-opacity="0.16" stroke="{fg}" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
    ),
    "loop": (
        "#0D9488",
        "#CCFBF1",
        (
            '<g fill="none" stroke="{fg}" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M5.94 8.50 A7.0 7.0 0 0 1 18.76 10.19"/>'
            '<path d="M16.1 9.4 L18.9 10.4 L19.6 7.4"/>'
            '<path d="M18.06 15.50 A7.0 7.0 0 0 1 5.24 13.81"/>'
            '<path d="M7.9 14.6 L5.1 13.6 L4.4 16.6"/>'
            '</g>'
        ),
    ),
    "loss": (
        "#DC2626",
        "#FEE2E2",
        (
            '<circle cx="12" cy="12" r="8.2" fill="{fg}" fill-opacity="0.09" stroke="{fg}" stroke-width="1.85"/>'
            '<circle cx="12" cy="12" r="4.8" fill="none" stroke="{fg}" stroke-width="1.8"/>'
            '<circle cx="12" cy="12" r="1.85" fill="{fg}"/>'
            '<line x1="19.6" y1="4.4" x2="14.0" y2="10.0" stroke="{fg}" stroke-width="1.85" stroke-linecap="round"/>'
        ),
    ),
}

ICON_NAMES: Tuple[str, ...] = tuple(_ICON_SPECS.keys())


def list_icons() -> List[str]:
    """Return the ordered list of all 30 canonical CV micro-icon names."""
    return list(ICON_NAMES)


def render_icon(
    name: str,
    x: float,
    y: float,
    size: float = 20.0,
    variant: str = "badge",
    color: Optional[str] = None,
    bg: Optional[str] = None,
) -> str:
    """Render a normalized 24x24 pure-SVG icon at ``(x, y)`` with box ``size``.

    Parameters
    ----------
    name:
        Canonical icon name from ``ICON_NAMES``.
    x, y:
        Top-left position in SVG user coordinates.
    size:
        Icon bounding box width & height in SVG units (default 20.0 = 10 pt).
    variant:
        ``"badge"`` (circular soft-tinted backdrop + crisp icon) or ``"outline"``.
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
