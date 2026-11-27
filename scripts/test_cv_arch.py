"""Unified unittest suite for cv-architecture-diagram.

Combines all unit tests from ``test_core`` (themes, 30 icons, ArchCanvas) and
``test_primitives`` (13 CV tensor/domain primitives, static SVG auditor,
arXiv/PDF harvester), plus end-to-end Chrome headless strict PDF/PNG render
tests verifying exact venue print widths via ``pdfinfo`` across CVPR, ICML,
and NeurIPS, and strict static-audit verification of all 6 golden specimens.

Run with:
    python3 -m unittest scripts/test_cv_arch.py -v
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

# Re-export all core and primitive test suites for unified unittest discovery
from test_core import TestCanvas, TestIcons, TestThemes  # noqa: F401, E402
from test_primitives import TestRenderAuditAndFetch, TestTensors  # noqa: F401, E402


def _read_pdfinfo_size_and_pages(pdf_path: Path) -> tuple[int, float, float]:
    pdfinfo = shutil.which("pdfinfo")
    if not pdfinfo:
        raise unittest.SkipTest("pdfinfo not installed")
    res = subprocess.run([pdfinfo, str(pdf_path)], capture_output=True, text=True, timeout=30)
    if res.returncode != 0:
        raise AssertionError(f"pdfinfo failed: {res.stderr}")
    m_pages = re.search(r"Pages:\s+(\d+)", res.stdout)
    m_size = re.search(r"Page size:\s+([0-9.]+)\s+x\s+([0-9.]+)\s+pts", res.stdout)
    if not m_pages or not m_size:
        raise AssertionError(f"Unexpected pdfinfo output:\n{res.stdout}")
    return int(m_pages.group(1)), float(m_size.group(1)), float(m_size.group(2))


class TestEndToEndStrictRender(unittest.TestCase):
    """End-to-end Chrome headless -> PDF -> pdfinfo -> pdftoppm strict tests."""

    def test_strict_render_exact_pdf_widths_across_venues(self):
        from canvas import ArchCanvas
        from render_and_audit import main as render_main
        import tensors as T
        from themes import get_width_pt

        cases = [
            ("cvpr", "double", 495.0, 150.0),
            ("icml", "double", 486.0, 150.0),
            ("neurips", "full", 396.0, 145.0),
            ("tpami", "double", 515.5, 150.0),
            ("tgrs", "single", 252.0, 135.0),
        ]

        with tempfile.TemporaryDirectory(prefix="cv_arch_e2e_") as tmp:
            tmp_dir = Path(tmp)
            for venue, layout, expected_w_pt, height_pt in cases:
                with self.subTest(venue=venue, layout=layout):
                    self.assertAlmostEqual(get_width_pt(venue, layout), expected_w_pt, places=2)
                    c = ArchCanvas(venue=venue, layout=layout, height_pt=height_pt)
                    c.label(20, 26, f"{venue.upper()} ({layout}) E2E Check", font_pt=8.5, anchor="start", bold=True)
                    img = T.image_card(c, 22, 56, 52, 52, proxy="pan", caption="PAN")
                    mod = c.trapezoid_box(
                        102,
                        56,
                        84,
                        52,
                        direction="right",
                        label="Encoder",
                        role="primary" if venue == "neurips" else "sky",
                        white_card=(venue == "tpami"),
                        hero=True,
                        status="trainable" if venue == "neurips" else "frozen",
                        font_pt=7.2,
                    )
                    cube = T.grid_cube_3d(c, 218, 60, w=44, h=44, depth=14, rows=3, cols=3, slices=3, color="mint")
                    c.arrow([img["right"], mod["left"]], style="flow")
                    c.arrow([mod["right"], cube["left"]], style="skip_thick")
                    if c.w >= 700.0:
                        bow = c.bowtie_box(316, 56, 86, 52, label="UNet", role="peach", font_pt=7.2)
                        c.arrow([cube["right"], bow["left"]], style="init")

                    svg_path = tmp_dir / f"{venue}_{layout}.svg"
                    pdf_path = tmp_dir / f"{venue}_{layout}.pdf"
                    png_path = tmp_dir / f"{venue}_{layout}.png"
                    c.save(svg_path)

                    rc = render_main(
                        [
                            str(svg_path),
                            "--venue",
                            venue,
                            "--layout",
                            layout,
                            "--out-pdf",
                            str(pdf_path),
                            "--out-png",
                            str(png_path),
                            "--dpi",
                            "150",
                            "--strict",
                        ]
                    )
                    self.assertEqual(rc, 0, f"Strict render failed for {venue}/{layout}")
                    self.assertTrue(pdf_path.is_file())
                    self.assertTrue(png_path.is_file())
                    self.assertGreater(png_path.stat().st_size, 1024)

                    pages, pdf_w, pdf_h = _read_pdfinfo_size_and_pages(pdf_path)
                    self.assertEqual(pages, 1)
                    self.assertAlmostEqual(pdf_w, expected_w_pt, delta=1.0)
                    self.assertAlmostEqual(pdf_h, height_pt, delta=1.0)

    def test_api_catalog_specimens_pass_strict_static_audit_and_exist(self):
        import build_specimens as B
        from render_and_audit import audit_svg
        from themes import get_width_pt

        self.assertEqual([s[0] for s in B.SPECIMENS], ["specimen_icons", "specimen_tensors"])
        for name, venue, layout, builder in B.SPECIMENS:
            with self.subTest(specimen=name):
                canvas = builder()
                width_pt = get_width_pt(venue, layout)
                self.assertAlmostEqual(canvas.width_pt, width_pt, places=2)
                root = ET.fromstring(canvas.to_svg())
                report = audit_svg(root, width_pt=width_pt)
                self.assertEqual(report["tiny_texts"], [], f"{name} tiny_texts: {report['tiny_texts']}")
                self.assertEqual(report["heavy_black_cards"], [], f"{name} heavy_black_cards")
                self.assertEqual(report["out_of_bounds"], [], f"{name} out_of_bounds: {report['out_of_bounds']}")
                self.assertTrue(report["passed"], f"{name} audit warnings: {report['warnings']}")

                png_path = B.EXAMPLES_DIR / f"{name}.png"
                self.assertTrue(png_path.is_file(), f"Missing rendered catalog PNG: {png_path}")
                self.assertGreater(png_path.stat().st_size, 10_000)

        # Ensure no synthetic AI-drawn framework mockups remain in references/examples/
        for forbidden in (
            "ref_cvpr_pansharpening.png",
            "ref_iccv_ivf_fusion.png",
            "ref_neurips_sr_diffusion.png",
            "ref_icml_mtf_unet.png",
        ):
            self.assertFalse((B.EXAMPLES_DIR / forbidden).exists(), f"Synthetic mockup still exists: {forbidden}")


if __name__ == "__main__":
    unittest.main()
