"""Open reference-driven SVG composition canvas for multi-venue CV diagrams.

Implements ``ArchCanvas`` with exact LaTeX print geometry (2 SVG units = 1 pt),
five Z-order layers (bg -> containers -> connectors -> nodes -> labels),
reference-cloned visual styling (``style="classic_ink" | "tinted_crisp" |
"white_card" | "soft_pill"`` plus arbitrary custom hex palettes, strokes, radii,
and serif/sans typography), packed neural ``layer_stack`` sequences (zero
Mermaid arrow clutter between adjacent ops), ``tabbed_group`` banner/pill zoom
frames, silhouettes, arrows, operator nodes, legend bars, and math labels.

Designed as an OPEN coordinate substrate: freely combine ``ArchCanvas`` with
``cv_ops.py``, ``numpy``, ``cv2``, ``Pillow``, ``matplotlib``, and custom raw
SVG ``<path>``/``<g>`` micro-schematics via ``c.add(...)``.
"""
from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple, Union
from xml.sax.saxutils import escape

try:
    from .icons import ICON_NAMES, render_icon
    from .themes import VenueTheme, build_reference_theme, get_width_pt, resolve_layout, shade_hex
except ImportError:
    from icons import ICON_NAMES, render_icon
    from themes import VenueTheme, build_reference_theme, get_width_pt, resolve_layout, shade_hex

_LAYER_ORDER: Tuple[str, ...] = ("bg", "containers", "connectors", "nodes", "labels")

_STATUS_TO_ICON: Dict[str, str] = {
    "frozen": "snowflake",
    "trainable": "flame",
    "locked": "lock",
    "unfrozen": "unlock",
}

_ARROW_STYLES: Dict[str, Dict[str, Any]] = {
    "flow": {"color": "ink", "stroke_width": 1.08, "dashed": False, "dash": "5 3.5"},
    "skip_thick": {"color": "#D1D5DB", "stroke_width": 3.4, "dashed": False, "dash": "5 3.5"},
    "gradient": {"color": "#3B7D4F", "stroke_width": 1.08, "dashed": True, "dash": "4.5 3.2"},
    "init": {"color": "muted", "stroke_width": 1.05, "dashed": True, "dash": "7 3.5 2 3.5"},
    "dashed": {"color": "ink", "stroke_width": 1.05, "dashed": True, "dash": "4.5 3.5"},
}

_DEFAULT_MARKER_SIZE: float = 5.0

_MATH_SYMBOLS: Dict[str, str] = {
    r"\alpha": "α",
    r"\beta": "β",
    r"\gamma": "γ",
    r"\delta": "δ",
    r"\epsilon": "ε",
    r"\varepsilon": "ε",
    r"\zeta": "ζ",
    r"\eta": "η",
    r"\theta": "θ",
    r"\vartheta": "ϑ",
    r"\iota": "ι",
    r"\kappa": "κ",
    r"\lambda": "λ",
    r"\mu": "μ",
    r"\nu": "ν",
    r"\xi": "ξ",
    r"\pi": "π",
    r"\rho": "ρ",
    r"\sigma": "σ",
    r"\tau": "τ",
    r"\upsilon": "υ",
    r"\phi": "φ",
    r"\varphi": "φ",
    r"\chi": "χ",
    r"\psi": "ψ",
    r"\omega": "ω",
    r"\Gamma": "Γ",
    r"\Delta": "Δ",
    r"\Theta": "Θ",
    r"\Lambda": "Λ",
    r"\Xi": "Ξ",
    r"\Pi": "Π",
    r"\Sigma": "Σ",
    r"\Upsilon": "Υ",
    r"\Phi": "Φ",
    r"\Psi": "Ψ",
    r"\Omega": "Ω",
    r"\ell": "ℓ",
    r"\times": "×",
    r"\div": "÷",
    r"\cdot": "·",
    r"\odot": "⊙",
    r"\oplus": "⊕",
    r"\ominus": "⊖",
    r"\otimes": "⊗",
    r"\pm": "±",
    r"\mp": "∓",
    r"\nabla": "∇",
    r"\partial": "∂",
    r"\in": "∈",
    r"\notin": "∉",
    r"\subset": "⊂",
    r"\subseteq": "⊆",
    r"\supset": "⊃",
    r"\supseteq": "⊇",
    r"\cup": "∪",
    r"\cap": "∩",
    r"\emptyset": "∅",
    r"\varnothing": "∅",
    r"\forall": "∀",
    r"\exists": "∃",
    r"\sim": "∼",
    r"\simeq": "≃",
    r"\cong": "≅",
    r"\equiv": "≡",
    r"\propto": "∝",
    r"\le": "≤",
    r"\leq": "≤",
    r"\ge": "≥",
    r"\geq": "≥",
    r"\ll": "≪",
    r"\gg": "≫",
    r"\approx": "≈",
    r"\neq": "≠",
    r"\ne": "≠",
    r"\rightarrow": "→",
    r"\longrightarrow": "⟶",
    r"\to": "→",
    r"\leftarrow": "←",
    r"\gets": "←",
    r"\leftrightarrow": "↔",
    r"\Rightarrow": "⇒",
    r"\Longrightarrow": "⟹",
    r"\Leftarrow": "⇐",
    r"\Leftrightarrow": "⇔",
    r"\mapsto": "↦",
    r"\uparrow": "↑",
    r"\downarrow": "↓",
    r"\infty": "∞",
    r"\top": "⊤",
    r"\bot": "⊥",
    r"\perp": "⊥",
    r"\int": "∫",
    r"\sum": "∑",
    r"\prod": "∏",
    r"\parallel": "∥",
    r"\Vert": "∥",
    r"\|": "∥",
    r"\mid": "|",
    r"\langle": "⟨",
    r"\rangle": "⟩",
    r"\lfloor": "⌊",
    r"\rfloor": "⌋",
    r"\lceil": "⌈",
    r"\rceil": "⌉",
    r"\dots": "…",
    r"\ldots": "…",
    r"\cdots": "⋯",
    r"\vdots": "⋮",
    r"\prime": "′",
    r"\star": "⋆",
    r"\ast": "∗",
    r"\circ": "∘",
    r"\bullet": "•",
    r"\mathbb{R}": "ℝ",
    r"\mathbb{C}": "ℂ",
    r"\mathbb{Z}": "ℤ",
    r"\mathbb{N}": "ℕ",
    r"\mathbb{E}": "𝔼",
    r"\mathcal{L}": "ℒ",
    r"\mathcal{P}": "𝒫",
    r"\mathcal{F}": "ℱ",
    r"\mathcal{N}": "𝒩",
    r"\mathcal{D}": "𝒟",
    r"\mathcal{G}": "𝒢",
    r"\mathcal{H}": "ℋ",
    r"\mathcal{M}": "ℳ",
    r"\mathcal{O}": "𝒪",
    r"\mathcal{S}": "𝒮",
    r"\mathcal{T}": "𝒯",
    r"\mathcal{U}": "𝒰",
    r"\mathcal{V}": "𝒱",
    r"\mathcal{W}": "𝒲",
    r"\mathcal{X}": "𝒳",
    r"\mathcal{Y}": "𝒴",
    r"\mathcal{Z}": "𝒵",
}

_UPRIGHT_MATH_FUNCS: Tuple[str, ...] = (
    "Softmax",
    "Sigmoid",
    "LayerNorm",
    "GELU",
    "SiLU",
    "ReLU",
    "Conv",
    "Prox",
    "softmax",
    "sigmoid",
    "tanh",
    "sinh",
    "cosh",
    "exp",
    "log",
    "ln",
    "sin",
    "cos",
    "tan",
    "max",
    "min",
    "sup",
    "inf",
    "arg",
    "det",
    "dim",
    "diag",
)

_COMBINING_ACCENTS: Dict[str, str] = {
    "hat": "\u0302",
    "widehat": "\u0302",
    "bar": "\u0304",
    "overline": "\u0304",
    "tilde": "\u0303",
    "widetilde": "\u0303",
    "vec": "\u20d7",
    "dot": "\u0307",
}

_SPACING_MACROS_RE = re.compile(r"\\(?:qquad|quad|;|,|:)")
_ZERO_SPACE_MACROS_RE = re.compile(r"\\!")
_TEXT_WRAPPER_RE = re.compile(r"\\(?:text|textbf|textit|textrm|mathsf|mathrm|mathit|operatorname)\{([^{}]*)\}")
_GENERIC_FONT_WRAPPER_RE = re.compile(r"\\(?:mathcal|mathbb)\{([^{}]*)\}")
_FRAC_SIMPLE_RE = re.compile(r"\\(?:d|t)?frac\{([^{}]+)\}\{([^{}]+)\}")
_ACCENT_MACRO_RE = re.compile(r"\\(widehat|widetilde|overline|hat|bar|tilde|vec|dot)\{([^{}]+)\}")
_BOLD_MACRO_RE = re.compile(r"\\(?:mathbf|boldsymbol|bm)\{([^{}]+)\}")
_SQRT_MACRO_RE = re.compile(r"\\sqrt\{([^{}]+)\}")


def _anchor_box(x: float, y: float, w: float, h: float) -> Dict[str, Any]:
    cx = x + w * 0.5
    cy = y + h * 0.5
    return {
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "left": (x, cy),
        "right": (x + w, cy),
        "top": (cx, y),
        "bottom": (cx, y + h),
        "center": (cx, cy),
    }


def _replace_math_macros(expr: str) -> str:
    """Convert common LaTeX macros, spacing commands, wrappers, and inline fractions to clean Unicode."""
    # Recover accidental non-raw Python string escapes (\frac -> \x0crac, \bar -> \x08ar, \text -> \text)
    out = (
        expr.replace("\x0crac{", r"\frac{")
        .replace("\x08ar{", r"\bar{")
        .replace("\x08eta", r"\beta")
        .replace("\t", r"\t")
    )
    # Strip \left / \right sizing prefixes and unescape literal symbols
    out = re.sub(r"\\(?:left|right)\s*(?=[\(\)\[\]\{\}\|\.])", "", out)
    out = out.replace(r"\{", "(").replace(r"\}", ")")
    out = out.replace(r"\%", "%").replace(r"\&", "&").replace(r"\#", "#").replace(r"\_", "-")
    out = _SPACING_MACROS_RE.sub(" ", out)
    out = _ZERO_SPACE_MACROS_RE.sub("", out)
    out = out.replace(r"\ ", " ")

    # Replace exact Greek / operator / blackboard / calligraphic symbols with word-boundary protection (\to vs \top, \in vs \inf)
    for macro in sorted(_MATH_SYMBOLS.keys(), key=len, reverse=True):
        sym = _MATH_SYMBOLS[macro]
        if macro[-1].isalpha():
            out = re.sub(rf"{re.escape(macro)}(?![A-Za-z])", lambda _, v=sym: v, out)
        else:
            out = out.replace(macro, sym)

    # Replace standard upright function macros (\exp, \ln, \sin, \softmax, ...)
    for fn in _UPRIGHT_MATH_FUNCS:
        out = re.sub(rf"\\{fn}\b", fn, out)

    def _apply_accent(match: re.Match[str]) -> str:
        cmd, inner = match.group(1), match.group(2).strip()
        comb = _COMBINING_ACCENTS.get(cmd, "")
        if not inner:
            return ""
        return inner[0] + comb + inner[1:]

    def _apply_frac(match: re.Match[str]) -> str:
        num = match.group(1).strip()
        den = match.group(2).strip()
        if any(op in num for op in ("+", "-", " ")) and len(num) > 2:
            num = f"({num})"
        if any(op in den for op in ("+", "-", " ", "×", "·", "/")) and len(den) > 2:
            den = f"({den})"
        return f"{num}/{den}"

    def _apply_sqrt(match: re.Match[str]) -> str:
        inner = match.group(1).strip()
        return f"√{inner}" if len(inner) == 1 else f"√({inner})"

    # Iteratively resolve nested wrappers (\text{...}, \mathbf{...}, \hat{...}, \frac{a}{b}, \sqrt{...})
    for _ in range(4):
        prev = out
        out = _TEXT_WRAPPER_RE.sub(lambda m: m.group(1), out)
        out = _BOLD_MACRO_RE.sub(lambda m: m.group(1), out)
        out = _GENERIC_FONT_WRAPPER_RE.sub(lambda m: m.group(1), out)
        out = _ACCENT_MACRO_RE.sub(_apply_accent, out)
        out = _SQRT_MACRO_RE.sub(_apply_sqrt, out)
        out = _FRAC_SIMPLE_RE.sub(_apply_frac, out)
        if out == prev:
            break

    # Collapse multiple spaces left by removed spacing macros
    out = re.sub(r" {2,}", " ", out)
    return out


def _flatten_nested_script(text: str) -> str:
    """Flatten nested _ / ^ / {} inside an already-shifted subscript/superscript token."""
    s = re.sub(r"_\{([^{}]*)\}", lambda m: m.group(1), text)
    s = re.sub(r"\^\{([^{}]*)\}", lambda m: m.group(1), s)
    s = s.replace("_", "").replace("^", "").replace("{", "").replace("}", "")
    return s


def _tokenize_math_scripts(expr: str) -> List[Tuple[str, str]]:
    """Split a macro-cleaned math string into ('base'|'sub'|'sup', content) tokens with balanced braces."""
    tokens: List[Tuple[str, str]] = []
    buf: List[str] = []
    i = 0
    n = len(expr)

    def _flush_base() -> None:
        if buf:
            raw_base = "".join(buf).replace("{", "").replace("}", "")
            if raw_base:
                tokens.append(("base", raw_base))
            buf.clear()

    while i < n:
        ch = expr[i]
        if ch in ("_", "^") and i + 1 < n:
            kind = "sub" if ch == "_" else "sup"
            if expr[i + 1] == "{":
                depth = 1
                j = i + 2
                while j < n and depth > 0:
                    if expr[j] == "{":
                        depth += 1
                    elif expr[j] == "}":
                        depth -= 1
                    j += 1
                if depth == 0:
                    _flush_base()
                    inner = _flatten_nested_script(expr[i + 2 : j - 1])
                    if inner:
                        tokens.append((kind, inner))
                    i = j
                    continue
            else:
                m = re.match(r"[A-Za-z0-9\u0370-\u03FF\u0300-\u036F\+\-]+", expr[i + 1 :])
                if m:
                    _flush_base()
                    tokens.append((kind, m.group(0)))
                    i += 1 + len(m.group(0))
                    continue
        if ch not in ("{", "}"):
            buf.append(ch)
        i += 1

    _flush_base()
    return tokens


def _rounded_polygon_path(vertices: Sequence[Tuple[float, float]], radius: float) -> str:
    """Build a closed SVG path with smooth quadratic-rounded corners."""
    n = len(vertices)
    if n < 3:
        raise ValueError("Polygon requires at least 3 vertices.")
    if radius <= 0.1:
        head = f"M {vertices[0][0]:.2f} {vertices[0][1]:.2f}"
        rest = " ".join(f"L {vx:.2f} {vy:.2f}" for vx, vy in vertices[1:])
        return f"{head} {rest} Z"

    starts: List[Tuple[float, float]] = []
    ends: List[Tuple[float, float]] = []
    for i in range(n):
        p_prev = vertices[(i - 1) % n]
        p_curr = vertices[i]
        p_next = vertices[(i + 1) % n]
        vx_in, vy_in = p_curr[0] - p_prev[0], p_curr[1] - p_prev[1]
        vx_out, vy_out = p_next[0] - p_curr[0], p_next[1] - p_curr[1]
        len_in = math.hypot(vx_in, vy_in)
        len_out = math.hypot(vx_out, vy_out)
        r = min(radius, len_in * 0.36, len_out * 0.36)
        if r > 0.25 and len_in > 1e-6 and len_out > 1e-6:
            ax = p_curr[0] - (vx_in / len_in) * r
            ay = p_curr[1] - (vy_in / len_in) * r
            bx = p_curr[0] + (vx_out / len_out) * r
            by = p_curr[1] + (vy_out / len_out) * r
            starts.append((ax, ay))
            ends.append((bx, by))
        else:
            starts.append(p_curr)
            ends.append(p_curr)

    cmds: List[str] = [f"M {starts[0][0]:.2f} {starts[0][1]:.2f}"]
    for i in range(n):
        p_curr = vertices[i]
        sx, sy = starts[i]
        ex, ey = ends[i]
        if i > 0:
            cmds.append(f"L {sx:.2f} {sy:.2f}")
        if math.hypot(ex - sx, ey - sy) > 0.1:
            cmds.append(f"Q {p_curr[0]:.2f} {p_curr[1]:.2f} {ex:.2f} {ey:.2f}")
    cmds.append("Z")
    return " ".join(cmds)


class ArchCanvas:
    """5-layer reference-configurable SVG architecture diagram builder (2 SVG units = 1 pt)."""

    def __init__(
        self,
        venue: str = "cvpr",
        layout: Optional[str] = None,
        height_pt: float = 240.0,
        width_pt: Optional[float] = None,
        bg: Optional[str] = None,
        style: Optional[Any] = None,
        palette: Optional[Mapping[str, str]] = None,
        strokes: Optional[Mapping[str, str]] = None,
        font_mode: Optional[str] = None,
        module_rx: Optional[float] = None,
        stroke_mode: Optional[str] = None,
        stroke_width: Optional[float] = None,
        shadow_enabled: Optional[bool] = None,
    ) -> None:
        self.venue: str = venue.strip().lower()
        self.layout: str = resolve_layout(self.venue, layout)
        self.theme: VenueTheme = build_reference_theme(
            venue=self.venue,
            style=style,
            palette=palette,
            strokes=strokes,
            font_mode=font_mode,
            module_rx=module_rx,
            stroke_mode=stroke_mode,
            stroke_width=stroke_width,
            shadow_enabled=shadow_enabled,
            bg=bg,
        )
        self.fonts: Dict[str, str] = dict(self.theme.fonts)
        self.width_pt: float = float(width_pt) if width_pt is not None else get_width_pt(self.venue, self.layout)
        self.height_pt: float = float(height_pt)
        self.w: float = round(self.width_pt * 2.0, 4)
        self.h: float = round(self.height_pt * 2.0, 4)
        self.bg: str = self.theme.bg if bg is None else bg

        self.defs: List[str] = []
        self.layers: Dict[str, List[str]] = {name: [] for name in _LAYER_ORDER}
        self._markers: Dict[Tuple[str, float], str] = {}

        self._init_default_defs()
        if self.bg and self.bg.lower() not in ("none", "transparent"):
            bg_hex = self.resolve_color(self.bg)
            self.layers["bg"].append(
                f'<rect x="0" y="0" width="{self.w:.1f}" height="{self.h:.1f}" fill="{escape(bg_hex)}"/>'
            )

    def _init_default_defs(self) -> None:
        self.defs.append(
            '<filter id="pill-shadow" x="-12%" y="-16%" width="124%" height="140%">'
            '<feDropShadow dx="0" dy="1.3" stdDeviation="1.7" flood-color="#0F172A" flood-opacity="0.08"/>'
            "</filter>"
        )
        self.defs.append(
            '<filter id="card-shadow" x="-10%" y="-14%" width="120%" height="136%">'
            '<feDropShadow dx="0" dy="2.0" stdDeviation="2.6" flood-color="#0F172A" flood-opacity="0.10"/>'
            "</filter>"
        )
        for token in ("ink", "muted", "accent", "accent2", "sky", "mint", "peach", "lavender"):
            line_hex = self._resolve_line_color(token)
            self._register_marker(f"arrow-{token}", line_hex, marker_size=_DEFAULT_MARKER_SIZE)

    def _register_marker(self, marker_id: str, hex_color: str, marker_size: float = _DEFAULT_MARKER_SIZE) -> str:
        key = (hex_color.strip().upper(), round(marker_size, 1))
        if key in self._markers:
            return self._markers[key]
        self._markers[key] = marker_id
        self.defs.append(
            f'<marker id="{marker_id}" viewBox="0 0 10 10" refX="8.2" refY="5.0" '
            f'markerUnits="userSpaceOnUse" markerWidth="{marker_size:.1f}" markerHeight="{marker_size:.1f}" '
            f'orient="auto-start-reverse">'
            f'<path d="M 0.8 2.2 L 9.0 5.0 L 0.8 7.8 L 2.4 5.0 Z" fill="{escape(hex_color)}"/>'
            f"</marker>"
        )
        return marker_id

    def _ensure_marker(self, hex_color: str, marker_size: float = _DEFAULT_MARKER_SIZE) -> str:
        key = (hex_color.strip().upper(), round(marker_size, 1))
        if key in self._markers:
            return self._markers[key]
        slug = re.sub(r"[^A-Za-z0-9]+", "", hex_color.strip().lower()) or "custom"
        sz_tag = f"-s{int(round(marker_size * 10))}" if abs(marker_size - _DEFAULT_MARKER_SIZE) > 0.2 else ""
        marker_id = f"arrow-c-{slug}{sz_tag}"
        return self._register_marker(marker_id, hex_color, marker_size=marker_size)

    # ------------------------------------------------------------------
    # Layer & Color Resolution Contract
    # ------------------------------------------------------------------
    def add(self, svg_fragment: str, layer: str = "nodes") -> None:
        """Append a raw SVG fragment onto one of the 5 Z-order layers."""
        if layer not in self.layers:
            valid = ", ".join(_LAYER_ORDER)
            raise ValueError(f"Unknown layer {layer!r}. Valid layers: {valid}")
        self.layers[layer].append(svg_fragment)

    def resolve_color(self, token_or_hex: Optional[str]) -> str:
        """Resolve a semantic palette token or raw CSS/hex color."""
        if not token_or_hex:
            return self.theme.palette["ink"]
        raw = token_or_hex.strip()
        if raw.startswith("#") or raw.startswith("rgb") or raw.startswith("url(") or raw.lower() in ("none", "transparent"):
            return raw
        key = raw.lower()
        if key in self.theme.palette:
            return self.theme.palette[key]
        if key in self.theme.strokes:
            return self.theme.strokes[key]
        return raw

    def resolve_stroke(self, token_or_hex: Optional[str]) -> str:
        """Resolve a tone-on-tone border color for a semantic token or hex color."""
        if not token_or_hex:
            return self.theme.strokes.get("mist", "#94A3B8")
        raw = token_or_hex.strip()
        if raw.startswith("#") or raw.startswith("rgb") or raw.lower() in ("none", "transparent"):
            return raw
        key = raw.lower()
        if key in self.theme.strokes:
            return self.theme.strokes[key]
        if key in self.theme.palette:
            pal = self.theme.palette[key]
            return shade_hex(pal, 0.78) if pal.startswith("#") else pal
        return raw

    def _resolve_line_color(self, token_or_hex: Optional[str]) -> str:
        if not token_or_hex:
            return self.theme.palette["ink"]
        raw = token_or_hex.strip()
        if raw.startswith("#") or raw.startswith("rgb"):
            return raw
        key = raw.lower()
        if key in ("ink", "muted", "accent", "accent2", "stage_border"):
            return self.theme.palette[key]
        if key in self.theme.strokes:
            return self.theme.strokes[key]
        return self.resolve_color(raw)

    # ------------------------------------------------------------------
    # Internal Box Styling, Typography & Status Icon Helpers
    # ------------------------------------------------------------------
    def _resolve_box_style(
        self,
        role: str,
        white_card: bool,
        hero: bool,
        shadow: Optional[bool],
        stroke: Optional[str],
        stroke_width: Optional[float] = None,
    ) -> Tuple[str, str, float, str]:
        role_key = role.strip().lower()
        is_raw_hex = role.strip().startswith("#")

        if white_card or self.theme.module_stroke_mode == "white_card":
            fill_hex = "#FFFFFF"
            stroke_hex = self.resolve_stroke(role) if stroke is None else self.resolve_stroke(stroke)
            base_sw = 1.65 if hero else max(1.30, self.theme.module_stroke_width or 1.40)
            if white_card and self.theme.module_stroke_mode != "white_card":
                base_sw = 1.65 if hero else 1.40
            stroke_w = (base_sw if stroke_width is None else float(stroke_width)) if stroke_hex.lower() != "none" else 0.0
            use_shadow = self.theme.shadow_enabled if shadow is None else shadow
        elif self.theme.module_stroke_mode == "ink":
            fill_hex = self.resolve_color(role)
            if stroke is not None:
                stroke_hex = self.resolve_stroke(stroke)
            elif hero:
                stroke_hex = self.resolve_stroke(role)
            else:
                stroke_hex = self.theme.palette["ink"]
            default_sw = self.theme.module_stroke_width + (0.45 if hero else 0.0)
            stroke_w = (default_sw if stroke_width is None else float(stroke_width)) if stroke_hex.lower() != "none" else 0.0
            use_shadow = self.theme.shadow_enabled if shadow is None else shadow
        elif self.theme.module_stroke_mode == "neutral_hero":
            is_hero = hero or role_key in ("primary", "accent", "accent2")
            if not is_hero and not is_raw_hex:
                fill_hex = self.theme.palette["neutral"]
                stroke_hex = self.theme.strokes["neutral"] if stroke is None else self.resolve_stroke(stroke)
                default_sw = self.theme.module_stroke_width
            else:
                if role_key in ("accent", "accent2"):
                    fill_hex = self.theme.palette["peach"]
                    default_stroke = self.theme.strokes["peach"]
                else:
                    fill_hex = self.resolve_color(role)
                    default_stroke = self.resolve_stroke(role)
                stroke_hex = default_stroke if stroke is None else self.resolve_stroke(stroke)
                default_sw = max(1.25, self.theme.module_stroke_width)
            stroke_w = (default_sw if stroke_width is None else float(stroke_width)) if stroke_hex.lower() != "none" else 0.0
            use_shadow = (self.theme.shadow_enabled and hero) if shadow is None else shadow
        elif self.theme.module_stroke_mode == "none":
            fill_hex = self.resolve_color(role)
            if stroke is not None:
                stroke_hex = self.resolve_stroke(stroke)
                default_sw = 1.1 if stroke_hex.lower() != "none" else 0.0
            elif hero:
                stroke_hex = self.resolve_stroke(role)
                default_sw = 1.25
            else:
                stroke_hex = "none"
                default_sw = 0.0
            stroke_w = (default_sw if stroke_width is None else float(stroke_width)) if stroke_hex.lower() != "none" else 0.0
            use_shadow = (self.theme.shadow_enabled and hero) if shadow is None else shadow
        else:
            fill_hex = self.resolve_color(role)
            stroke_hex = self.resolve_stroke(role) if stroke is None else self.resolve_stroke(stroke)
            default_sw = self.theme.module_stroke_width + (0.35 if hero else 0.0)
            stroke_w = (default_sw if stroke_width is None else float(stroke_width)) if stroke_hex.lower() != "none" else 0.0
            use_shadow = self.theme.shadow_enabled if shadow is None else shadow

        filter_attr = ""
        if use_shadow:
            filter_attr = ' filter="url(#card-shadow)"' if hero else ' filter="url(#pill-shadow)"'
        return fill_hex, stroke_hex, stroke_w, filter_attr

    def _build_box_text(
        self,
        txt_cx: float,
        txt_cy: float,
        label: str,
        sublabel: Optional[str],
        font_pt: float,
        bold: bool,
        hero: bool,
        vertical: bool,
        text_color: Optional[str],
        italic: bool = False,
        font_family: Optional[str] = None,
    ) -> str:
        ink_hex = self.resolve_color(text_color) if text_color else self.theme.palette["ink"]
        fam = font_family if font_family is not None else self.fonts["ui"]
        font_px = font_pt * 2.0
        lines = [ln for ln in label.split("\n")] if label else []
        sub_px = max(12.0, (font_pt - 1.2) * 2.0) if sublabel else 0.0
        line_h = font_px * 1.20
        total_h = len(lines) * line_h + (sub_px * 1.25 if sublabel else 0.0)
        start_y = txt_cy - total_h * 0.5 + line_h * 0.5
        weight = "500" if (bold or hero) else "400"
        style_attr = ' font-style="italic"' if italic else ""

        text_parts: List[str] = []
        for idx, line in enumerate(lines):
            ly = start_y + idx * line_h + font_px * 0.34
            text_parts.append(
                f'<text x="{txt_cx:.2f}" y="{ly:.2f}" text-anchor="middle" '
                f'font-family="{escape(fam)}" font-size="{font_px:.2f}" '
                f'font-weight="{weight}"{style_attr} fill="{escape(ink_hex)}">{escape(line)}</text>'
            )
        if sublabel:
            sub_y = start_y + len(lines) * line_h + sub_px * 0.28
            muted_hex = self.theme.palette["muted"]
            text_parts.append(
                f'<text class="cv-sublabel" x="{txt_cx:.2f}" y="{sub_y:.2f}" text-anchor="middle" '
                f'font-family="{escape(fam)}" font-size="{sub_px:.2f}" '
                f'font-weight="400" fill="{escape(muted_hex)}">{escape(sublabel)}</text>'
            )

        if not text_parts:
            return ""
        joined = "".join(text_parts)
        if vertical:
            return f'<g transform="rotate(-90 {txt_cx:.2f} {txt_cy:.2f})">{joined}</g>'
        return joined

    def _add_status_icon(
        self,
        x: float,
        y: float,
        w: float,
        status: Optional[str],
        status_variant: str = "compact",
        opacity: float = 1.0,
    ) -> None:
        if not status:
            return
        sv = status_variant.strip().lower()
        if sv not in ("compact", "outline", "badge"):
            raise ValueError(f"Invalid status_variant {status_variant!r}. Expected 'compact', 'outline', or 'badge'.")
        icon_name = _STATUS_TO_ICON.get(status.strip().lower(), status.strip().lower())
        if sv == "badge":
            icon_sz = 17.0
            bx = min(self.w - icon_sz - 1.0, x + w - icon_sz * 0.68)
            by = max(1.0, y - icon_sz * 0.32)
            frag = render_icon(icon_name, bx, by, size=icon_sz, variant="badge")
        else:
            icon_sz = 14.0
            bx = min(self.w - icon_sz - 1.0, x + w - icon_sz * 0.62)
            by = max(1.0, y - icon_sz * 0.30)
            frag = render_icon(icon_name, bx, by, size=icon_sz, variant="outline")
        if opacity < 0.999:
            frag = f'<g opacity="{opacity:.2f}">{frag}</g>'
        self.add(frag, layer="labels")

    # ------------------------------------------------------------------
    # Core Diagram Primitives
    # ------------------------------------------------------------------
    def module_box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        role: str = "sky",
        vertical: bool = False,
        hero: bool = False,
        shadow: Optional[bool] = None,
        stroke: Optional[str] = None,
        stroke_width: Optional[float] = None,
        rx: Optional[float] = None,
        font_pt: float = 7.8,
        bold: bool = False,
        italic: bool = False,
        font_family: Optional[str] = None,
        status: Optional[str] = None,
        icon: Optional[str] = None,
        layer: str = "nodes",
        text_color: Optional[str] = None,
        white_card: bool = False,
        opacity: float = 1.0,
        status_variant: str = "compact",
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Draw a reference-styled neural module box and return its anchors.

        Note: Prefer ``c.op_pill(...)`` or ``c.layer_stack(...)`` for neural
        operators in Fig. 2 frameworks. ``sublabel`` is omitted from the default
        signature to discourage SaaS two-line black-box cards (``> 1`` triggers
        ``--de-ai`` audit failure).
        """
        sublabel: Optional[str] = kwargs.pop("sublabel", None)
        if kwargs:
            unexpected = ", ".join(sorted(kwargs.keys()))
            raise TypeError(f"module_box() got unexpected keyword argument(s): {unexpected}")
        rx_val = self.theme.module_rx if rx is None else float(rx)
        fill_hex, stroke_hex, stroke_w, filter_attr = self._resolve_box_style(
            role=role,
            white_card=white_card,
            hero=hero,
            shadow=shadow,
            stroke=stroke,
            stroke_width=stroke_width,
        )
        stroke_attr = (
            f' stroke="{escape(stroke_hex)}" stroke-width="{stroke_w:.2f}"'
            if stroke_w > 0 and stroke_hex.lower() != "none"
            else ' stroke="none"'
        )
        parts: List[str] = [
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'rx="{rx_val:.2f}" ry="{rx_val:.2f}" fill="{escape(fill_hex)}"{stroke_attr}{filter_attr}/>'
        ]

        cx = x + w * 0.5
        cy = y + h * 0.5
        txt_cx = cx
        txt_cy = cy

        if icon:
            icon_key = _STATUS_TO_ICON.get(icon.strip().lower(), icon.strip().lower())
            if vertical:
                icon_sz = min(w * 0.58, 18.0)
                ix = cx - icon_sz * 0.5
                iy = y + 7.0
                parts.append(render_icon(icon_key, ix, iy, size=icon_sz, variant="outline"))
                txt_cy = cy + icon_sz * 0.45
            else:
                icon_sz = min(h * 0.50, 18.0)
                ix = x + 9.0
                iy = cy - icon_sz * 0.5
                parts.append(render_icon(icon_key, ix, iy, size=icon_sz, variant="outline"))
                txt_cx = cx + icon_sz * 0.42

        txt_svg = self._build_box_text(
            txt_cx=txt_cx,
            txt_cy=txt_cy,
            label=label,
            sublabel=sublabel,
            font_pt=font_pt,
            bold=bold,
            hero=hero,
            vertical=vertical,
            text_color=text_color,
            italic=italic,
            font_family=font_family,
        )
        if txt_svg:
            parts.append(txt_svg)

        body = "".join(parts)
        if opacity < 0.999:
            body = f'<g opacity="{opacity:.2f}">{body}</g>'
        self.add(body, layer=layer)

        self._add_status_icon(x, y, w, status=status, status_variant=status_variant, opacity=opacity)
        return _anchor_box(x, y, w, h)

    def op_pill(
        self,
        x: float,
        y: float,
        label: str,
        role: str = "mint",
        w: float = 18.5,
        h: float = 58.0,
        rx: float = 2.4,
        font_pt: float = 7.2,
        bold: bool = False,
        hero: bool = False,
        italic: bool = False,
        stroke: Optional[str] = None,
        stroke_width: Optional[float] = None,
        text_color: Optional[str] = None,
        shadow: Optional[bool] = None,
        vertical: bool = True,
        layer: str = "nodes",
    ) -> Dict[str, Any]:
        """First-class compact -90 deg vertical operator capsule (PAN-Crafter / FDMamba / ScaleFormer style)."""
        return self.module_box(
            x=x,
            y=y,
            w=w,
            h=h,
            label=label,
            role=role,
            vertical=vertical,
            hero=hero,
            shadow=shadow,
            stroke=stroke,
            stroke_width=stroke_width,
            rx=rx,
            font_pt=font_pt,
            bold=bold,
            italic=italic,
            text_color=text_color,
            layer=layer,
        )

    def layer_stack(
        self,
        x: float,
        y: float,
        layers: Sequence[Union[Tuple[str, str], Dict[str, Any]]],
        orientation: str = "horizontal",
        strip_w: float = 21.0,
        strip_h: float = 72.0,
        gap: float = 1.6,
        rx: Optional[float] = None,
        stroke: Optional[str] = None,
        stroke_width: Optional[float] = None,
        font_pt: float = 7.2,
        bold: bool = False,
        italic: bool = False,
        shadow: Optional[bool] = None,
        spine: bool = False,
        layer: str = "nodes",
    ) -> Dict[str, Any]:
        """Draw tightly packed sequential CV layers WITHOUT Mermaid arrow clutter.

        Matches PAN-Crafter (`[LayerNorm][SiLU][Conv 3x3]`), FDMamba (`[Linear][LS][GS]`),
        and S2BNet (`[AvgPool][Flatten][Linear][ReLU][Linear]`), returning overall
        bounding anchors plus ``"items"`` (individual anchor dicts per layer strip).
        """
        if not layers:
            raise ValueError("layer_stack() requires at least 1 layer item.")
        orient = orientation.strip().lower()
        if orient not in ("horizontal", "vertical"):
            raise ValueError(f"Invalid orientation {orientation!r}. Expected 'horizontal' or 'vertical'.")

        items_out: List[Dict[str, Any]] = []
        cursor = 0.0
        for spec in layers:
            if isinstance(spec, Mapping):
                lbl = str(spec.get("label", ""))
                role = str(spec.get("role", "mist"))
                lw = float(spec.get("w", strip_w))
                lh = float(spec.get("h", strip_h))
                item_hero = bool(spec.get("hero", False))
                item_stroke = spec.get("stroke", stroke)
                item_tc = spec.get("text_color", None)
                item_bold = bool(spec.get("bold", bold))
                item_italic = bool(spec.get("italic", italic))
                item_vert = bool(spec.get("vertical", orient == "horizontal"))
            else:
                lbl, role = str(spec[0]), str(spec[1])
                lw, lh = float(strip_w), float(strip_h)
                item_hero = False
                item_stroke = stroke
                item_tc = None
                item_bold = bold
                item_italic = italic
                item_vert = orient == "horizontal"

            ix = (x + cursor) if orient == "horizontal" else x
            iy = y if orient == "horizontal" else (y + cursor)
            anc = self.module_box(
                ix,
                iy,
                lw,
                lh,
                lbl,
                role=role,
                vertical=item_vert,
                hero=item_hero,
                shadow=shadow,
                stroke=item_stroke,
                stroke_width=stroke_width,
                rx=rx,
                font_pt=font_pt,
                bold=item_bold,
                italic=item_italic,
                text_color=item_tc,
                layer=layer,
            )
            items_out.append(anc)
            cursor += (lw if orient == "horizontal" else lh) + gap

        min_x = min(it["x"] for it in items_out)
        min_y = min(it["y"] for it in items_out)
        max_x = max(it["x"] + it["w"] for it in items_out)
        max_y = max(it["y"] + it["h"] for it in items_out)
        total_w = max_x - min_x
        total_h = max_y - min_y

        if spine and len(items_out) > 1:
            ink_hex = self.theme.palette["ink"]
            if orient == "horizontal":
                cy = min_y + total_h * 0.5
                self.add(
                    f'<line class="layer-stack-spine" x1="{min_x:.2f}" y1="{cy:.2f}" '
                    f'x2="{max_x:.2f}" y2="{cy:.2f}" stroke="{escape(ink_hex)}" stroke-width="1.15"/>',
                    layer="connectors",
                )
            else:
                cx = min_x + total_w * 0.5
                self.add(
                    f'<line class="layer-stack-spine" x1="{cx:.2f}" y1="{min_y:.2f}" '
                    f'x2="{cx:.2f}" y2="{max_y:.2f}" stroke="{escape(ink_hex)}" stroke-width="1.15"/>',
                    layer="connectors",
                )

        self.add(
            f'<rect class="cv-layer-stack" x="{min_x:.2f}" y="{min_y:.2f}" '
            f'width="{total_w:.2f}" height="{total_h:.2f}" fill="none" stroke="none"/>',
            layer="containers",
        )
        out = _anchor_box(min_x, min_y, total_w, total_h)
        out["items"] = items_out
        return out

    def tabbed_group(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        role: str = "sky",
        tab_style: str = "top_banner",
        fill: Optional[str] = None,
        fill_opacity: float = 0.55,
        stroke: Optional[str] = None,
        dashed: bool = True,
        rx: float = 3.5,
        title_pt: float = 8.2,
        title_color: Optional[str] = None,
        italic_title: bool = False,
        shadow_tab: bool = False,
        layer: str = "containers",
    ) -> Dict[str, Any]:
        """Draw a FDMamba top-banner or S2BNet floating-pill zoom-in container."""
        tstyle = tab_style.strip().lower()
        if tstyle not in ("top_banner", "floating_pill"):
            raise ValueError(f"Invalid tab_style {tab_style!r}. Expected 'top_banner' or 'floating_pill'.")

        tab_fill = self.resolve_color(role)
        border_hex = self.resolve_stroke(stroke if stroke is not None else role)
        dash_attr = ' stroke-dasharray="5.5 3.5"' if dashed else ""
        cls_attr = ' class="stage-group-dashed"' if dashed else ' class="tabbed-group"'

        if fill is None:
            body_fill = shade_hex(tab_fill, 1.05) if tstyle == "top_banner" else "none"
        else:
            body_fill = self.resolve_color(fill)

        op_attr = (
            ""
            if body_fill.lower() in ("none", "transparent") or fill_opacity >= 0.999
            else f' fill-opacity="{fill_opacity:.2f}"'
        )
        title_px = title_pt * 2.0
        t_ink = self.resolve_color(title_color) if title_color else self.theme.palette["ink"]
        it_attr = ' font-style="italic"' if italic_title else ""

        if tstyle == "top_banner":
            banner_h = max(22.0, title_px + 8.0)
            clip_id = f"banner-clip-{len(self.defs) + 1}"
            self.defs.append(
                f'<clipPath id="{clip_id}"><rect x="{x:.2f}" y="{y:.2f}" '
                f'width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}"/></clipPath>'
            )
            self.add(
                f'<g>'
                f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
                f'rx="{rx:.2f}" ry="{rx:.2f}" fill="{escape(body_fill)}"{op_attr} stroke="none"/>'
                f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{banner_h:.2f}" '
                f'fill="{escape(tab_fill)}" fill-opacity="0.88" clip-path="url(#{clip_id})"/>'
                f'<rect{cls_attr} x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
                f'rx="{rx:.2f}" ry="{rx:.2f}" fill="none" stroke="{escape(border_hex)}" '
                f'stroke-width="1.20"{dash_attr}/>'
                f"</g>",
                layer=layer,
            )
            self.add(
                f'<text class="cv-container-title" x="{x + w * 0.5:.2f}" y="{y + banner_h * 0.5 + title_px * 0.34:.2f}" '
                f'text-anchor="middle" font-family="{escape(self.fonts["title"])}" '
                f'font-size="{title_px:.2f}" font-weight="700"{it_attr} fill="{escape(t_ink)}">'
                f"{escape(title)}</text>",
                layer="labels",
            )
        else:
            # S2BNet style: dashed frame + centered floating pill sitting right on top border
            outer_stroke = self.resolve_stroke(stroke) if stroke is not None else self.theme.palette["stage_border"]
            self.add(
                f'<rect{cls_attr} x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
                f'rx="{rx:.2f}" ry="{rx:.2f}" fill="{escape(body_fill)}"{op_attr} '
                f'stroke="{escape(outer_stroke)}" stroke-width="1.20"{dash_attr}/>',
                layer=layer,
            )
            pill_w = min(w - 20.0, max(68.0, len(title) * title_px * 0.56 + 26.0))
            pill_h = max(22.0, title_px + 8.0)
            px = x + (w - pill_w) * 0.5
            py = y - pill_h * 0.5
            filt = ' filter="url(#pill-shadow)"' if shadow_tab else ""
            self.add(
                f'<g class="floating-tab">'
                f'<rect x="{px:.2f}" y="{py:.2f}" width="{pill_w:.2f}" height="{pill_h:.2f}" '
                f'rx="4.8" fill="{escape(tab_fill)}" stroke="{escape(border_hex)}" '
                f'stroke-width="1.25"{filt}/>'
                f'<text class="cv-container-title" x="{px + pill_w * 0.5:.2f}" y="{py + pill_h * 0.5 + title_px * 0.34:.2f}" '
                f'text-anchor="middle" font-family="{escape(self.fonts["title"])}" '
                f'font-size="{title_px:.2f}" font-weight="700"{it_attr} fill="{escape(t_ink)}">'
                f"{escape(title)}</text>"
                f"</g>",
                layer="labels",
            )

        return _anchor_box(x, y, w, h)

    def trapezoid_box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        direction: str = "right",
        label: str = "",
        role: str = "sky",
        shrink: float = 0.22,
        white_card: bool = False,
        hero: bool = False,
        shadow: Optional[bool] = None,
        status: Optional[str] = None,
        status_variant: str = "compact",
        stroke: Optional[str] = None,
        rx: Optional[float] = None,
        font_pt: float = 7.5,
        bold: bool = False,
        opacity: float = 1.0,
        vertical: bool = False,
        sublabel: Optional[str] = None,
        layer: str = "nodes",
        text_color: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Draw a rounded trapezoid encoder/decoder/upsample block and return anchors."""
        dir_key = direction.strip().lower()
        if dir_key not in ("right", "left", "up", "down"):
            raise ValueError(f"Invalid direction {direction!r}. Expected 'right', 'left', 'up', or 'down'.")
        shrink_val = max(0.0, min(0.45, float(shrink)))
        rx_val = self.theme.module_rx if rx is None else float(rx)

        cx = x + w * 0.5
        cy = y + h * 0.5
        if dir_key == "right":
            dy = h * shrink_val
            verts = [(x, y), (x + w, y + dy), (x + w, y + h - dy), (x, y + h)]
            anchors = {
                "x": x, "y": y, "w": w, "h": h,
                "left": (x, cy), "right": (x + w, cy),
                "top": (cx, y + dy * 0.5), "bottom": (cx, y + h - dy * 0.5),
                "center": (cx, cy),
            }
        elif dir_key == "left":
            dy = h * shrink_val
            verts = [(x, y + dy), (x + w, y), (x + w, y + h), (x, y + h - dy)]
            anchors = {
                "x": x, "y": y, "w": w, "h": h,
                "left": (x, cy), "right": (x + w, cy),
                "top": (cx, y + dy * 0.5), "bottom": (cx, y + h - dy * 0.5),
                "center": (cx, cy),
            }
        elif dir_key == "up":
            dx = w * shrink_val
            verts = [(x + dx, y), (x + w - dx, y), (x + w, y + h), (x, y + h)]
            anchors = {
                "x": x, "y": y, "w": w, "h": h,
                "left": (x + dx * 0.5, cy), "right": (x + w - dx * 0.5, cy),
                "top": (cx, y), "bottom": (cx, y + h),
                "center": (cx, cy),
            }
        else:  # "down"
            dx = w * shrink_val
            verts = [(x, y), (x + w, y), (x + w - dx, y + h), (x + dx, y + h)]
            anchors = {
                "x": x, "y": y, "w": w, "h": h,
                "left": (x + dx * 0.5, cy), "right": (x + w - dx * 0.5, cy),
                "top": (cx, y), "bottom": (cx, y + h),
                "center": (cx, cy),
            }

        fill_hex, stroke_hex, stroke_w, filter_attr = self._resolve_box_style(
            role=role, white_card=white_card, hero=hero, shadow=shadow, stroke=stroke
        )
        stroke_attr = (
            f' stroke="{escape(stroke_hex)}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"'
            if stroke_w > 0 and stroke_hex.lower() != "none"
            else ' stroke="none"'
        )
        path_d = _rounded_polygon_path(verts, rx_val)
        parts: List[str] = [
            f'<path d="{path_d}" fill="{escape(fill_hex)}"{stroke_attr}{filter_attr}/>'
        ]

        txt_svg = self._build_box_text(
            txt_cx=cx,
            txt_cy=cy,
            label=label,
            sublabel=sublabel,
            font_pt=font_pt,
            bold=bold,
            hero=hero,
            vertical=vertical,
            text_color=text_color,
        )
        if txt_svg:
            parts.append(txt_svg)

        body = f'<g class="trapezoid-box">{"".join(parts)}</g>'
        if opacity < 0.999:
            body = f'<g opacity="{opacity:.2f}">{body}</g>'
        self.add(body, layer=layer)

        self._add_status_icon(x, y, w, status=status, status_variant=status_variant, opacity=opacity)
        return anchors

    def bowtie_box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str = "",
        role: str = "peach",
        waist: float = 0.58,
        white_card: bool = False,
        hero: bool = False,
        shadow: Optional[bool] = None,
        status: Optional[str] = None,
        status_variant: str = "compact",
        stroke: Optional[str] = None,
        rx: Optional[float] = None,
        font_pt: float = 7.8,
        bold: bool = False,
        opacity: float = 1.0,
        sublabel: Optional[str] = None,
        layer: str = "nodes",
        text_color: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Draw a Diffusion U-Net hourglass/bowtie silhouette and return anchors."""
        waist_val = max(0.25, min(0.92, float(waist)))
        rx_val = self.theme.module_rx if rx is None else float(rx)
        cx = x + w * 0.5
        cy = y + h * 0.5
        dip = h * (1.0 - waist_val) * 0.5

        verts = [
            (x, y),
            (cx, y + dip),
            (x + w, y),
            (x + w, y + h),
            (cx, y + h - dip),
            (x, y + h),
        ]
        fill_hex, stroke_hex, stroke_w, filter_attr = self._resolve_box_style(
            role=role, white_card=white_card, hero=hero, shadow=shadow, stroke=stroke
        )
        stroke_attr = (
            f' stroke="{escape(stroke_hex)}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"'
            if stroke_w > 0 and stroke_hex.lower() != "none"
            else ' stroke="none"'
        )
        path_d = _rounded_polygon_path(verts, rx_val)
        parts: List[str] = [
            f'<path d="{path_d}" fill="{escape(fill_hex)}"{stroke_attr}{filter_attr}/>'
        ]

        txt_svg = self._build_box_text(
            txt_cx=cx,
            txt_cy=cy,
            label=label,
            sublabel=sublabel,
            font_pt=font_pt,
            bold=bold,
            hero=hero,
            vertical=False,
            text_color=text_color,
        )
        if txt_svg:
            parts.append(txt_svg)

        body = f'<g class="bowtie-box">{"".join(parts)}</g>'
        if opacity < 0.999:
            body = f'<g opacity="{opacity:.2f}">{body}</g>'
        self.add(body, layer=layer)

        self._add_status_icon(x, y, w, status=status, status_variant=status_variant, opacity=opacity)
        return {
            "x": x,
            "y": y,
            "w": w,
            "h": h,
            "left": (x, cy),
            "right": (x + w, cy),
            "top": (cx, y + dip),
            "bottom": (cx, y + h - dip),
            "center": (cx, cy),
        }

    def panel_box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: Optional[str] = None,
        role: str = "white",
        stroke: Optional[str] = None,
        rx: Optional[float] = None,
        dashed: bool = False,
        fill_opacity: float = 1.0,
        shadow: bool = False,
        title_pos: str = "top",
        title_pt: float = 8.0,
        layer: str = "containers",
    ) -> Dict[str, Any]:
        """Draw a container-layer backing card so internal sub-arrows stay visible on top."""
        rx_val = self.theme.module_rx if rx is None else float(rx)
        fill_hex = self.resolve_color(role)
        stroke_hex = (
            self.resolve_stroke(stroke)
            if stroke is not None
            else self.theme.strokes.get("mist", "#C4CBD4")
        )
        dash_attr = ' stroke-dasharray="5.0 3.5"' if dashed else ""
        op_attr = "" if (fill_opacity >= 0.999 or fill_hex.lower() in ("none", "transparent")) else f' fill-opacity="{fill_opacity:.2f}"'
        filt_attr = ' filter="url(#pill-shadow)"' if shadow else ""
        stroke_attr = (
            f' stroke="{escape(stroke_hex)}" stroke-width="1.05"{dash_attr}'
            if stroke_hex.lower() != "none"
            else ' stroke="none"'
        )
        cls_attr = ' class="stage-group-dashed"' if dashed else ' class="panel-box"'
        self.add(
            f'<rect{cls_attr} x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'rx="{rx_val:.2f}" ry="{rx_val:.2f}" fill="{escape(fill_hex)}"{op_attr}{stroke_attr}{filt_attr}/>',
            layer=layer,
        )
        if title:
            title_px = title_pt * 2.0
            pos = title_pos.strip().lower()
            if pos in ("top-center", "center"):
                tx, ty, anchor = x + w * 0.5, y + title_px + 2.5, "middle"
            elif pos in ("bottom", "bottom-center"):
                tx, ty, anchor = x + w * 0.5, y + h - 7.5, "middle"
            elif pos == "bottom-left":
                tx, ty, anchor = x + 11.0, y + h - 7.5, "start"
            else:
                tx, ty, anchor = x + 11.0, y + title_px + 2.5, "start"
            self.add(
                f'<text class="cv-container-title" x="{tx:.2f}" y="{ty:.2f}" text-anchor="{anchor}" '
                f'font-family="{escape(self.fonts["title"])}" font-size="{title_px:.2f}" '
                f'font-weight="600" fill="{escape(self.theme.palette["ink"])}">{escape(title)}</text>',
                layer="labels",
            )
        return _anchor_box(x, y, w, h)

    def stage_group(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: Optional[str] = None,
        repeat: Optional[str] = None,
        fill: str = "none",
        stroke: Optional[str] = None,
        dashed: bool = True,
        rx: float = 3.5,
        title_pos: str = "top",
        title_pt: float = 8.0,
        fill_opacity: float = 0.65,
        repeat_style: str = "inline_crimson",
        repeat_pos: str = "auto",
        layer: str = "containers",
    ) -> Dict[str, Any]:
        """Draw an academic dashed/solid stage enclosure with optional title and ×N repeat marker."""
        fill_hex = self.resolve_color(fill)
        stroke_hex = (
            self.resolve_stroke(stroke)
            if stroke is not None
            else self.theme.palette.get("stage_border", "#525B66")
        )
        dash_attr = ' stroke-dasharray="5.0 3.5"' if dashed else ""
        fill_op_attr = "" if fill_hex.lower() in ("none", "transparent") else f' fill-opacity="{fill_opacity:.2f}"'
        cls_attr = ' class="stage-group-dashed"' if dashed else ' class="stage-group"'
        self.add(
            f'<rect{cls_attr} x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'rx="{rx:.2f}" ry="{rx:.2f}" fill="{escape(fill_hex)}"{fill_op_attr} '
            f'stroke="{escape(stroke_hex)}" stroke-width="1.05"{dash_attr}/>',
            layer=layer,
        )

        title_px = title_pt * 2.0
        pos = title_pos.strip().lower()
        title_right_edge = x
        if title:
            est_title_w = len(title) * title_px * 0.56
            if pos in ("top-center", "center"):
                tx, ty, anchor = x + w * 0.5, y + title_px + 2.5, "middle"
                title_right_edge = tx + est_title_w * 0.5
            elif pos in ("bottom", "bottom-center"):
                tx, ty, anchor = x + w * 0.5, y + h - 7.5, "middle"
            elif pos == "bottom-left":
                tx, ty, anchor = x + 11.0, y + h - 7.5, "start"
            else:
                tx, ty, anchor = x + 11.0, y + title_px + 2.5, "start"
                title_right_edge = tx + est_title_w

            self.add(
                f'<text class="cv-container-title" x="{tx:.2f}" y="{ty:.2f}" text-anchor="{anchor}" '
                f'font-family="{escape(self.fonts["title"])}" font-size="{title_px:.2f}" '
                f'font-weight="600" fill="{escape(self.theme.palette["ink"])}">{escape(title)}</text>',
                layer="labels",
            )

        if repeat:
            rstyle = repeat_style.strip().lower()
            if rstyle not in ("inline_crimson", "pill"):
                raise ValueError(f"Invalid repeat_style {repeat_style!r}. Expected 'inline_crimson' or 'pill'.")
            rpos = repeat_pos.strip().lower()
            if rpos not in ("auto", "top-right", "bottom-right"):
                raise ValueError(f"Invalid repeat_pos {repeat_pos!r}. Expected 'auto', 'top-right', or 'bottom-right'.")

            rep_pt = 7.2 if rstyle == "inline_crimson" else 6.8
            rep_px = rep_pt * 2.0
            rep_w = max(24.0, len(repeat) * rep_px * 0.62 + (4.0 if rstyle == "inline_crimson" else 12.0))
            rep_h = rep_px + (2.0 if rstyle == "inline_crimson" else 6.0)

            if rpos == "auto":
                top_collision = bool(title) and pos in ("top", "top-center", "center") and (
                    title_right_edge + 12.0 > x + w - rep_w - 8.0
                )
                eff_rpos = "bottom-right" if top_collision else "top-right"
            else:
                eff_rpos = rpos

            if rstyle == "inline_crimson":
                crimson = self.theme.palette.get("crimson", self.theme.palette.get("accent2", "#B83B3A"))
                rx_tx = x + w - 8.0
                ry_ty = (y + h - 7.5) if eff_rpos == "bottom-right" else (y + rep_px + 2.5)
                self.add(
                    f'<text class="stage-repeat" x="{rx_tx:.2f}" y="{ry_ty:.2f}" text-anchor="end" '
                    f'font-family="{escape(self.fonts["math"])}" font-size="{rep_px:.2f}" '
                    f'font-weight="700" font-style="italic" fill="{escape(crimson)}">{escape(repeat)}</text>',
                    layer="labels",
                )
            else:
                px = x + w - rep_w - 8.0
                py = (y + h - rep_h - 6.0) if eff_rpos == "bottom-right" else (y + 6.0)
                badge_rx = min(self.theme.module_rx, rep_h * 0.35)
                badge_fill = self.theme.palette.get("sky", "#DCEAF7")
                badge_stroke = self.theme.strokes.get("sky", "#7EA3C9")
                self.add(
                    f'<g class="stage-repeat">'
                    f'<rect x="{px:.2f}" y="{py:.2f}" width="{rep_w:.2f}" height="{rep_h:.2f}" '
                    f'rx="{badge_rx:.2f}" fill="{escape(badge_fill)}" '
                    f'stroke="{escape(badge_stroke)}" stroke-width="0.95"/>'
                    f'<text x="{px + rep_w * 0.5:.2f}" y="{py + rep_h * 0.5 + rep_px * 0.34:.2f}" '
                    f'text-anchor="middle" font-family="{escape(self.fonts["ui"])}" '
                    f'font-size="{rep_px:.2f}" font-weight="600" '
                    f'fill="{escape(self.theme.palette["ink"])}">{escape(repeat)}</text>'
                    f"</g>",
                    layer="labels",
                )

        return _anchor_box(x, y, w, h)

    def _build_arrow_path(
        self,
        pts: Sequence[Tuple[float, float]],
        curved: bool,
        corner_r: float,
    ) -> Tuple[str, Tuple[float, float]]:
        n = len(pts)
        if n == 2:
            (x0, y0), (x1, y1) = pts[0], pts[1]
            if not curved:
                d = f"M {x0:.2f} {y0:.2f} L {x1:.2f} {y1:.2f}"
                mid = ((x0 + x1) * 0.5, (y0 + y1) * 0.5)
                return d, mid
            dx = x1 - x0
            dy = y1 - y0
            if abs(dx) >= abs(dy):
                c1x, c1y = x0 + dx * 0.48, y0
                c2x, c2y = x1 - dx * 0.48, y1
            else:
                c1x, c1y = x0, y0 + dy * 0.48
                c2x, c2y = x1, y1 - dy * 0.48
            d = f"M {x0:.2f} {y0:.2f} C {c1x:.2f} {c1y:.2f}, {c2x:.2f} {c2y:.2f}, {x1:.2f} {y1:.2f}"
            mx = 0.125 * x0 + 0.375 * c1x + 0.375 * c2x + 0.125 * x1
            my = 0.125 * y0 + 0.375 * c1y + 0.375 * c2y + 0.125 * y1
            return d, (mx, my)

        seg_lens: List[float] = []
        total_len = 0.0
        for i in range(n - 1):
            dl = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
            seg_lens.append(dl)
            total_len += dl
        mid = pts[n // 2]
        if total_len > 1e-6:
            target = total_len * 0.5
            acc = 0.0
            for i, dl in enumerate(seg_lens):
                if acc + dl >= target and dl > 1e-6:
                    t = (target - acc) / dl
                    mid = (
                        pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t,
                        pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t,
                    )
                    break
                acc += dl

        if curved:
            cmds = [f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"]
            for i in range(n - 1):
                p0 = pts[max(0, i - 1)]
                p1 = pts[i]
                p2 = pts[i + 1]
                p3 = pts[min(n - 1, i + 2)]
                c1x = p1[0] + (p2[0] - p0[0]) / 6.0
                c1y = p1[1] + (p2[1] - p0[1]) / 6.0
                c2x = p2[0] - (p3[0] - p1[0]) / 6.0
                c2y = p2[1] - (p3[1] - p1[1]) / 6.0
                cmds.append(
                    f"C {c1x:.2f} {c1y:.2f}, {c2x:.2f} {c2y:.2f}, {p2[0]:.2f} {p2[1]:.2f}"
                )
            return " ".join(cmds), mid

        cmds = [f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"]
        for i in range(1, n - 1):
            p_prev = pts[i - 1]
            p_curr = pts[i]
            p_next = pts[i + 1]
            vx_in, vy_in = p_curr[0] - p_prev[0], p_curr[1] - p_prev[1]
            vx_out, vy_out = p_next[0] - p_curr[0], p_next[1] - p_curr[1]
            len_in = math.hypot(vx_in, vy_in)
            len_out = math.hypot(vx_out, vy_out)
            r = min(corner_r, len_in * 0.45, len_out * 0.45)
            if r > 0.5 and len_in > 1e-6 and len_out > 1e-6:
                ux_in, uy_in = vx_in / len_in, vy_in / len_in
                ux_out, uy_out = vx_out / len_out, vy_out / len_out
                ax, ay = p_curr[0] - ux_in * r, p_curr[1] - uy_in * r
                bx, by = p_curr[0] + ux_out * r, p_curr[1] + uy_out * r
                cmds.append(f"L {ax:.2f} {ay:.2f}")
                cmds.append(f"Q {p_curr[0]:.2f} {p_curr[1]:.2f} {bx:.2f} {by:.2f}")
            else:
                cmds.append(f"L {p_curr[0]:.2f} {p_curr[1]:.2f}")
        cmds.append(f"L {pts[-1][0]:.2f} {pts[-1][1]:.2f}")
        return " ".join(cmds), mid

    def arrow(
        self,
        points: Sequence[Tuple[float, float]],
        color: Optional[str] = None,
        stroke_width: Optional[float] = None,
        dashed: Optional[bool] = None,
        dash: Optional[str] = None,
        head: bool = True,
        start_head: bool = False,
        curved: bool = False,
        corner_r: float = 0.0,
        label: Optional[str] = None,
        label_offset: Tuple[float, float] = (0.0, -7.0),
        label_pt: float = 6.8,
        math_label: bool = False,
        style: str = "flow",
        layer: str = "connectors",
    ) -> None:
        """Draw a styled straight, crisp orthogonal, or cubic-Bezier connector arrow."""
        if len(points) < 2:
            raise ValueError("arrow() requires at least 2 points.")

        style_key = style.strip().lower()
        if style_key not in _ARROW_STYLES:
            valid = ", ".join(_ARROW_STYLES.keys())
            raise ValueError(f"Unknown arrow style {style!r}. Valid styles: {valid}")
        preset = _ARROW_STYLES[style_key]

        eff_color = preset["color"] if color is None else color
        eff_sw = float(preset["stroke_width"] if stroke_width is None else stroke_width)
        eff_dashed = bool(preset["dashed"] if dashed is None else dashed)
        eff_dash = preset["dash"] if dash is None else dash

        line_hex = self._resolve_line_color(eff_color)
        marker_sz = 8.8 if eff_sw >= 2.8 else _DEFAULT_MARKER_SIZE
        marker_id = self._ensure_marker(line_hex, marker_size=marker_sz) if (head or start_head) else None
        d, (mx, my) = self._build_arrow_path(points, curved=curved, corner_r=corner_r)

        sharp_ortho = (not curved) and float(corner_r) <= 0.2
        attrs = [
            f'd="{d}"',
            'fill="none"',
            f'stroke="{escape(line_hex)}"',
            f'stroke-width="{eff_sw:.2f}"',
            f'stroke-linecap="{"butt" if sharp_ortho else "round"}"',
            f'stroke-linejoin="{"miter" if sharp_ortho else "round"}"',
        ]
        if eff_dashed:
            attrs.append(f'stroke-dasharray="{escape(eff_dash)}"')
        if head and marker_id:
            attrs.append(f'marker-end="url(#{marker_id})"')
        if start_head and marker_id:
            attrs.append(f'marker-start="url(#{marker_id})"')

        self.add(f'<path {" ".join(attrs)}/>', layer=layer)

        if label:
            lx = mx + label_offset[0]
            ly = my + label_offset[1]
            lbl_color = "muted" if (style_key == "skip_thick" and color is None) else eff_color
            if math_label:
                self.math_label(lx, ly, label, font_pt=label_pt, color=lbl_color, halo=True, layer="labels")
            else:
                self.label(lx, ly, label, font_pt=label_pt, color=lbl_color, halo=True, layer="labels")

    def junction_dot(
        self,
        cx: float,
        cy: float,
        r: float = 2.6,
        color: str = "ink",
        layer: str = "connectors",
    ) -> Dict[str, Any]:
        """Draw a crisp solid T-junction branch dot on connector splits."""
        fill_hex = self._resolve_line_color(color)
        self.add(
            f'<circle class="junction-dot" cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{escape(fill_hex)}"/>',
            layer=layer,
        )
        box = _anchor_box(cx - r, cy - r, r * 2.0, r * 2.0)
        box["r"] = r
        return box

    def op_node(
        self,
        cx: float,
        cy: float,
        symbol: str = "+",
        r: float = 9.5,
        color: str = "ink",
        fill: str = "#FFFFFF",
        stroke_width: float = 1.25,
        layer: str = "nodes",
    ) -> Dict[str, Any]:
        """Draw a crisp circular math/fusion operator node (⊕, ⊖, ⊗, ⊙, ©)."""
        stroke_hex = self._resolve_line_color(color)
        fill_hex = self.resolve_color(fill)
        parts = [
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" '
            f'fill="{escape(fill_hex)}" stroke="{escape(stroke_hex)}" '
            f'stroke-width="{stroke_width:.2f}"/>'
        ]

        sym = symbol.strip()
        arm = r * 0.48
        if sym in ("+", "add", "⊕"):
            parts.append(
                f'<line x1="{cx - arm:.2f}" y1="{cy:.2f}" x2="{cx + arm:.2f}" y2="{cy:.2f}" '
                f'stroke="{escape(stroke_hex)}" stroke-width="{stroke_width:.2f}" stroke-linecap="round"/>'
                f'<line x1="{cx:.2f}" y1="{cy - arm:.2f}" x2="{cx:.2f}" y2="{cy + arm:.2f}" '
                f'stroke="{escape(stroke_hex)}" stroke-width="{stroke_width:.2f}" stroke-linecap="round"/>'
            )
        elif sym in ("-", "−", "sub", "minus", "⊖"):
            parts.append(
                f'<line x1="{cx - arm:.2f}" y1="{cy:.2f}" x2="{cx + arm:.2f}" y2="{cy:.2f}" '
                f'stroke="{escape(stroke_hex)}" stroke-width="{stroke_width:.2f}" stroke-linecap="round"/>'
            )
        elif sym in ("*", "x", "×", "mul", "⊗"):
            d = arm * 0.78
            parts.append(
                f'<line x1="{cx - d:.2f}" y1="{cy - d:.2f}" x2="{cx + d:.2f}" y2="{cy + d:.2f}" '
                f'stroke="{escape(stroke_hex)}" stroke-width="{stroke_width:.2f}" stroke-linecap="round"/>'
                f'<line x1="{cx + d:.2f}" y1="{cy - d:.2f}" x2="{cx - d:.2f}" y2="{cy + d:.2f}" '
                f'stroke="{escape(stroke_hex)}" stroke-width="{stroke_width:.2f}" stroke-linecap="round"/>'
            )
        elif sym in (".", "dot", "⊙"):
            parts.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{max(2.0, r * 0.28):.2f}" fill="{escape(stroke_hex)}"/>')
        else:
            glyph = "C" if sym.lower() in ("c", "concat", "©") else sym
            font_px = max(12.0, r * 1.25)
            parts.append(
                f'<text x="{cx:.2f}" y="{cy + font_px * 0.35:.2f}" text-anchor="middle" '
                f'font-family="{escape(self.fonts["ui"])}" font-size="{font_px:.2f}" '
                f'font-weight="600" fill="{escape(stroke_hex)}">{escape(glyph)}</text>'
            )

        self.add(f'<g class="op-node">{"".join(parts)}</g>', layer=layer)
        box = _anchor_box(cx - r, cy - r, r * 2.0, r * 2.0)
        box["r"] = r
        return box

    def dash_dot_divider(
        self,
        x1: float,
        y: float,
        x2: float,
        color: str = "muted",
        stroke_width: float = 1.1,
        layer: str = "containers",
    ) -> None:
        """Draw a horizontal dash-dot section divider separating pipeline and zoom-ins."""
        stroke_hex = self._resolve_line_color(color)
        self.add(
            f'<line x1="{x1:.2f}" y1="{y:.2f}" x2="{x2:.2f}" y2="{y:.2f}" '
            f'stroke="{escape(stroke_hex)}" stroke-width="{stroke_width:.2f}" '
            f'stroke-dasharray="8 4 2 4" stroke-linecap="round"/>',
            layer=layer,
        )

    def _render_legend_symbol(
        self,
        key: str,
        cursor_x: float,
        cy: float,
        icon_size: float,
        var_key: str = "swatch",
    ) -> Tuple[str, float]:
        """Render one legend symbol (operator circle, arrow line, state icon, or color swatch)."""
        op_keys = {
            "+", "-", "−", "*", "x", "×", ".", "c",
            "add", "sub", "minus", "mul", "dot", "concat",
            "⊕", "⊖", "⊗", "⊙", "©",
        }
        arrow_keys = {"arrow", "flow", "dashed_arrow", "skip"}
        ink_hex = self.theme.palette["ink"]
        raw_k = key.strip()
        low_k = raw_k.lower()
        norm_key = _STATUS_TO_ICON.get(low_k, low_k)
        iy = cy - icon_size * 0.5
        frags: List[str] = []

        if low_k in op_keys and var_key != "badge":
            r_op = icon_size * 0.45
            ocx = cursor_x + r_op + 0.5
            arm = r_op * 0.50
            frags.append(
                f'<circle cx="{ocx:.2f}" cy="{cy:.2f}" r="{r_op:.2f}" '
                f'fill="#FFFFFF" stroke="{escape(ink_hex)}" stroke-width="1.10"/>'
            )
            if low_k in ("+", "add", "⊕"):
                frags.append(
                    f'<line x1="{ocx - arm:.2f}" y1="{cy:.2f}" x2="{ocx + arm:.2f}" y2="{cy:.2f}" '
                    f'stroke="{escape(ink_hex)}" stroke-width="1.10" stroke-linecap="round"/>'
                    f'<line x1="{ocx:.2f}" y1="{cy - arm:.2f}" x2="{ocx:.2f}" y2="{cy + arm:.2f}" '
                    f'stroke="{escape(ink_hex)}" stroke-width="1.10" stroke-linecap="round"/>'
                )
            elif low_k in ("-", "−", "sub", "minus", "⊖"):
                frags.append(
                    f'<line x1="{ocx - arm:.2f}" y1="{cy:.2f}" x2="{ocx + arm:.2f}" y2="{cy:.2f}" '
                    f'stroke="{escape(ink_hex)}" stroke-width="1.10" stroke-linecap="round"/>'
                )
            elif low_k in ("*", "x", "×", "mul", "⊗"):
                d = arm * 0.78
                frags.append(
                    f'<line x1="{ocx - d:.2f}" y1="{cy - d:.2f}" x2="{ocx + d:.2f}" y2="{cy + d:.2f}" '
                    f'stroke="{escape(ink_hex)}" stroke-width="1.10" stroke-linecap="round"/>'
                    f'<line x1="{ocx + d:.2f}" y1="{cy - d:.2f}" x2="{ocx - d:.2f}" y2="{cy + d:.2f}" '
                    f'stroke="{escape(ink_hex)}" stroke-width="1.10" stroke-linecap="round"/>'
                )
            elif low_k in (".", "dot", "⊙"):
                frags.append(
                    f'<circle cx="{ocx:.2f}" cy="{cy:.2f}" r="{max(1.8, r_op * 0.30):.2f}" fill="{escape(ink_hex)}"/>'
                )
            else:
                frags.append(
                    f'<text x="{ocx:.2f}" y="{cy + 4.0:.2f}" text-anchor="middle" '
                    f'font-family="{escape(self.fonts["ui"])}" font-size="12.0" '
                    f'font-weight="600" fill="{escape(ink_hex)}">C</text>'
                )
            return "".join(frags), icon_size

        if low_k in arrow_keys:
            aw = icon_size + 4.0
            dash_attr = ' stroke-dasharray="3.5 2.5"' if ("dash" in low_k or low_k == "skip") else ""
            mk = self._ensure_marker(ink_hex, marker_size=_DEFAULT_MARKER_SIZE)
            frags.append(
                f'<line x1="{cursor_x:.2f}" y1="{cy:.2f}" x2="{cursor_x + aw - 1.5:.2f}" y2="{cy:.2f}" '
                f'stroke="{escape(ink_hex)}" stroke-width="1.08"{dash_attr} marker-end="url(#{mk})"/>'
            )
            return "".join(frags), aw

        if norm_key in ICON_NAMES:
            icon_var = "badge" if var_key == "badge" else "outline"
            frags.append(render_icon(norm_key, cursor_x, iy, size=icon_size, variant=icon_var))
            return "".join(frags), icon_size

        sw_fill = self.resolve_color(key)
        if self.theme.module_stroke_mode == "ink":
            sw_stroke = ink_hex
        elif self.theme.module_stroke_mode != "none":
            sw_stroke = self.resolve_stroke(key)
        else:
            sw_stroke = "none"
        sw_attr = f' stroke="{escape(sw_stroke)}" stroke-width="0.9"' if sw_stroke != "none" else ' stroke="none"'
        sw_w = icon_size + 3.0
        frags.append(
            f'<rect x="{cursor_x:.2f}" y="{iy + 2.0:.2f}" '
            f'width="{sw_w:.2f}" height="{icon_size - 4.0:.2f}" '
            f'rx="2.5" fill="{escape(sw_fill)}"{sw_attr}/>'
        )
        return "".join(frags), sw_w

    def legend_bar(
        self,
        x: float = 0.0,
        y: float = 0.0,
        items: Sequence[Tuple[str, str]] = (),
        gap: float = 16.0,
        font_pt: float = 7.0,
        icon_size: float = 15.0,
        variant: str = "swatch",
        bg: Optional[str] = "none",
        stroke: Optional[str] = "mist",
        padding_x: float = 10.0,
        padding_y: float = 5.0,
        align: str = "left",
        center_x: Optional[float] = None,
        max_width: Optional[float] = None,
        layer: str = "labels",
    ) -> Dict[str, Any]:
        """Draw a horizontal legend strip (prefer ``c.legend_card(...)`` in corner pockets for Fig. 2)."""
        align_key = align.strip().lower()
        if align_key not in ("left", "center"):
            raise ValueError(f"Invalid align {align!r}. Expected 'left' or 'center'.")
        var_key = variant.strip().lower()
        if var_key not in ("swatch", "outline", "badge"):
            raise ValueError(f"Invalid variant {variant!r}. Expected 'swatch', 'outline', or 'badge'.")
        if not items:
            origin_x = center_x if center_x is not None else x
            return _anchor_box(origin_x, y, 0.0, 0.0)

        font_px = font_pt * 2.0
        row_h = max(icon_size, font_px)
        row_gap = 6.0

        op_keys = {
            "+", "-", "−", "*", "x", "×", ".", "c",
            "add", "sub", "minus", "mul", "dot", "concat",
            "⊕", "⊖", "⊗", "⊙", "©",
        }
        char_factor = 0.48 if "times" in self.fonts["ui"].lower() or "stix" in self.fonts["ui"].lower() else 0.54
        item_widths: List[float] = []
        for raw_k, text in items:
            nk = raw_k.strip().lower()
            sym_w = icon_size if (nk in op_keys or nk in ICON_NAMES or nk in _STATUS_TO_ICON) else (icon_size + 3.0)
            item_widths.append(sym_w + 5.0 + len(text) * font_px * char_factor)

        avail_w = float(max_width) if max_width is not None else max(120.0, self.w - 16.0)
        inner_avail = max(80.0, avail_w - padding_x * 2.0)
        min_gap = 8.0
        n_items = len(items)
        raw_inner = sum(item_widths) + float(gap) * max(0, n_items - 1)
        min_inner = sum(item_widths) + min_gap * max(0, n_items - 1)

        if raw_inner <= inner_avail:
            eff_gap = float(gap)
            rows: List[List[int]] = [list(range(n_items))]
        elif min_inner <= inner_avail and n_items > 1:
            eff_gap = max(min_gap, (inner_avail - sum(item_widths)) / (n_items - 1))
            rows = [list(range(n_items))]
        else:
            eff_gap = min(float(gap), 12.0)
            greedy_rows: List[List[int]] = []
            cur_row: List[int] = []
            cur_w = 0.0
            for idx, iw in enumerate(item_widths):
                add_w = iw if not cur_row else (eff_gap + iw)
                if cur_row and cur_w + add_w > inner_avail:
                    greedy_rows.append(cur_row)
                    cur_row = [idx]
                    cur_w = iw
                else:
                    cur_row.append(idx)
                    cur_w += add_w
            if cur_row:
                greedy_rows.append(cur_row)
            rows = greedy_rows
            if len(greedy_rows) == 2:
                mid = (n_items + 1) // 2
                r1, r2 = list(range(0, mid)), list(range(mid, n_items))
                w1 = sum(item_widths[i] for i in r1) + eff_gap * max(0, len(r1) - 1)
                w2 = sum(item_widths[i] for i in r2) + eff_gap * max(0, len(r2) - 1)
                if w1 <= inner_avail and w2 <= inner_avail:
                    rows = [r1, r2]

        row_widths = [
            sum(item_widths[i] for i in row) + eff_gap * max(0, len(row) - 1)
            for row in rows
        ]
        total_w = padding_x * 2.0 + (max(row_widths) if row_widths else 0.0)
        bar_h = padding_y * 2.0 + len(rows) * row_h + max(0, len(rows) - 1) * row_gap

        if center_x is not None:
            left_x = float(center_x) - total_w * 0.5
        elif align_key == "center":
            left_x = float(x) - total_w * 0.5
        else:
            left_x = float(x)

        if left_x < 6.0:
            left_x = 6.0
        if left_x + total_w > self.w - 6.0:
            left_x = max(6.0, self.w - total_w - 6.0)

        if bg and bg.lower() not in ("none", "transparent"):
            bg_hex = self.resolve_color(bg)
            st_hex = self.resolve_stroke(stroke) if stroke else self.theme.strokes.get("mist", "#C4CBD4")
            bar_rx = min(self.theme.module_rx, bar_h * 0.30)
            self.add(
                f'<rect x="{left_x:.2f}" y="{y:.2f}" width="{total_w:.2f}" height="{bar_h:.2f}" '
                f'rx="{bar_rx:.2f}" fill="{escape(bg_hex)}" '
                f'stroke="{escape(st_hex)}" stroke-width="0.90"/>',
                layer="containers",
            )

        ink_hex = self.theme.palette["ink"]
        parts: List[str] = []

        for r_idx, (row, row_w) in enumerate(zip(rows, row_widths)):
            cy = y + padding_y + r_idx * (row_h + row_gap) + row_h * 0.5
            cursor_x = (
                left_x + padding_x
                if len(rows) == 1
                else left_x + (total_w - row_w) * 0.5
            )
            for item_idx in row:
                key, text = items[item_idx]
                iw = item_widths[item_idx]
                sym_frag, sym_w = self._render_legend_symbol(key, cursor_x, cy, icon_size, var_key=var_key)
                parts.append(sym_frag)

                tx = cursor_x + sym_w + 5.5
                ty = cy + font_px * 0.34
                parts.append(
                    f'<text x="{tx:.2f}" y="{ty:.2f}" text-anchor="start" '
                    f'font-family="{escape(self.fonts["ui"])}" font-size="{font_px:.2f}" '
                    f'font-weight="400" fill="{escape(ink_hex)}">{escape(text)}</text>'
                )
                cursor_x += iw + eff_gap

        self.add(f'<g class="legend-bar">{"".join(parts)}</g>', layer=layer)
        return _anchor_box(left_x, y, total_w, bar_h)

    def legend_card(
        self,
        x: float,
        y: float,
        w: Optional[float] = None,
        items: Sequence[Tuple[str, str]] = (),
        cols: int = 3,
        font_pt: float = 6.7,
        icon_size: float = 13.0,
        bg: Optional[str] = "#FFFFFF",
        fill_opacity: float = 0.92,
        stroke: Optional[str] = "stage_border",
        dashed: bool = True,
        rx: float = 4.5,
        padding_x: float = 9.0,
        padding_y: float = 6.5,
        row_gap: float = 5.5,
        col_gap: float = 9.0,
        title: Optional[str] = None,
        layer: str = "labels",
    ) -> Dict[str, Any]:
        """Draw a compact multi-column dashed corner legend box (Pan-Mamba / FDMamba pocket style)."""
        if not items:
            return _anchor_box(x, y, float(w or 0.0), 0.0)

        n_cols = max(1, min(int(cols), len(items)))
        n_rows = int(math.ceil(len(items) / float(n_cols)))
        font_px = max(12.0, font_pt * 2.0)
        row_h = max(icon_size, font_px)
        char_factor = 0.47 if "times" in self.fonts["ui"].lower() or "stix" in self.fonts["ui"].lower() else 0.53

        col_widths: List[float] = [0.0] * n_cols
        for idx, (raw_k, text) in enumerate(items):
            c_idx = idx % n_cols
            sym_est = icon_size + 4.0
            est_w = sym_est + 4.5 + len(text) * font_px * char_factor
            if est_w > col_widths[c_idx]:
                col_widths[c_idx] = est_w

        natural_w = padding_x * 2.0 + sum(col_widths) + col_gap * max(0, n_cols - 1)
        if w is not None and float(w) > natural_w:
            extra = (float(w) - natural_w) / float(n_cols)
            col_widths = [cw + extra for cw in col_widths]
            total_w = float(w)
        else:
            total_w = natural_w

        title_h = (font_px + 4.0) if title else 0.0
        total_h = padding_y * 2.0 + title_h + n_rows * row_h + max(0, n_rows - 1) * row_gap

        left_x = max(4.0, min(float(x), self.w - total_w - 4.0))
        top_y = max(4.0, min(float(y), self.h - total_h - 4.0))

        if bg and bg.lower() not in ("none", "transparent"):
            bg_hex = self.resolve_color(bg)
            op_attr = "" if fill_opacity >= 0.999 else f' fill-opacity="{fill_opacity:.2f}"'
        else:
            bg_hex = "none"
            op_attr = ""
        st_hex = self.resolve_stroke(stroke) if stroke else self.theme.palette.get("stage_border", "#525B66")
        dash_attr = ' stroke-dasharray="4.2 3.0"' if dashed else ""
        self.add(
            f'<rect class="legend-card-frame" x="{left_x:.2f}" y="{top_y:.2f}" '
            f'width="{total_w:.2f}" height="{total_h:.2f}" rx="{rx:.2f}" '
            f'fill="{escape(bg_hex)}"{op_attr} stroke="{escape(st_hex)}" stroke-width="0.95"{dash_attr}/>',
            layer="containers",
        )

        ink_hex = self.theme.palette["ink"]
        parts: List[str] = []
        if title:
            parts.append(
                f'<text x="{left_x + padding_x:.2f}" y="{top_y + padding_y + font_px * 0.80:.2f}" '
                f'text-anchor="start" font-family="{escape(self.fonts["title"])}" '
                f'font-size="{font_px:.2f}" font-weight="600" fill="{escape(ink_hex)}">{escape(title)}</text>'
            )

        col_offsets: List[float] = []
        acc_x = left_x + padding_x
        for cw in col_widths:
            col_offsets.append(acc_x)
            acc_x += cw + col_gap

        for idx, (key, text) in enumerate(items):
            r_idx = idx // n_cols
            c_idx = idx % n_cols
            cx_start = col_offsets[c_idx]
            cy = top_y + padding_y + title_h + r_idx * (row_h + row_gap) + row_h * 0.5
            sym_frag, sym_w = self._render_legend_symbol(key, cx_start, cy, icon_size, var_key="swatch")
            parts.append(sym_frag)
            tx = cx_start + sym_w + 4.5
            ty = cy + font_px * 0.34
            parts.append(
                f'<text x="{tx:.2f}" y="{ty:.2f}" text-anchor="start" '
                f'font-family="{escape(self.fonts["ui"])}" font-size="{font_px:.2f}" '
                f'font-weight="400" fill="{escape(ink_hex)}">{escape(text)}</text>'
            )

        self.add(f'<g class="legend-card">{"".join(parts)}</g>', layer=layer)
        return _anchor_box(left_x, top_y, total_w, total_h)

    def label(
        self,
        x: float,
        y: float,
        text: str,
        font_pt: float = 7.8,
        color: str = "ink",
        anchor: str = "middle",
        bold: bool = False,
        italic: bool = False,
        font_family: Optional[str] = None,
        halo: bool = False,
        rotate: Optional[float] = None,
        line_height: float = 1.22,
        layer: str = "labels",
    ) -> None:
        """Render a single- or multi-line crisp academic label."""
        font_px = font_pt * 2.0
        fill_hex = self._resolve_line_color(color)
        fam = font_family if font_family is not None else self.fonts["ui"]
        weight = "600" if bold else "400"
        style_attr = ' font-style="italic"' if italic else ""
        halo_attr = (
            ' stroke="#FFFFFF" stroke-width="3.6" stroke-linejoin="round" paint-order="stroke"'
            if halo
            else ""
        )
        lines = text.split("\n")
        step = font_px * line_height
        parts: List[str] = []
        for idx, line in enumerate(lines):
            ly = y + idx * step
            parts.append(
                f'<text x="{x:.2f}" y="{ly:.2f}" text-anchor="{escape(anchor)}" '
                f'font-family="{escape(fam)}" font-size="{font_px:.2f}" '
                f'font-weight="{weight}"{style_attr} fill="{escape(fill_hex)}"{halo_attr}>'
                f"{escape(line)}</text>"
            )
        frag = "".join(parts)
        if rotate is not None:
            frag = f'<g transform="rotate({rotate:.2f} {x:.2f} {y:.2f})">{frag}</g>'
        self.add(frag, layer=layer)

    def math_label(
        self,
        x: float,
        y: float,
        expr: str,
        font_pt: float = 7.5,
        color: str = "ink",
        anchor: str = "middle",
        italic: bool = True,
        bold: bool = False,
        halo: bool = False,
        layer: str = "labels",
    ) -> None:
        """Render a math/tensor label supporting ``_{sub}``, ``^{sup}``, ``\\hat{x}``, ``\\bar{A}``, ``\\frac{a}{b}``."""
        font_px = font_pt * 2.0
        sub_px = max(12.0, round(font_px * 0.78, 2))
        fill_hex = self._resolve_line_color(color)
        fam = self.fonts["math"]
        weight = "600" if bold else "400"
        style_attr = ' font-style="italic"' if italic else ""
        halo_attr = (
            ' stroke="#FFFFFF" stroke-width="3.6" stroke-linejoin="round" paint-order="stroke"'
            if halo
            else ""
        )

        clean_expr = _replace_math_macros(expr)
        tokens = _tokenize_math_scripts(clean_expr)
        spans: List[str] = []
        current_shift = 0.0

        for kind, content in tokens:
            if not content:
                continue
            if kind in ("sub", "sup"):
                is_sub = kind == "sub"
                target_shift = round(font_px * 0.24, 2) if is_sub else round(-font_px * 0.28, 2)
                delta = target_shift - current_shift
                current_shift = target_shift
                spans.append(
                    f'<tspan font-size="{sub_px:.2f}" font-style="normal" dy="{delta:.2f}">'
                    f"{escape(content)}</tspan>"
                )
            else:
                if abs(current_shift) > 1e-6:
                    delta = -current_shift
                    current_shift = 0.0
                    spans.append(f'<tspan dy="{delta:.2f}">{escape(content)}</tspan>')
                else:
                    spans.append(escape(content))

        self.add(
            f'<text class="cv-math-label" x="{x:.2f}" y="{y:.2f}" text-anchor="{escape(anchor)}" '
            f'font-family="{escape(fam)}" font-size="{font_px:.2f}" '
            f'font-weight="{weight}"{style_attr} fill="{escape(fill_hex)}"{halo_attr}>'
            f'{"".join(spans)}</text>',
            layer=layer,
        )

    # ------------------------------------------------------------------
    # Composable Layout, Sizing & Orthogonal Routing Helpers
    # ------------------------------------------------------------------
    def estimate_text_width(self, text: str, font_pt: float = 7.5) -> float:
        """Estimate single-line (or widest multiline) text span in SVG units (2 SVG units = 1 pt)."""
        if not text:
            return 0.0
        font_px = float(font_pt) * 2.0
        is_serif = "times" in self.fonts["ui"].lower() or "stix" in self.fonts["ui"].lower()
        base_scale = 0.48 if is_serif else 0.54
        narrow_chars = frozenset("iljtfrI1|.,:;!' ")
        wide_chars = frozenset("MWQG@#%&×⊕⊗")
        max_w = 0.0
        for line in text.split("\n"):
            units = 0.0
            for ch in line:
                if ch in narrow_chars:
                    units += 0.56
                elif ch in wide_chars or ch.isupper():
                    units += 1.24
                else:
                    units += 0.96
            max_w = max(max_w, units * font_px * base_scale)
        return round(max_w, 2)

    def row(
        self,
        x: float,
        widths: Sequence[float],
        gap: float = 14.0,
        total_w: Optional[float] = None,
    ) -> List[float]:
        """Compute left x-coordinates for horizontally arranged items (optionally spanning ``total_w``)."""
        n = len(widths)
        if n == 0:
            return []
        if total_w is not None and n > 1:
            eff_gap = (float(total_w) - sum(float(w) for w in widths)) / float(n - 1)
        else:
            eff_gap = float(gap)
        xs: List[float] = []
        cur = float(x)
        for w in widths:
            xs.append(round(cur, 2))
            cur += float(w) + eff_gap
        return xs

    def col(
        self,
        y: float,
        heights: Sequence[float],
        gap: float = 12.0,
        total_h: Optional[float] = None,
    ) -> List[float]:
        """Compute top y-coordinates for vertically stacked items (optionally spanning ``total_h``)."""
        n = len(heights)
        if n == 0:
            return []
        if total_h is not None and n > 1:
            eff_gap = (float(total_h) - sum(float(h) for h in heights)) / float(n - 1)
        else:
            eff_gap = float(gap)
        ys: List[float] = []
        cur = float(y)
        for h in heights:
            ys.append(round(cur, 2))
            cur += float(h) + eff_gap
        return ys

    def ortho_connect(
        self,
        start: Tuple[float, float],
        end: Tuple[float, float],
        via: str = "auto",
        mid: Optional[float] = None,
        **arrow_kwargs: Any,
    ) -> None:
        """Route a crisp orthogonal elbow connector (straight when aligned, else 90-degree hvh/vhv)."""
        x0, y0 = float(start[0]), float(start[1])
        x1, y1 = float(end[0]), float(end[1])
        if abs(x0 - x1) <= 0.8 or abs(y0 - y1) <= 0.8:
            self.arrow([(x0, y0), (x1, y1)], **arrow_kwargs)
            return

        mode = via.strip().lower()
        if mode == "auto":
            mode = "hvh" if abs(x1 - x0) >= abs(y1 - y0) else "vhv"
        if mode not in ("hvh", "vhv"):
            raise ValueError(f"Invalid ortho_connect via={via!r}. Expected 'auto', 'hvh', or 'vhv'.")

        if mode == "hvh":
            mx = (x0 + x1) * 0.5 if mid is None else float(mid)
            pts = [(x0, y0), (mx, y0), (mx, y1), (x1, y1)]
        else:
            my = (y0 + y1) * 0.5 if mid is None else float(mid)
            pts = [(x0, y0), (x0, my), (x1, my), (x1, y1)]
        self.arrow(pts, **arrow_kwargs)

    def fit_group_bbox(
        self,
        items: Sequence[Mapping[str, Any]],
        pad: Union[float, Tuple[float, float, float, float]] = (12.0, 24.0, 12.0, 12.0),
    ) -> Tuple[float, float, float, float]:
        """Compute snug ``(x, y, w, h)`` around child anchors for bottom-up stage_group wrapping."""
        if not items:
            raise ValueError("fit_group_bbox() requires at least 1 anchor item.")
        if isinstance(pad, (int, float)):
            pl = pt = pr = pb = float(pad)
        else:
            pl, pt, pr, pb = (float(v) for v in pad)
        min_x = min(float(it["x"]) for it in items) - pl
        min_y = min(float(it["y"]) for it in items) - pt
        max_x = max(float(it["x"]) + float(it["w"]) for it in items) + pr
        max_y = max(float(it["y"]) + float(it["h"]) for it in items) + pb
        return (round(min_x, 2), round(min_y, 2), round(max_x - min_x, 2), round(max_y - min_y, 2))

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------
    def to_svg(self) -> str:
        """Serialize the 5-layer diagram to a standalone UTF-8 SVG document."""
        lines: List[str] = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            (
                f'<svg xmlns="http://www.w3.org/2000/svg" '
                f'xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="{self.width_pt:.2f}pt" height="{self.height_pt:.2f}pt" '
                f'viewBox="0 0 {self.w:.1f} {self.h:.1f}">'
            ),
            "  <defs>",
        ]
        for d in self.defs:
            lines.append(f"    {d}")
        lines.append("  </defs>")

        for layer_name in _LAYER_ORDER:
            items = self.layers[layer_name]
            if not items:
                lines.append(f'  <g id="layer-{layer_name}"/>')
            else:
                lines.append(f'  <g id="layer-{layer_name}">')
                for frag in items:
                    lines.append(f"    {frag}")
                lines.append("  </g>")

        lines.append("</svg>")
        return "\n".join(lines) + "\n"

    def save(self, path: Union[str, Path]) -> Path:
        """Write the serialized SVG document to ``path`` and return its Path."""
        out_path = Path(path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(self.to_svg(), encoding="utf-8")
        return out_path


__all__ = ["ArchCanvas"]
