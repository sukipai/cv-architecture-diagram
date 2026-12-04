"""Full-Python scientific CV visual & equation toolkit for authentic paper figures.

Eliminates synthetic vector-clipart AI tells by computing **real visual
intermediates** directly from actual dataset images via ``numpy`` + ``cv2``
(with automatic ``Pillow`` fallback) and rendering **native MathML / LaTeX
equations** inside ``ArchCanvas``:

1. **Image & Modality Derivation**:
   - ``load_image_rgb(path)`` / ``encode_png_data_uri(arr_rgb)``
   - ``derive_pan_lrms_hrms(img_rgb, ratio=4)`` -> aligned ``PAN``, crisp
     low-res pixelated ``LRMS``, smooth bicubic ``LMS`` ($L^U$), and ``HRMS``
2. **Real Frequency, Wavelet & Residual Feature Maps** (zero cartoon stars):
   - ``compute_fft_spectrum(img, cmap="viridis"|"inferno"|"gray")``
   - ``compute_wavelet_subbands(img, detail_gain=3.2)`` -> ``(composite, LL, LH, HL, HH)``
   - ``compute_highpass_residual(img, mode="edge_dark"|"signed_diverging"|"abs_heat")``
   - ``compute_feature_heatmap(img, weights=..., alpha=0.52, cmap="jet"|"viridis")``
   - ``render_numbered_patch_grid(img, rows=4, cols=4)`` (FDMamba FGMB 1..16 patches)
3. **Authentic CV Canvas Primitives**:
   - ``perspective_image_slab(...)``: 3D oblique sheared multi-band image slabs
     (FDMamba / ARNet style, sharp academic corners instead of web rounded cards)
   - ``real_image_tile(...)``: Sharp-cornered embedded numpy/file feature tile
   - ``deformable_sampling_inset(...)``: Blurred image patch overlaid with regular
     or rotated/deformable 3x3 sampling offsets (FDMamba DSCB style)
   - ``rich_math(...)``: True vector multi-line / fractional / accented math via
     HTML5 ``<math>`` inside SVG ``<foreignObject>`` (rendered natively by Chrome PDF)
"""
from __future__ import annotations

import base64
import html
import itertools
import math
import mimetypes
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import numpy as np

try:
    import cv2  # type: ignore
except ImportError:  # pragma: no cover
    cv2 = None

try:
    from PIL import Image  # type: ignore
except ImportError:  # pragma: no cover
    Image = None

try:
    from .canvas import _replace_math_macros, _tokenize_math_scripts
    from .themes import shade_hex
except ImportError:
    from canvas import _replace_math_macros, _tokenize_math_scripts
    from themes import shade_hex

_SPECTRAL_SLICE_COLORS: Tuple[str, ...] = ("#C8DDF2", "#D6EAD8", "#F7DFC6", "#EAE4F8")
ASSETS_DIR: Path = Path(__file__).resolve().parent.parent / "references" / "assets"

_UID = itertools.count(1)


def _uid(prefix: str) -> str:
    return f"cvops_{prefix}_{next(_UID)}"


# ---------------------------------------------------------------------------
# 1. Image I/O, PNG Data-URI Encoding & Colormaps
# ---------------------------------------------------------------------------
def _to_uint8_rgb(arr: np.ndarray) -> np.ndarray:
    a = np.asarray(arr)
    if a.dtype != np.uint8:
        if np.issubdtype(a.dtype, np.floating):
            mx = float(np.nanmax(a)) if a.size else 1.0
            scale = 255.0 if mx <= 1.05 else 1.0
            a = np.clip(np.nan_to_num(a) * scale, 0.0, 255.0).astype(np.uint8)
        else:
            a = np.clip(a, 0, 255).astype(np.uint8)
    if a.ndim == 2:
        a = np.stack([a, a, a], axis=-1)
    elif a.ndim == 3 and a.shape[2] == 1:
        a = np.repeat(a, 3, axis=2)
    elif a.ndim == 3 and a.shape[2] >= 4:
        a = a[:, :, :3]
    return a


def load_image_rgb(path: Union[str, Path], size: Optional[Tuple[int, int]] = None) -> np.ndarray:
    """Load an image file into an ``H x W x 3`` ``uint8`` RGB array."""
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"Image not found: {p}")
    if p.suffix.lower() == ".npy":
        rgb = _to_uint8_rgb(np.load(str(p)))
    elif cv2 is not None:
        bgr = cv2.imread(str(p), cv2.IMREAD_COLOR)
        if bgr is None:
            raise ValueError(f"cv2 failed to decode image: {p}")
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    elif Image is not None:
        rgb = np.asarray(Image.open(p).convert("RGB"), dtype=np.uint8)
    else:  # pragma: no cover
        raise RuntimeError("Install opencv-python (cv2) or Pillow (PIL) to decode images.")

    if size is not None:
        rgb = _resize_rgb(rgb, size[0], size[1], nearest=False)
    return rgb


def _resize_rgb(rgb: np.ndarray, w: int, h: int, nearest: bool = False, cubic: bool = False) -> np.ndarray:
    if cv2 is not None:
        interp = cv2.INTER_NEAREST if nearest else (cv2.INTER_CUBIC if cubic else cv2.INTER_AREA)
        return cv2.resize(rgb, (int(w), int(h)), interpolation=interp)
    if Image is not None:  # pragma: no cover
        resample = Image.NEAREST if nearest else (Image.BICUBIC if cubic else Image.BILINEAR)
        return np.asarray(Image.fromarray(_to_uint8_rgb(rgb)).resize((int(w), int(h)), resample), dtype=np.uint8)
    # Pure numpy nearest-neighbor fallback
    ys = (np.linspace(0, rgb.shape[0] - 1, int(h))).astype(int)
    xs = (np.linspace(0, rgb.shape[1] - 1, int(w))).astype(int)
    return rgb[np.ix_(ys, xs)]


def encode_png_data_uri(img_or_path: Union[np.ndarray, str, Path]) -> str:
    """Convert an RGB/grayscale ``np.ndarray``, file path, or ``data:`` URI to a Base64 URI."""
    if isinstance(img_or_path, str) and img_or_path.startswith("data:image/"):
        return img_or_path
    if isinstance(img_or_path, (str, Path)):
        p = Path(img_or_path)
        mime, _ = mimetypes.guess_type(str(p))
        mime = mime or "image/png"
        b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{b64}"

    rgb = _to_uint8_rgb(img_or_path)
    if cv2 is not None:
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        ok, buf = cv2.imencode(".png", bgr)
        if not ok:
            raise RuntimeError("cv2.imencode('.png') failed")
        b64 = base64.b64encode(buf.tobytes()).decode("ascii")
        return f"data:image/png;base64,{b64}"
    if Image is not None:  # pragma: no cover
        import io

        bio = io.BytesIO()
        Image.fromarray(rgb).save(bio, format="PNG")
        return "data:image/png;base64," + base64.b64encode(bio.getvalue()).decode("ascii")
    raise RuntimeError("Install opencv-python or Pillow to encode numpy arrays as PNG.")


def _apply_scientific_cmap(norm_01: np.ndarray, cmap: str = "viridis") -> np.ndarray:
    """Map a ``[0, 1]`` 2D float array to an ``H x W x 3`` ``uint8`` RGB array."""
    v = np.clip(norm_01, 0.0, 1.0)
    u8 = (v * 255.0).astype(np.uint8)
    key = cmap.strip().lower()
    if key in ("gray", "grey"):
        return np.stack([u8, u8, u8], axis=-1)

    if cv2 is not None:
        cmap_table = {
            "viridis": getattr(cv2, "COLORMAP_VIRIDIS", 16),
            "inferno": getattr(cv2, "COLORMAP_INFERNO", 14),
            "magma": getattr(cv2, "COLORMAP_MAGMA", 13),
            "plasma": getattr(cv2, "COLORMAP_PLASMA", 15),
            "turbo": getattr(cv2, "COLORMAP_TURBO", 20),
            "jet": getattr(cv2, "COLORMAP_JET", 2),
            "bone": getattr(cv2, "COLORMAP_BONE", 1),
        }
        if key in cmap_table:
            bgr = cv2.applyColorMap(u8, cmap_table[key])
            return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)

    # Diverging coolwarm (blue -> white -> crimson) for signed residuals
    r = np.interp(v, [0.0, 0.5, 1.0], [38.0, 248.0, 196.0])
    g = np.interp(v, [0.0, 0.5, 1.0], [88.0, 249.0, 48.0])
    b = np.interp(v, [0.0, 0.5, 1.0], [178.0, 251.0, 48.0])
    return np.stack([r, g, b], axis=-1).astype(np.uint8)


def _to_gray_float(img: Union[np.ndarray, str, Path]) -> np.ndarray:
    rgb = load_image_rgb(img) if isinstance(img, (str, Path)) else _to_uint8_rgb(img)
    f = rgb.astype(np.float32) / 255.0
    return 0.299 * f[:, :, 0] + 0.587 * f[:, :, 1] + 0.114 * f[:, :, 2]


def _gaussian_blur(arr: np.ndarray, sigma: float = 2.0) -> np.ndarray:
    if cv2 is not None:
        k = int(max(3, round(sigma * 3) * 2 + 1))
        return cv2.GaussianBlur(arr, (k, k), sigmaX=sigma, sigmaY=sigma)
    # Pure numpy separable 1D Gaussian fallback
    radius = max(1, int(round(sigma * 2.5)))
    xs = np.arange(-radius, radius + 1, dtype=np.float32)
    kernel = np.exp(-(xs * xs) / (2.0 * sigma * sigma))
    kernel /= kernel.sum()
    pad_y = np.pad(arr, ((radius, radius), (0, 0)) + (((0, 0),) if arr.ndim == 3 else ()), mode="reflect")
    out = np.zeros_like(arr, dtype=np.float32)
    for i, w in enumerate(kernel):
        out += w * pad_y[i : i + arr.shape[0]]
    pad_x = np.pad(out, ((0, 0), (radius, radius)) + (((0, 0),) if arr.ndim == 3 else ()), mode="reflect")
    out2 = np.zeros_like(arr, dtype=np.float32)
    for i, w in enumerate(kernel):
        out2 += w * pad_x[:, i : i + arr.shape[1]]
    return out2


# ---------------------------------------------------------------------------
# 2. Real Physical Multi-Modal, FFT, Wavelet & Residual Feature Generators
# ---------------------------------------------------------------------------
def load_sample_image(
    domain: str = "remote_urban",
    size: Optional[Tuple[int, int]] = None,
) -> np.ndarray:
    """Load a bundled real domain sample image (``remote_urban``, ``remote_coast``, ``natural``, ``pan``, ``ir``)."""
    key = domain.strip().lower()
    if key in ("remote_urban", "satellite", "lrms", "hrms"):
        path = ASSETS_DIR / "remote_urban.png"
        return load_image_rgb(path, size=size) if path.is_file() else synthesize_test_scene(size[0] if size else 128, seed=7)
    if key in ("remote_coast", "coast"):
        path = ASSETS_DIR / "remote_coast.png"
        return load_image_rgb(path, size=size) if path.is_file() else synthesize_test_scene(size[0] if size else 128, seed=8)
    if key in ("natural", "vi", "sr", "sr_hr", "sr_lr"):
        path = ASSETS_DIR / "natural_building.png"
        return load_image_rgb(path, size=size) if path.is_file() else synthesize_test_scene(size[0] if size else 128, seed=7)
    if key == "pan":
        base = load_sample_image("remote_urban", size=size)
        return _to_uint8_rgb(_to_gray_float(base))
    if key == "ir":
        base = load_sample_image("natural", size=size).astype(np.float32) / 255.0
        # Derive smooth thermal contrast field from luminance + warm vegetation/structure highlights
        lum = 0.299 * base[:, :, 0] + 0.587 * base[:, :, 1] + 0.114 * base[:, :, 2]
        warm = np.clip(base[:, :, 0] - 0.55 * base[:, :, 2], 0.0, 1.0)
        thermal = np.clip(_gaussian_blur(0.45 * lum + 0.90 * warm, sigma=1.8), 0.0, 1.0)
        return _apply_scientific_cmap(thermal, cmap="inferno")
    raise ValueError(
        f"Unknown sample domain {domain!r}. Expected 'remote_urban', 'remote_coast', 'natural', 'pan', or 'ir'."
    )


def synthesize_test_scene(size: int = 128, seed: int = 7) -> np.ndarray:
    """Return a real bundled remote-sensing sample patch (falling back to synthetic terrain if assets are absent)."""
    asset_name = "remote_coast.png" if int(seed) % 2 == 0 else "remote_urban.png"
    asset_path = ASSETS_DIR / asset_name
    if asset_path.is_file():
        return load_image_rgb(asset_path, size=(int(size), int(size)))

    rng = np.random.default_rng(seed)
    h = w = int(size)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / float(size)

    # Coastline curve separating deep water (right) from vegetated terrain & urban blocks (left)
    coast = 0.62 + 0.10 * np.sin(yy * 7.5) - 0.14 * yy
    water_mask = (xx > coast).astype(np.float32)
    beach_mask = np.exp(-((xx - coast) ** 2) / 0.0014)

    r = (1.0 - water_mask) * (0.26 + 0.10 * np.sin(xx * 25) * np.cos(yy * 21)) + water_mask * 0.05
    g = (1.0 - water_mask) * (0.36 + 0.11 * np.cos(xx * 19 + yy * 17)) + water_mask * 0.15
    b = (1.0 - water_mask) * 0.22 + water_mask * (0.24 + 0.06 * np.sin(yy * 30))

    # Sandy shoreline
    r = r * (1.0 - 0.65 * beach_mask) + 0.86 * 0.65 * beach_mask
    g = g * (1.0 - 0.65 * beach_mask) + 0.78 * 0.65 * beach_mask
    b = b * (1.0 - 0.65 * beach_mask) + 0.56 * 0.65 * beach_mask

    # Crisp high-frequency urban rooftops & roads on land
    for bx, by, bw, bh, col in (
        (0.14, 0.22, 0.14, 0.10, (0.84, 0.44, 0.34)),
        (0.32, 0.18, 0.11, 0.14, (0.88, 0.86, 0.82)),
        (0.20, 0.52, 0.16, 0.11, (0.78, 0.80, 0.84)),
        (0.38, 0.62, 0.10, 0.12, (0.76, 0.48, 0.36)),
    ):
        x0, x1 = int(bx * w), int((bx + bw) * w)
        y0, y1 = int(by * h), int((by + bh) * h)
        r[y0:y1, x0:x1] = col[0]
        g[y0:y1, x0:x1] = col[1]
        b[y0:y1, x0:x1] = col[2]

    # Road line
    road = np.abs((yy - 0.42) - 0.22 * (xx - 0.2)) < 0.014
    land_road = road & (xx < coast - 0.03)
    r[land_road], g[land_road], b[land_road] = 0.62, 0.63, 0.65

    fine_tex = rng.normal(0.0, 0.022, size=(h, w)).astype(np.float32)
    rgb = np.stack([r + fine_tex, g + fine_tex, b + fine_tex], axis=-1)
    return _to_uint8_rgb(np.clip(rgb, 0.0, 1.0))


def derive_pan_lrms_hrms(
    img_or_path: Union[np.ndarray, str, Path],
    ratio: int = 4,
    mtf_sigma: float = 1.6,
) -> Dict[str, np.ndarray]:
    """Derive physically aligned ``pan``, pixelated ``lrms``, smooth ``lms``, and ``hrms``."""
    hrms = load_image_rgb(img_or_path) if isinstance(img_or_path, (str, Path)) else _to_uint8_rgb(img_or_path)
    h, w = hrms.shape[:2]
    gray = _to_gray_float(hrms)
    pan = _to_uint8_rgb(gray)

    blurred = _gaussian_blur(hrms.astype(np.float32), sigma=mtf_sigma)
    lr_w, lr_h = max(8, w // max(2, ratio)), max(8, h // max(2, ratio))
    lr_small = _resize_rgb(_to_uint8_rgb(blurred), lr_w, lr_h, nearest=False)
    # Pixelated nearest-neighbor view shows authentic coarse LRMS spatial grid
    lrms_pixelated = _resize_rgb(lr_small, w, h, nearest=True)
    # Bicubic upsampled LMS (smooth blurry L^U)
    lms_smooth = _resize_rgb(lr_small, w, h, nearest=False, cubic=True)
    return {
        "pan": pan,
        "lrms": lrms_pixelated,
        "lrms_raw": lr_small,
        "lms": lms_smooth,
        "hrms": hrms,
    }


def compute_fft_spectrum(
    img_or_path: Union[np.ndarray, str, Path],
    cmap: str = "viridis",
    gamma: float = 0.78,
) -> np.ndarray:
    """Compute the authentic centered 2D log-magnitude Fourier spectrum of an image."""
    gray = _to_gray_float(img_or_path)
    # Apply Hann window to suppress border cross artifacts while keeping real spectral energy
    wy = np.hanning(gray.shape[0])[:, None]
    wx = np.hanning(gray.shape[1])[None, :]
    spec = np.fft.fftshift(np.fft.fft2(gray * (0.35 + 0.65 * wy * wx)))
    mag = np.log1p(np.abs(spec))
    p_lo, p_hi = np.percentile(mag, 2.0), np.percentile(mag, 99.7)
    norm = np.clip((mag - p_lo) / max(1e-6, p_hi - p_lo), 0.0, 1.0) ** float(gamma)
    return _apply_scientific_cmap(norm, cmap=cmap)


def compute_wavelet_subbands(
    img_or_path: Union[np.ndarray, str, Path],
    detail_gain: float = 3.6,
    cmap_detail: str = "gray",
) -> Dict[str, np.ndarray]:
    """Compute real 1-level 2D Haar DWT sub-bands ``(composite, LL, LH, HL, HH)``."""
    rgb = load_image_rgb(img_or_path) if isinstance(img_or_path, (str, Path)) else _to_uint8_rgb(img_or_path)
    h, w = (rgb.shape[0] // 2) * 2, (rgb.shape[1] // 2) * 2
    rgb_even = rgb[:h, :w]
    gray = _to_gray_float(rgb_even)

    a = gray[0::2, 0::2]
    b = gray[0::2, 1::2]
    c = gray[1::2, 0::2]
    d = gray[1::2, 1::2]

    ll_rgb = _resize_rgb(rgb_even, w // 2, h // 2, nearest=False)
    lh = (a - b + c - d) * 0.5
    hl = (a + b - c - d) * 0.5
    hh = (a - b - c + d) * 0.5

    def _vis_band(band: np.ndarray) -> np.ndarray:
        if cmap_detail in ("coolwarm", "diverging"):
            v = np.clip(0.5 + band * detail_gain * 0.5, 0.0, 1.0)
            return _apply_scientific_cmap(v, cmap="coolwarm")
        v = np.clip(np.abs(band) * detail_gain, 0.0, 1.0)
        return _apply_scientific_cmap(v, cmap=cmap_detail)

    lh_rgb, hl_rgb, hh_rgb = _vis_band(lh), _vis_band(hl), _vis_band(hh)
    top = np.concatenate([ll_rgb, lh_rgb], axis=1)
    bot = np.concatenate([hl_rgb, hh_rgb], axis=1)
    comp = np.concatenate([top, bot], axis=0)
    # Crisp 1px quadrant divider
    comp[h // 2 - 1 : h // 2 + 1, :, :] = 240
    comp[:, w // 2 - 1 : w // 2 + 1, :] = 240
    return {"composite": comp, "LL": ll_rgb, "LH": lh_rgb, "HL": hl_rgb, "HH": hh_rgb}


def compute_highpass_residual(
    img_or_path: Union[np.ndarray, str, Path],
    sigma: float = 2.0,
    mode: str = "edge_dark",
    gain: float = 4.2,
) -> np.ndarray:
    """Compute real high-frequency detail residual $x_H = I - G_\\sigma * I$."""
    rgb = load_image_rgb(img_or_path) if isinstance(img_or_path, (str, Path)) else _to_uint8_rgb(img_or_path)
    f = rgb.astype(np.float32) / 255.0
    low = _gaussian_blur(f, sigma=sigma)
    res = f - low
    m = mode.strip().lower()
    if m == "edge_dark":
        # Exact FDMamba x_H aesthetic: glowing color high-pass structure on dark ground
        vis = np.clip(np.abs(res) * gain, 0.0, 1.0)
        return _to_uint8_rgb(vis)
    if m == "signed_diverging":
        gray_res = 0.299 * res[:, :, 0] + 0.587 * res[:, :, 1] + 0.114 * res[:, :, 2]
        v = np.clip(0.5 + gray_res * gain * 0.5, 0.0, 1.0)
        return _apply_scientific_cmap(v, cmap="coolwarm")
    if m == "abs_heat":
        mag = np.linalg.norm(res, axis=-1) / math.sqrt(3.0)
        return _apply_scientific_cmap(np.clip(mag * gain, 0.0, 1.0), cmap="inferno")
    raise ValueError(f"Unknown mode {mode!r}. Expected 'edge_dark', 'signed_diverging', or 'abs_heat'.")


def compute_feature_heatmap(
    img_or_path: Union[np.ndarray, str, Path],
    alpha: float = 0.54,
    cmap: str = "turbo",
) -> np.ndarray:
    """Overlay a realistic spatial-structure activation heatmap onto the real image."""
    rgb = load_image_rgb(img_or_path) if isinstance(img_or_path, (str, Path)) else _to_uint8_rgb(img_or_path)
    gray = _to_gray_float(rgb)
    hp = np.abs(gray - _gaussian_blur(gray, sigma=2.2))
    att = _gaussian_blur(hp, sigma=4.5)
    p_lo, p_hi = float(np.percentile(att, 5)), float(np.percentile(att, 98))
    norm = np.clip((att - p_lo) / max(1e-6, p_hi - p_lo), 0.0, 1.0)
    heat = _apply_scientific_cmap(norm, cmap=cmap)
    blended = (1.0 - alpha) * rgb.astype(np.float32) + alpha * heat.astype(np.float32)
    return _to_uint8_rgb(blended)


def render_numbered_patch_grid(
    canvas: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    img_or_path: Union[np.ndarray, str, Path],
    rows: int = 4,
    cols: int = 4,
    gap: float = 1.6,
    show_numbers: bool = True,
    order: Optional[Sequence[int]] = None,
    label: Optional[str] = None,
    math_caption: bool = True,
) -> Dict[str, Any]:
    """Slice a REAL image into a 4x4 numbered satellite patch grid (FDMamba FGMB style)."""
    rgb = load_image_rgb(img_or_path, size=(128, 128)) if isinstance(img_or_path, (str, Path)) else _resize_rgb(_to_uint8_rgb(img_or_path), 128, 128)
    ih, iw = rgb.shape[:2]
    ph, pw = ih // rows, iw // cols
    cw = (w - gap * (cols - 1)) / cols
    ch = (h - gap * (rows - 1)) / rows
    idx_list = list(order) if order is not None else list(range(1, rows * cols + 1))

    parts = [f'<g class="cv-real-patch-grid">']
    k = 0
    for r in range(rows):
        for c in range(cols):
            tile = rgb[r * ph : (r + 1) * ph, c * pw : (c + 1) * pw]
            # Dark veil for crisp white index numbers (FDMamba style)
            if show_numbers:
                tile = (tile.astype(np.float32) * 0.62).astype(np.uint8)
            uri = encode_png_data_uri(tile)
            cx = x + c * (cw + gap)
            cy = y + r * (ch + gap)
            parts.append(
                f'  <image x="{cx:.2f}" y="{cy:.2f}" width="{cw:.2f}" height="{ch:.2f}" '
                f'href="{uri}" preserveAspectRatio="none"/>'
                f'  <rect x="{cx:.2f}" y="{cy:.2f}" width="{cw:.2f}" height="{ch:.2f}" '
                f'fill="none" stroke="#FFFFFF" stroke-width="0.55"/>'
            )
            if show_numbers and k < len(idx_list):
                fs = max(11.2, min(13.2, min(cw, ch) * 0.68))
                parts.append(
                    f'  <text x="{cx + cw * 0.5:.2f}" y="{cy + ch * 0.5 + fs * 0.34:.2f}" '
                    f'text-anchor="middle" font-family="{html.escape(canvas.fonts["title"])}" '
                    f'font-size="{fs:.2f}" font-weight="600" fill="#FFFFFF">{idx_list[k]}</text>'
                )
            k += 1
    parts.append(
        f'  <rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
        f'fill="none" stroke="#2D333B" stroke-width="0.85"/>'
    )
    parts.append("</g>")
    canvas.add("\n".join(parts), layer="nodes")

    if label:
        if math_caption:
            canvas.math_label(x + w * 0.5, y + h + 15.0, label, font_pt=7.2)
        else:
            canvas.label(x + w * 0.5, y + h + 15.0, label, font_pt=7.2, bold=True)

    return {
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "left": (x, y + h * 0.5),
        "right": (x + w, y + h * 0.5),
        "top": (x + w * 0.5, y),
        "bottom": (x + w * 0.5, y + h),
        "center": (x + w * 0.5, y + h * 0.5),
    }


# ---------------------------------------------------------------------------
# 3. Authentic 3D Perspective-Sheared Image Slabs, Pastel Spectral Slabs & Wavelet/Pyramid Strips
# ---------------------------------------------------------------------------
def _format_inline_math_spans(expr: str, sub_px: float = 11.2, base_shift: float = 2.4) -> str:
    """Format an inline tag (e.g. ``x_H``, ``\\hat{x}_H``, ``F_{ms}``) into clean SVG text/tspans."""
    clean = _replace_math_macros(expr.strip())
    tokens = _tokenize_math_scripts(clean)
    spans: List[str] = []
    cur_shift = 0.0
    for kind, content in tokens:
        if not content:
            continue
        if kind in ("sub", "sup"):
            target = base_shift if kind == "sub" else -base_shift
            dy = target - cur_shift
            cur_shift = target
            spans.append(
                f'<tspan font-size="{sub_px:.2f}" font-style="normal" dy="{dy:.2f}">{html.escape(content)}</tspan>'
            )
        else:
            if abs(cur_shift) > 1e-6:
                spans.append(f'<tspan dy="{-cur_shift:.2f}">{html.escape(content)}</tspan>')
                cur_shift = 0.0
            else:
                spans.append(html.escape(content))
    return "".join(spans)


def _estimate_inline_tag_width(expr: str, font_px: float = 12.0) -> float:
    clean = _replace_math_macros(expr.strip())
    plain = clean.replace("{", "").replace("}", "").replace("_", "").replace("^", "")
    return max(16.0, len(plain) * font_px * 0.62 + 8.0)


def perspective_image_slab(
    canvas: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    img_or_path: Union[np.ndarray, str, Path],
    shear_y: float = -0.18,
    slices: int = 1,
    slice_dx: float = 3.2,
    slice_dy: float = -2.8,
    border_color: str = "#14171A",
    border_width: float = 0.90,
    label: Optional[str] = None,
    math_caption: bool = False,
    font_pt: float = 7.8,
    style: str = "oblique",
    slice_colors: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Render a 3D sheared slab (``style='oblique'``) or orthogonal pastel multi-band ``style='spectral_slab'``.

    - ``style='oblique'``: FDMamba / ARNet sheared 3D planes (default dark or custom ``slice_colors``).
    - ``style='spectral_slab'``: Orthogonal sharp-cornered multi-band slab with soft spectral pastel
      slices (``#C8DDF2 / #D6EAD8 / #F7DFC6``) that stay clean and airy on light academic canvases.
    - ``style='pastel'``: Keeps oblique ``shear_y`` while coloring depth slices with soft spectral pastels.
    """
    st_key = style.strip().lower()
    if st_key not in ("oblique", "spectral_slab", "pastel"):
        raise ValueError(f"Invalid slab style {style!r}. Expected 'oblique', 'spectral_slab', or 'pastel'.")

    eff_shear = 0.0 if st_key == "spectral_slab" else float(shear_y)
    use_pastel = st_key in ("spectral_slab", "pastel") or slice_colors is not None
    palette_slices = tuple(slice_colors) if slice_colors is not None else (
        _SPECTRAL_SLICE_COLORS if use_pastel else ("#182026", "#26323B", "#374754", "#4A5E6D")
    )

    uri = encode_png_data_uri(img_or_path)
    n_slices = max(1, int(slices))
    parts = ['<g class="cv-image-real cv-perspective-slab">']

    for idx in range(n_slices - 1, 0, -1):
        ox = x + idx * slice_dx
        oy = y + idx * slice_dy
        y_right_shift = w * eff_shear
        pts = (
            f"{ox:.2f},{oy:.2f} "
            f"{ox + w:.2f},{oy + y_right_shift:.2f} "
            f"{ox + w:.2f},{oy + h + y_right_shift:.2f} "
            f"{ox:.2f},{oy + h:.2f}"
        )
        sf = palette_slices[(idx - 1) % len(palette_slices)]
        st_col = shade_hex(sf, 0.72) if (use_pastel and sf.startswith("#")) else "#0F1419"
        parts.append(
            f'  <polygon points="{pts}" fill="{html.escape(sf)}" stroke="{html.escape(st_col)}" '
            f'stroke-width="0.75" stroke-linejoin="miter"/>'
        )

    eff_border = "#2B3440" if (st_key == "spectral_slab" and border_color == "#14171A") else border_color
    parts.append(
        f'  <g transform="translate({x:.2f},{y:.2f})">'
        f'    <g transform="matrix(1 {eff_shear:.4f} 0 1 0 0)">'
        f'      <image x="0" y="0" width="{w:.2f}" height="{h:.2f}" href="{uri}" preserveAspectRatio="xMidYMid slice"/>'
        f'      <rect x="0" y="0" width="{w:.2f}" height="{h:.2f}" fill="none" '
        f'stroke="{html.escape(eff_border)}" stroke-width="{border_width:.2f}"/>'
        f"    </g>"
        f"  </g>"
    )
    parts.append("</g>")
    canvas.add("\n".join(parts), layer="nodes")

    y_corners = [
        y,
        y + w * eff_shear,
        y + h,
        y + h + w * eff_shear,
        y + (n_slices - 1) * slice_dy + min(0.0, w * eff_shear),
    ]
    x_corners = [x, x + w, x + (n_slices - 1) * slice_dx + w]
    min_x, max_x = min(x_corners), max(x_corners)
    min_y, max_y = min(y_corners), max(y_corners)

    if label:
        cap_cx = (min_x + max_x) * 0.5
        cap_y = max_y + 15.0
        if math_caption:
            canvas.math_label(cap_cx, cap_y, label, font_pt=font_pt)
        else:
            canvas.label(cap_cx, cap_y, label, font_pt=font_pt, font_family=canvas.fonts["title"])

    mid_y = y + h * 0.5 + (w * eff_shear) * 0.5
    return {
        "x": min_x,
        "y": min_y,
        "w": max_x - min_x,
        "h": max_y - min_y,
        "left": (x, y + h * 0.5),
        "right": (max_x, mid_y),
        "top": ((min_x + max_x) * 0.5, min_y),
        "bottom": ((min_x + max_x) * 0.5, max_y),
        "center": (x + w * 0.5, mid_y),
    }


def spectral_slab(
    canvas: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    img_or_path: Union[np.ndarray, str, Path],
    slices: int = 4,
    slice_dx: float = 3.6,
    slice_dy: float = -3.2,
    slice_colors: Sequence[str] = _SPECTRAL_SLICE_COLORS,
    border_color: str = "#2B3440",
    border_width: float = 0.85,
    label: Optional[str] = None,
    math_caption: bool = False,
    font_pt: float = 7.5,
) -> Dict[str, Any]:
    """One-line orthogonal sharp-cornered multi-band image slab with soft spectral slices."""
    return perspective_image_slab(
        canvas=canvas,
        x=x,
        y=y,
        w=w,
        h=h,
        img_or_path=img_or_path,
        shear_y=0.0,
        slices=slices,
        slice_dx=slice_dx,
        slice_dy=slice_dy,
        border_color=border_color,
        border_width=border_width,
        label=label,
        math_caption=math_caption,
        font_pt=font_pt,
        style="spectral_slab",
        slice_colors=slice_colors,
    )


def wavelet_subband_stack(
    canvas: Any,
    x: float,
    y: float,
    img: Union[np.ndarray, str, Path],
    bands: Sequence[str] = ("HL", "LH", "HH", "LL"),
    tile_w: float = 42.0,
    tile_h: float = 42.0,
    gap: float = 4.5,
    orientation: str = "vertical",
    detail_gain: float = 3.8,
    cmap_detail: str = "gray",
    show_tags: bool = True,
    border_color: str = "#262C34",
    label: Optional[str] = None,
    math_caption: bool = False,
) -> Dict[str, Any]:
    """One-line WFANet-style column/row of independent real 2D Haar DWT sub-band tiles."""
    orient = orientation.strip().lower()
    if orient not in ("vertical", "horizontal"):
        raise ValueError(f"Invalid orientation {orientation!r}. Expected 'vertical' or 'horizontal'.")
    if not bands:
        raise ValueError("wavelet_subband_stack() requires at least 1 band name.")

    dwt = compute_wavelet_subbands(img, detail_gain=detail_gain, cmap_detail=cmap_detail)
    parts = ['<g class="cv-image-real cv-wavelet-stack">']
    items_map: Dict[str, Dict[str, Any]] = {}
    band_anchors: List[Dict[str, Any]] = []

    for idx, raw_b in enumerate(bands):
        b_key = raw_b.strip().upper()
        if b_key not in dwt:
            raise ValueError(f"Unknown wavelet band {raw_b!r}. Valid bands: LL, LH, HL, HH.")
        bx = x if orient == "vertical" else (x + idx * (tile_w + gap))
        by = (y + idx * (tile_h + gap)) if orient == "vertical" else y
        uri = encode_png_data_uri(dwt[b_key])
        parts.append(
            f'  <image x="{bx:.2f}" y="{by:.2f}" width="{tile_w:.2f}" height="{tile_h:.2f}" '
            f'href="{uri}" preserveAspectRatio="xMidYMid slice"/>'
            f'  <rect x="{bx:.2f}" y="{by:.2f}" width="{tile_w:.2f}" height="{tile_h:.2f}" '
            f'rx="0.4" fill="none" stroke="{html.escape(border_color)}" stroke-width="0.80"/>'
        )
        if show_tags:
            tag_w = max(16.0, len(b_key) * 6.8 + 7.0)
            parts.append(
                f'  <rect x="{bx + 2.0:.2f}" y="{by + 2.0:.2f}" width="{tag_w:.2f}" height="13.0" '
                f'rx="1.0" fill="#0F172A" fill-opacity="0.65"/>'
                f'  <text x="{bx + 5.5:.2f}" y="{by + 11.6:.2f}" text-anchor="start" '
                f'font-family="{html.escape(canvas.fonts["title"])}" font-size="11.2" '
                f'font-weight="500" fill="#FFFFFF">{html.escape(b_key)}</text>'
            )
        anc = {
            "x": bx,
            "y": by,
            "w": tile_w,
            "h": tile_h,
            "left": (bx, by + tile_h * 0.5),
            "right": (bx + tile_w, by + tile_h * 0.5),
            "top": (bx + tile_w * 0.5, by),
            "bottom": (bx + tile_w * 0.5, by + tile_h),
            "center": (bx + tile_w * 0.5, by + tile_h * 0.5),
        }
        items_map[b_key] = anc
        band_anchors.append(anc)

    parts.append("</g>")
    canvas.add("\n".join(parts), layer="nodes")

    min_x = min(a["x"] for a in band_anchors)
    min_y = min(a["y"] for a in band_anchors)
    max_x = max(a["x"] + a["w"] for a in band_anchors)
    max_y = max(a["y"] + a["h"] for a in band_anchors)

    if label:
        cx = (min_x + max_x) * 0.5
        if math_caption:
            canvas.math_label(cx, max_y + 14.5, label, font_pt=7.2)
        else:
            canvas.label(cx, max_y + 14.5, label, font_pt=7.2)

    return {
        "x": min_x,
        "y": min_y,
        "w": max_x - min_x,
        "h": max_y - min_y,
        "left": (min_x, (min_y + max_y) * 0.5),
        "right": (max_x, (min_y + max_y) * 0.5),
        "top": ((min_x + max_x) * 0.5, min_y),
        "bottom": ((min_x + max_x) * 0.5, max_y),
        "center": ((min_x + max_x) * 0.5, (min_y + max_y) * 0.5),
        "items": items_map,
        "band_anchors": band_anchors,
    }


def multiscale_pool_strip(
    canvas: Any,
    x: float,
    y: float,
    img: Union[np.ndarray, str, Path],
    scales: Sequence[int] = (2, 4, 8),
    base_size: float = 50.0,
    step_ratio: float = 0.80,
    gap: float = 9.0,
    orientation: str = "vertical",
    mode: str = "rgb",
    show_arrows: bool = True,
    show_scale_tags: bool = True,
    border_color: str = "#262C34",
    label: Optional[str] = None,
) -> Dict[str, Any]:
    """One-line stepped visual downsampling pyramid strip (replaces prose 'multi-scale' boxes)."""
    orient = orientation.strip().lower()
    if orient not in ("vertical", "horizontal"):
        raise ValueError(f"Invalid orientation {orientation!r}. Expected 'vertical' or 'horizontal'.")
    mode_k = mode.strip().lower()
    if mode_k not in ("rgb", "feature", "pan"):
        raise ValueError(f"Invalid mode {mode!r}. Expected 'rgb', 'feature', or 'pan'.")
    if not scales:
        raise ValueError("multiscale_pool_strip() requires at least 1 scale.")

    rgb = load_image_rgb(img, size=(128, 128)) if isinstance(img, (str, Path)) else _resize_rgb(_to_uint8_rgb(img), 128, 128)
    if mode_k == "feature":
        rgb = compute_feature_heatmap(rgb, alpha=0.50, cmap="viridis")
    elif mode_k == "pan":
        rgb = _to_uint8_rgb(_to_gray_float(rgb))

    parts = ['<g class="cv-image-real cv-multiscale-strip">']
    scale_anchors: List[Dict[str, Any]] = []
    items_map: Dict[int, Dict[str, Any]] = {}
    cursor = 0.0

    for idx, sc in enumerate(scales):
        s_int = max(1, int(sc))
        sz = max(28.0, round(base_size * (step_ratio ** idx), 2))
        if s_int > 1:
            sigma = 0.75 * math.log2(max(2, s_int))
            blurred = _to_uint8_rgb(_gaussian_blur(rgb.astype(np.float32), sigma=sigma))
            small_w = max(8, rgb.shape[1] // s_int)
            small_h = max(8, rgb.shape[0] // s_int)
            down = _resize_rgb(blurred, small_w, small_h, nearest=False)
            vis_patch = _resize_rgb(down, rgb.shape[1], rgb.shape[0], nearest=True)
        else:
            vis_patch = rgb

        uri = encode_png_data_uri(vis_patch)
        if orient == "vertical":
            tx = x + (base_size - sz) * 0.5
            ty = y + cursor
        else:
            tx = x + cursor
            ty = y + (base_size - sz) * 0.5

        parts.append(
            f'  <image x="{tx:.2f}" y="{ty:.2f}" width="{sz:.2f}" height="{sz:.2f}" '
            f'href="{uri}" preserveAspectRatio="xMidYMid slice"/>'
            f'  <rect x="{tx:.2f}" y="{ty:.2f}" width="{sz:.2f}" height="{sz:.2f}" '
            f'rx="0.4" fill="none" stroke="{html.escape(border_color)}" stroke-width="0.80"/>'
        )
        if show_scale_tags:
            tag_txt = "1×" if s_int == 1 else f"↓{s_int}"
            tag_w = max(16.0, len(tag_txt) * 6.8 + 6.0)
            parts.append(
                f'  <rect x="{tx + 2.0:.2f}" y="{ty + 2.0:.2f}" width="{tag_w:.2f}" height="12.8" '
                f'rx="1.0" fill="#0F172A" fill-opacity="0.65"/>'
                f'  <text x="{tx + 5.0:.2f}" y="{ty + 11.4:.2f}" text-anchor="start" '
                f'font-family="{html.escape(canvas.fonts["title"])}" font-size="11.2" '
                f'font-weight="500" fill="#FFFFFF">{html.escape(tag_txt)}</text>'
            )

        anc = {
            "x": tx,
            "y": ty,
            "w": sz,
            "h": sz,
            "left": (tx, ty + sz * 0.5),
            "right": (tx + sz, ty + sz * 0.5),
            "top": (tx + sz * 0.5, ty),
            "bottom": (tx + sz * 0.5, ty + sz),
            "center": (tx + sz * 0.5, ty + sz * 0.5),
        }
        scale_anchors.append(anc)
        items_map[s_int] = anc
        cursor += sz + gap

    parts.append("</g>")
    canvas.add("\n".join(parts), layer="nodes")

    if show_arrows and len(scale_anchors) > 1:
        for i in range(len(scale_anchors) - 1):
            a0, a1 = scale_anchors[i], scale_anchors[i + 1]
            pts_arr = [a0["bottom"], a1["top"]] if orient == "vertical" else [a0["right"], a1["left"]]
            canvas.arrow(pts_arr, color="muted", stroke_width=1.0)

    min_x = min(a["x"] for a in scale_anchors)
    min_y = min(a["y"] for a in scale_anchors)
    max_x = max(a["x"] + a["w"] for a in scale_anchors)
    max_y = max(a["y"] + a["h"] for a in scale_anchors)

    if label:
        canvas.label((min_x + max_x) * 0.5, max_y + 14.5, label, font_pt=7.2)

    return {
        "x": min_x,
        "y": min_y,
        "w": max_x - min_x,
        "h": max_y - min_y,
        "left": (min_x, (min_y + max_y) * 0.5),
        "right": (max_x, (min_y + max_y) * 0.5),
        "top": ((min_x + max_x) * 0.5, min_y),
        "bottom": ((min_x + max_x) * 0.5, max_y),
        "center": ((min_x + max_x) * 0.5, (min_y + max_y) * 0.5),
        "scale_anchors": scale_anchors,
        "items": items_map,
    }


def real_image_tile(
    canvas: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    img_or_path: Union[np.ndarray, str, Path],
    rx: float = 0.6,
    border: str = "#1A1D21",
    border_width: float = 0.90,
    stacked: int = 0,
    label: Optional[str] = None,
    math_caption: bool = False,
    inline_tag: Optional[str] = None,
) -> Dict[str, Any]:
    """Embed a crisp sharp-cornered real image or computed numpy feature map."""
    uri = encode_png_data_uri(img_or_path)
    n_stack = max(0, int(stacked))
    dx, dy = 3.8, -3.4
    parts = ['<g class="cv-image-real">']

    for i in range(n_stack, 0, -1):
        sx, sy = x + i * dx, y + i * dy
        bf = ("#DCEBFA", "#DDF0E2", "#FDE8D6")[i % 3]
        parts.append(
            f'  <rect x="{sx:.2f}" y="{sy:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'rx="{rx:.2f}" fill="{bf}" stroke="{shade_hex(bf, 0.68)}" stroke-width="0.8"/>'
        )

    if rx > 0.2:
        cid = _uid("tile_clip")
        canvas.defs.append(
            f'<clipPath id="{cid}"><rect x="{x:.2f}" y="{y:.2f}" '
            f'width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}"/></clipPath>'
        )
        clip_attr = f' clip-path="url(#{cid})"'
    else:
        clip_attr = ""

    parts.append(
        f'  <image x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
        f'href="{uri}" preserveAspectRatio="xMidYMid slice"{clip_attr}/>'
        f'  <rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx:.2f}" '
        f'fill="none" stroke="{html.escape(border)}" stroke-width="{border_width:.2f}"/>'
    )
    if inline_tag:
        inner_t = _format_inline_math_spans(inline_tag, sub_px=11.2, base_shift=2.4)
        tag_w = min(w - 4.0, _estimate_inline_tag_width(inline_tag, font_px=12.4))
        parts.append(
            f'  <rect x="{x + 2.5:.2f}" y="{y + 2.5:.2f}" width="{tag_w:.2f}" height="15.0" '
            f'rx="1.2" fill="#0F172A" fill-opacity="0.68"/>'
            f'  <text x="{x + 6.0:.2f}" y="{y + 13.4:.2f}" text-anchor="start" '
            f'font-family="{html.escape(canvas.fonts["math"])}" font-size="12.4" '
            f'font-style="italic" font-weight="500" fill="#FFFFFF">{inner_t}</text>'
        )
    parts.append("</g>")
    canvas.add("\n".join(parts), layer="nodes")

    max_x = x + w + n_stack * dx
    min_y = y + n_stack * dy
    if label:
        if math_caption:
            canvas.math_label(x + w * 0.5, y + h + 15.0, label, font_pt=7.4)
        else:
            canvas.label(x + w * 0.5, y + h + 15.0, label, font_pt=7.4)

    return {
        "x": x,
        "y": min_y,
        "w": max_x - x,
        "h": (y + h) - min_y,
        "left": (x, y + h * 0.5),
        "right": (max_x, y + h * 0.5),
        "top": ((x + max_x) * 0.5, min_y),
        "bottom": (x + w * 0.5, y + h),
        "center": (x + w * 0.5, y + h * 0.5),
    }


def deformable_sampling_inset(
    canvas: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    img_or_path: Union[np.ndarray, str, Path],
    mode: str = "rotated",
    angle_deg: float = 28.0,
) -> Dict[str, Any]:
    """Render a real blurred image patch overlaid with a 3x3 regular or rotated/deformable kernel."""
    rgb = load_image_rgb(img_or_path, size=(96, 96)) if isinstance(img_or_path, (str, Path)) else _resize_rgb(_to_uint8_rgb(img_or_path), 96, 96)
    soft = _to_uint8_rgb(_gaussian_blur(rgb.astype(np.float32), sigma=2.6))
    uri = encode_png_data_uri(soft)

    cx, cy = x + w * 0.5, y + h * 0.5
    step = min(w, h) * 0.23
    rad = math.radians(angle_deg if mode != "regular" else 0.0)
    co, si = math.cos(rad), math.sin(rad)

    parts = [
        '<g class="cv-image-real cv-mechanism-inset">',
        f'  <image x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" href="{uri}" preserveAspectRatio="xMidYMid slice"/>',
        f'  <rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="none" stroke="#64748B" stroke-width="0.8"/>',
        f'  <rect x="{cx - step:.2f}" y="{cy - step:.2f}" width="{step * 2:.2f}" height="{step * 2:.2f}" '
        f'fill="none" stroke="#1E293B" stroke-width="0.85" stroke-dasharray="2.5 2.0"/>',
    ]

    sample_tones = (
        "#D8D4A8", "#8B95A5", "#475569",
        "#B8B28A", "#64748B", "#334155",
        "#EAE6C8", "#7C6F9B", "#4E5D4E",
    )
    k = 0
    for r in (-1, 0, 1):
        for c in (-1, 0, 1):
            gx, gy = c * step, r * step
            rx_pt = cx + gx * co - gy * si
            ry_pt = cy + gx * si + gy * co
            tone = sample_tones[k % len(sample_tones)]
            if mode == "regular":
                s = 4.6
                parts.append(
                    f'  <rect x="{rx_pt - s * 0.5:.2f}" y="{ry_pt - s * 0.5:.2f}" '
                    f'width="{s:.2f}" height="{s:.2f}" fill="{tone}" stroke="#14171A" stroke-width="0.65"/>'
                )
            else:
                parts.append(
                    f'  <circle cx="{rx_pt:.2f}" cy="{ry_pt:.2f}" r="2.5" '
                    f'fill="{tone}" stroke="#14171A" stroke-width="0.65"/>'
                )
            k += 1

    if mode != "regular":
        arc_r = step * 1.28
        ax0, ay0 = cx - arc_r * 0.72, cy - arc_r * 0.68
        ax1, ay1 = cx - arc_r * 0.15, cy - arc_r * 0.98
        parts.append(
            f'  <path d="M {ax0:.2f} {ay0:.2f} A {arc_r:.2f} {arc_r:.2f} 0 0 1 {ax1:.2f} {ay1:.2f}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="1.35" stroke-linecap="round"/>'
            f'  <text x="{ax0 + 2:.2f}" y="{ay1 - 2:.2f}" font-family="{html.escape(canvas.fonts["math"])}" '
            f'font-size="12.5" font-style="italic" fill="#FFFFFF">θ</text>'
        )

    parts.append("</g>")
    canvas.add("\n".join(parts), layer="nodes")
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


# ---------------------------------------------------------------------------
# 4. Native Typeset Equations via HTML5/MathML <foreignObject> (Chrome PDF)
# ---------------------------------------------------------------------------
_SIMPLE_GREEK = {
    r"\alpha": "α", r"\beta": "β", r"\gamma": "γ", r"\delta": "δ", r"\epsilon": "ϵ",
    r"\varepsilon": "ε", r"\zeta": "ζ", r"\eta": "η", r"\theta": "θ", r"\kappa": "κ",
    r"\lambda": "λ", r"\mu": "μ", r"\nu": "ν", r"\xi": "ξ", r"\pi": "π", r"\rho": "ρ",
    r"\sigma": "σ", r"\tau": "τ", r"\phi": "ϕ", r"\varphi": "φ", r"\chi": "χ",
    r"\psi": "ψ", r"\omega": "ω", r"\Gamma": "Γ", r"\Delta": "Δ", r"\Theta": "Θ",
    r"\Lambda": "Λ", r"\Xi": "Ξ", r"\Pi": "Π", r"\Sigma": "∑", r"\Phi": "Φ",
    r"\Psi": "Ψ", r"\Omega": "Ω", r"\ell": "ℓ",
    r"\times": "×", r"\div": "÷", r"\cdot": "·", r"\odot": "⊙", r"\oplus": "⊕", r"\ominus": "⊖",
    r"\otimes": "⊗", r"\pm": "±", r"\nabla": "∇", r"\partial": "∂", r"\in": "∈",
    r"\notin": "∉", r"\emptyset": "∅", r"\varnothing": "∅", r"\sim": "∼", r"\simeq": "≃",
    r"\approx": "≈", r"\equiv": "≡", r"\propto": "∝", r"\le": "≤", r"\leq": "≤",
    r"\ge": "≥", r"\geq": "≥", r"\neq": "≠", r"\ne": "≠", r"\rightarrow": "→", r"\longrightarrow": "⟶",
    r"\to": "→", r"\leftarrow": "←", r"\leftrightarrow": "↔", r"\Rightarrow": "⇒", r"\Longrightarrow": "⟹",
    r"\top": "⊤", r"\bot": "⊥", r"\perp": "⊥", r"\infty": "∞", r"\int": "∫",
    r"\sum": "∑", r"\prod": "∏", r"\dots": "…", r"\cdots": "⋯", r"\ldots": "…",
    r"\mathbb{R}": "ℝ", r"\mathbb{C}": "ℂ", r"\mathbb{Z}": "ℤ", r"\mathbb{N}": "ℕ",
    r"\mathbb{E}": "𝔼", r"\mathcal{L}": "ℒ", r"\mathcal{F}": "ℱ", r"\mathcal{N}": "𝒩",
    r"\mathcal{P}": "𝒫", r"\mathcal{D}": "𝒟", r"\mathcal{H}": "ℋ", r"\mathcal{M}": "ℳ",
    r"\mathcal{O}": "𝒪", r"\mathcal{S}": "𝒮", r"\mathcal{T}": "𝒯",
}

_ROMAN_OPS = (
    "Softmax", "Sigmoid", "LayerNorm", "GELU", "SiLU", "ReLU", "Conv", "Prox", "Proj",
    "softmax", "sigmoid", "exp", "ln", "log", "sin", "cos", "tan", "tanh", "max", "min", "sup", "inf", "arg",
)


def latex_line_to_html_math(expr: str) -> str:
    """Convert common CV LaTeX equations (fractions, roots, overbars, hats, bold, upright ops, color) to HTML/CSS math."""
    s = expr.strip()
    s = re.sub(r"\\(?:qquad|quad|;|,|:)", " ", s)
    s = s.replace(r"\!", "").replace(r"\ ", " ")
    s = re.sub(r"\\(?:left|right)\s*(?=[\(\)\[\]\{\}\|\.])", "", s)
    s = s.replace(r"\{", "(").replace(r"\}", ")")

    for k in sorted(_SIMPLE_GREEK.keys(), key=len, reverse=True):
        sym = _SIMPLE_GREEK[k]
        if k[-1].isalpha():
            s = re.sub(rf"{re.escape(k)}(?![A-Za-z])", lambda _, v=sym: v, s)
        else:
            s = s.replace(k, sym)

    s = html.escape(s, quote=False)

    # Standard LaTeX upright math operators (\exp, \ln, \sin, \cos, \tanh, \Softmax, ...)
    for op in _ROMAN_OPS:
        s = re.sub(
            rf"\\{op}\b",
            rf'<span style="font-style:normal;">{op}</span>',
            s,
        )

    # Iteratively expand innermost macros (\color, \mathbf, \text, \bar, \hat, \tilde, \sqrt, _{}, ^{}, \frac)
    frac_html = (
        r'<span style="display:inline-flex;flex-direction:column;vertical-align:middle;'
        r'text-align:center;font-size:0.86em;line-height:1.05;margin:0 2px;">'
        r'<span style="border-bottom:1px solid currentColor;padding:0 2px;">\1</span>'
        r'<span style="padding:0 2px;">\2</span></span>'
    )
    sqrt_html = (
        r'<span style="font-style:normal;">√</span>'
        r'<span style="border-top:0.95px solid currentColor;padding:0 1.5px;">\1</span>'
    )
    bar_html = (
        r'<span style="display:inline-block;border-top:1.05px solid currentColor;'
        r'line-height:0.92;padding-top:1px;">\1</span>'
    )
    for _ in range(4):
        prev = s
        s = re.sub(
            r"\\color\{([#A-Za-z0-9]+)\}\{([^{}]+)\}",
            r'<span style="color:\1;font-weight:700;">\2</span>',
            s,
        )
        s = re.sub(r"\\mathbf\{([^{}]+)\}", r'<b style="font-style:normal;">\1</b>', s)
        s = re.sub(r"\\(?:boldsymbol|bm)\{([^{}]+)\}", r"<b>\1</b>", s)
        s = re.sub(
            r"\\(?:text|textrm|textbf|mathrm|mathsf|operatorname)\{([^{}]+)\}",
            r'<span style="font-style:normal;">\1</span>',
            s,
        )
        s = re.sub(r"\\(?:mathcal|mathbb)\{([^{}]+)\}", r"\1", s)
        s = re.sub(r"\\(?:bar|overline)\{([^{}]+)\}", bar_html, s)
        s = re.sub(r"\\(?:hat|widehat)\{([^{}]+)\}", r"\1&#770;", s)
        s = re.sub(r"\\(?:tilde|widetilde)\{([^{}]+)\}", r"\1&#771;", s)
        s = re.sub(r"\\sqrt\{([^{}]+)\}", sqrt_html, s)
        s = re.sub(r"_\{([^{}]+)\}", r'<sub style="font-size:0.76em;font-style:normal;">\1</sub>', s)
        s = re.sub(r"\^\{([^{}]+)\}", r'<sup style="font-size:0.76em;font-style:normal;">\1</sup>', s)
        s = re.sub(r"_([A-Za-z0-9α-ωΑ-Ω⊤⊥])", r'<sub style="font-size:0.76em;font-style:normal;">\1</sub>', s)
        s = re.sub(r"\^([A-Za-z0-9α-ωΑ-Ω⊤⊥\+\-])", r'<sup style="font-size:0.76em;font-style:normal;">\1</sup>', s)
        s = re.sub(r"\\(?:d|t)?frac\{([^{}]+)\}\{([^{}]+)\}", frac_html, s)
        if s == prev:
            break
    return s


def rich_math(
    canvas: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    lines: Union[str, Sequence[str]],
    font_pt: float = 7.4,
    color: str = "ink",
    bg: Optional[str] = None,
    border: Optional[str] = None,
    rx: float = 5.0,
    align: str = "center",
) -> Dict[str, Any]:
    """Render publication-grade multi-line / fractional / overbar equations via SVG ``<foreignObject>``.

    Headless Chrome lays out the HTML/CSS equation box with exact ``STIXGeneral`` /
    ``Times New Roman`` typography and exports 100% crisp vector glyphs into the PDF.
    """
    if bg and bg.lower() not in ("none", "transparent"):
        fill_hex = canvas.resolve_color(bg)
        st_hex = canvas.resolve_stroke(border) if border else canvas.theme.palette["ink"]
        st_attr = f' stroke="{html.escape(st_hex)}" stroke-width="1.05"' if st_hex.lower() != "none" else ""
        canvas.add(
            f'<rect class="cv-math-bg" x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'rx="{rx:.2f}" fill="{html.escape(fill_hex)}"{st_attr}/>',
            layer="nodes",
        )

    eq_lines = [lines] if isinstance(lines, str) else list(lines)
    rendered_rows = [
        f'<div style="white-space:nowrap;">{latex_line_to_html_math(ln)}</div>' for ln in eq_lines
    ]
    font_px = max(12.0, font_pt * 2.0)
    ink_hex = canvas.resolve_color(color)
    justify = {"left": "flex-start", "center": "center", "right": "flex-end"}.get(align, "center")

    fo_svg = (
        f'<foreignObject class="cv-rich-math" x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}">'
        f'<div xmlns="http://www.w3.org/1999/xhtml" '
        f'style="width:100%;height:100%;display:flex;flex-direction:column;'
        f'justify-content:center;align-items:{justify};'
        f"font-family:'Times New Roman','STIXGeneral',Georgia,serif;"
        f'font-size:{font_px:.2f}px;font-style:italic;line-height:1.28;color:{html.escape(ink_hex)};">'
        f'{"".join(rendered_rows)}'
        f"</div></foreignObject>"
    )
    canvas.add(fo_svg, layer="labels")
    return {
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "left": (x, y + h * 0.5),
        "right": (x + w, y + h * 0.5),
        "top": (x + w * 0.5, y),
        "bottom": (x + w * 0.5, y + h),
        "center": (x + w * 0.5, y + h * 0.5),
    }


__all__ = [
    "compute_feature_heatmap",
    "compute_fft_spectrum",
    "compute_highpass_residual",
    "compute_wavelet_subbands",
    "deformable_sampling_inset",
    "derive_pan_lrms_hrms",
    "encode_png_data_uri",
    "latex_line_to_html_math",
    "load_image_rgb",
    "load_sample_image",
    "multiscale_pool_strip",
    "perspective_image_slab",
    "real_image_tile",
    "render_numbered_patch_grid",
    "rich_math",
    "spectral_slab",
    "synthesize_test_scene",
    "wavelet_subband_stack",
]
