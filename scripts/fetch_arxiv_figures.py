#!/usr/bin/env python3
"""Extract reference architecture figures from local PDFs or arXiv papers into examples/.

Uses Python 3.9+ stdlib plus Poppler (`pdftoppm`) and optional ImageMagick (`magick` / `convert`)
for cropping, and idempotently registers extracted PNGs in `references/examples/INDEX.md`.

Usage:
    python3 fetch_arxiv_figures.py --pdf /path/to/paper.pdf --pages 2 --tag restormer_fig2 --venue CVPR --paradigm Restoration
    python3 fetch_arxiv_figures.py --arxiv 2111.09881 --pages 1,2 --tag restormer --venue CVPR --crop 1200x700+80+100
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

DEFAULT_OUT_DIR = Path(__file__).resolve().parent.parent / "references" / "examples"


def parse_pages(spec: str) -> list[int]:
    """Parse a 1-based page list like '1,3,5-7' into sorted unique page ints."""
    pages: set[int] = set()
    for token in spec.split(","):
        tok = token.strip()
        if not tok:
            continue
        if "-" in tok:
            parts = tok.split("-", 1)
            start, end = int(parts[0].strip()), int(parts[1].strip())
            if start < 1 or end < start:
                raise ValueError(f"Invalid page range: {tok!r}")
            pages.update(range(start, end + 1))
        else:
            p = int(tok)
            if p < 1:
                raise ValueError(f"Page number must be >= 1, got {p}")
            pages.add(p)
    if not pages:
        raise ValueError(f"No valid pages specified in {spec!r}")
    return sorted(pages)


def parse_crop_geometry(crop: str) -> str:
    """Normalize crop spec ('WxH+X+Y' or 'x,y,w,h') into ImageMagick 'WxH+X+Y'."""
    raw = crop.strip()
    if re.fullmatch(r"\d+x\d+[+-]\d+[+-]\d+", raw):
        return raw
    m = re.fullmatch(r"(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)", raw)
    if m:
        x, y, w, h = m.groups()
        return f"{w}x{h}+{x}+{y}"
    raise ValueError(
        f"Invalid crop geometry {crop!r}. Use 'WxH+X+Y' (e.g. '1200x700+80+100') or 'x,y,w,h'."
    )


def download_arxiv_pdf(arxiv_id: str, dest: Path, timeout: int = 45) -> Path:
    """Download an arXiv paper PDF to `dest`."""
    clean_id = re.sub(r"^arxiv:", "", arxiv_id.strip(), flags=re.IGNORECASE)
    if not re.fullmatch(r"[0-9A-Za-z._/-]+", clean_id):
        raise ValueError(f"Invalid arXiv identifier: {arxiv_id!r}")
    url = f"https://arxiv.org/pdf/{clean_id}.pdf"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "cv-architecture-diagram/1.0 (+local-research-reference-fetcher)"},
    )
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
    if not data.startswith(b"%PDF"):
        raise RuntimeError(f"Downloaded content from {url} is not a valid PDF.")
    dest.write_bytes(data)
    return dest


def _find_magick() -> list[str]:
    magick = shutil.which("magick")
    if magick:
        return [magick]
    convert = shutil.which("convert")
    if convert:
        return [convert]
    raise FileNotFoundError("ImageMagick ('magick' or 'convert') is required for --crop.")


def _sanitize_tag(tag: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9_-]+", "_", tag.strip()).strip("_")
    if not slug:
        raise ValueError(f"Invalid empty tag: {tag!r}")
    return slug if slug.startswith("ref_") else f"ref_{slug}"


def extract_pdf_pages(
    pdf_path: Path,
    pages: list[int],
    out_dir: Path,
    tag: str,
    dpi: int = 250,
    crop: str | None = None,
) -> list[Path]:
    """Render requested PDF pages as PNGs via pdftoppm and optionally crop via ImageMagick."""
    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        raise FileNotFoundError("pdftoppm not found; install poppler to extract PDF figures.")

    crop_geom = parse_crop_geometry(crop) if crop else None
    magick_cmd = _find_magick() if crop_geom else None

    out_dir.mkdir(parents=True, exist_ok=True)
    base_slug = _sanitize_tag(tag)
    outputs: list[Path] = []

    for page in pages:
        stem_name = base_slug if len(pages) == 1 else f"{base_slug}_p{page}"
        stem_path = out_dir / stem_name
        png_path = stem_path.with_suffix(".png")

        res = subprocess.run(
            [pdftoppm, "-png", "-r", str(dpi), "-f", str(page), "-l", str(page), "-singlefile", str(pdf_path), str(stem_path)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if res.returncode != 0 or not png_path.is_file():
            raise RuntimeError(f"pdftoppm failed on page {page} (rc={res.returncode}): {res.stderr}")

        if crop_geom and magick_cmd:
            r_crop = subprocess.run(
                [*magick_cmd, str(png_path), "-crop", crop_geom, "+repage", str(png_path)],
                capture_output=True,
                text=True,
                timeout=60,
            )
            if r_crop.returncode != 0:
                raise RuntimeError(f"ImageMagick crop failed on {png_path}: {r_crop.stderr}")

        outputs.append(png_path)

    return outputs


def _escape_md_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def append_index_entry(
    index_path: Path,
    filename: str,
    venue: str,
    paradigm: str,
    notes: str = "",
) -> bool:
    """Idempotently register a reference PNG row in `INDEX.md`.

    Returns True if a new row was appended, False if `filename` was already registered.
    """
    index_path.parent.mkdir(parents=True, exist_ok=True)
    if not index_path.is_file():
        index_path.write_text(
            "# Visual Reference Index\n\n"
            "| File | Venue | Paradigm | Notes |\n"
            "| :--- | :--- | :--- | :--- |\n",
            encoding="utf-8",
        )

    existing = index_path.read_text(encoding="utf-8")
    fname_clean = filename.strip()

    for line in existing.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [c.strip().strip("`") for c in stripped.strip("|").split("|")]
        if cells and cells[0] == fname_clean:
            return False

    row = (
        f"| `{_escape_md_cell(fname_clean)}` "
        f"| {_escape_md_cell(venue)} "
        f"| {_escape_md_cell(paradigm)} "
        f"| {_escape_md_cell(notes)} |\n"
    )
    prefix = "" if existing.endswith("\n") else "\n"
    index_path.write_text(existing + prefix + row, encoding="utf-8")
    return True


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--pdf", type=Path, help="Local PDF file path")
    src.add_argument("--arxiv", type=str, help="arXiv paper ID (e.g. 2111.09881)")

    ap.add_argument("--pages", type=str, default="1", help="1-based pages or ranges, e.g. '1,2' or '2-3'")
    ap.add_argument("--tag", type=str, required=True, help="Short descriptive slug for output filename")
    ap.add_argument("--venue", type=str, default="CVPR", help="Venue label for INDEX.md")
    ap.add_argument("--paradigm", type=str, default="General CV", help="Paradigm label for INDEX.md")
    ap.add_argument("--notes", type=str, default="", help="Optional notes for INDEX.md")
    ap.add_argument("--crop", type=str, default=None, help="Optional crop 'WxH+X+Y' or 'x,y,w,h' (requires magick)")
    ap.add_argument("--dpi", type=int, default=250, help="Extraction DPI (default: 250)")
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR, help="Destination directory for PNGs")
    ap.add_argument("--index", type=Path, default=None, help="Path to INDEX.md (default: <out-dir>/INDEX.md)")
    ap.add_argument("--no-index", action="store_true", help="Skip updating INDEX.md")
    args = ap.parse_args(argv)

    pages = parse_pages(args.pages)
    index_path = args.index or (args.out_dir / "INDEX.md")

    if args.arxiv:
        with tempfile.TemporaryDirectory(prefix="cv_arxiv_dl_") as tmp:
            tmp_pdf = Path(tmp) / "paper.pdf"
            download_arxiv_pdf(args.arxiv, tmp_pdf)
            outputs = extract_pdf_pages(tmp_pdf, pages, args.out_dir, args.tag, dpi=args.dpi, crop=args.crop)
            default_note = args.notes or f"Extracted from arXiv:{args.arxiv} (page {', '.join(map(str, pages))})"
    else:
        outputs = extract_pdf_pages(args.pdf, pages, args.out_dir, args.tag, dpi=args.dpi, crop=args.crop)
        default_note = args.notes or f"Extracted from {args.pdf.name} (page {', '.join(map(str, pages))})"

    for png in outputs:
        print(f"Saved: {png}")
        if not args.no_index:
            added = append_index_entry(index_path, png.name, args.venue, args.paradigm, default_note)
            status = "registered" if added else "already indexed"
            print(f"Index: {index_path} ({status}: {png.name})")

    return 0


if __name__ == "__main__":
    sys.exit(main())
