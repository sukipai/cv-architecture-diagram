"""Unit tests for tensors.py, render_and_audit.py, and fetch_arxiv_figures.py."""
from __future__ import annotations

import base64
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

# Minimal valid 1x1 RGB PNG (67 bytes) for Base64 image_card embedding tests.
_TINY_PNG_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


class TestTensors(unittest.TestCase):
    def test_all_13_primitives_render_valid_svg_and_anchors(self):
        from canvas import ArchCanvas
        from render_and_audit import audit_svg
        import tensors as T

        c = ArchCanvas(venue="cvpr", layout="double", height_pt=360)
        a_cube = T.cuboid_3d(c, 30, 40, 26, 72, depth=14, color="sky", label="F_1", dims="H×W×C")
        a_stack = T.feature_stack(c, 100, 45, 42, 54, count=4, color="mint", label="LRMS")
        a_enc = T.unet_pyramid(c, 190, 35, stages=3, mode="encoder", color="sky")
        a_dec = T.unet_pyramid(c, 330, 35, stages=3, mode="decoder", color="peach")
        a_fft = T.freq_spectrum_card(c, 470, 40, 56, 56, mode="fft", label="FFT")
        a_dwt = T.freq_spectrum_card(c, 540, 40, 56, 56, mode="wavelet", label="DWT")
        a_hp = T.freq_spectrum_card(c, 610, 40, 56, 56, mode="highpass", label="HP")
        a_cw = T.channel_weights(c, 690, 40, 18, 60, bars=6, color="accent", label="CA")
        a_mtf = T.blur_kernel_card(c, 740, 40, size=48, mode="mtf", label="MTF")
        a_ps = T.blur_kernel_card(c, 810, 40, size=48, mode="pixel_shuffle", label="PS ×2")
        a_pg = T.patch_grid(c, 30, 180, size=60, rows=4, cols=4, highlight=[(1, 1), (1, 2)])
        a_mg = T.masked_grid(c, 110, 180, size=60, rows=4, cols=4, mask_indices=[(0, 1), (2, 2)])
        a_tok = T.token_strip(c, 200, 195, count=6, cls_token=True)
        a_iso = T.isometric_grid(c, 340, 205, rows=4, cols=4, highlight_region=(1, 1, 3, 3, "#D7E8FF"))
        a_att = T.attention_matrix(c, 500, 180, size=60, n=5, mode="diagonal")
        a_noi = T.noise_map(c, 590, 180, 56, 56, seed=7, label="x_T")
        a_img = T.image_card(c, 680, 180, 56, 56, proxy="pan", caption="PAN")
        a_lrms = T.image_card(c, 760, 180, 56, 56, proxy="lrms", stacked=3, caption="LRMS")
        a_gcube = T.grid_cube_3d(c, 850, 180, w=48, h=48, depth=18, rows=3, cols=3, slices=3, label="X_in", dims="H×W×C")
        a_zoom = T.zoom_callout(c, a_cube, {"x": 30, "y": 290, "w": 220, "h": 90}, color="accent")

        all_anchors = (
            a_cube, a_stack, a_enc, a_dec, a_fft, a_dwt, a_hp, a_cw,
            a_mtf, a_ps, a_pg, a_mg, a_tok, a_iso, a_att, a_noi, a_img, a_lrms, a_gcube, a_zoom,
        )
        for a in all_anchors:
            for k in ("left", "right", "top", "bottom", "center", "x", "y", "w", "h"):
                self.assertIn(k, a)
        self.assertEqual(len(a_enc["stage_anchors"]), 3)
        self.assertEqual(len(a_dec["stage_anchors"]), 3)
        for corner in ("tl", "tr", "br", "bl"):
            self.assertIn(corner, a_iso)

        svg_text = c.to_svg()
        root = ET.fromstring(svg_text)
        self.assertEqual(root.tag.split("}")[-1], "svg")

        report = audit_svg(root, width_pt=495.0)
        self.assertEqual(report["tiny_texts"], [], f"Unexpected tiny_texts: {report['tiny_texts']}")
        self.assertEqual(report["heavy_black_cards"], [])
        self.assertEqual(report["out_of_bounds"], [], f"Unexpected out_of_bounds: {report['out_of_bounds']}")
        self.assertTrue(report["passed"])

    def test_variants_and_image_card_proxies_and_base64(self):
        from canvas import ArchCanvas
        import tensors as T

        c = ArchCanvas(venue="icml", layout="double", height_pt=240)
        px = 20
        for proxy in ("pan", "lrms", "hrms", "ir", "vi", "sr_hr", "sr_lr"):
            anc = T.image_card(c, px, 30, 52, 52, proxy=proxy, stacked=(2 if proxy in ("lrms", "hrms") else 0), caption=proxy.upper())
            self.assertIn("center", anc)
            px += 78

        with tempfile.TemporaryDirectory() as tmp:
            img_file = Path(tmp) / "sample.png"
            img_file.write_bytes(base64.b64decode(_TINY_PNG_B64))
            anc_real = T.image_card(c, 600, 30, 52, 52, img_path=img_file, stacked=2, caption="Real")
            self.assertIn("right", anc_real)

        T.blur_kernel_card(c, 20, 140, size=48, mode="gaussian", label="Gauss")
        T.attention_matrix(c, 90, 140, size=56, n=4, mode="causal", label="Causal")
        T.attention_matrix(c, 170, 140, size=56, n=4, mode="full", label="Full")
        T.channel_weights(c, 250, 150, 64, 24, bars=6, vertical=False, label="SE")
        T.token_strip(c, 340, 130, count=4, cell_w=24, cell_h=12, cls_token=True, vertical=True)

        src = {"x": 500, "y": 200, "w": 40, "h": 30}
        self.assertEqual(T.zoom_callout(c, src, {"x": 460, "y": 280, "w": 120, "h": 60})["direction"], "down")
        self.assertEqual(T.zoom_callout(c, src, {"x": 460, "y": 110, "w": 120, "h": 50})["direction"], "up")
        self.assertEqual(T.zoom_callout(c, src, {"x": 600, "y": 180, "w": 100, "h": 70})["direction"], "right")
        self.assertEqual(T.zoom_callout(c, src, {"x": 380, "y": 180, "w": 80, "h": 70})["direction"], "left")

        svg_text = c.to_svg()
        self.assertIn("data:image/png;base64,", svg_text)
        ET.fromstring(svg_text)

    def test_invalid_modes_raise_value_error(self):
        from canvas import ArchCanvas
        import tensors as T

        c = ArchCanvas(venue="cvpr", height_pt=120)
        with self.assertRaises(ValueError):
            T.unet_pyramid(c, 10, 10, mode="invalid")
        with self.assertRaises(ValueError):
            T.freq_spectrum_card(c, 10, 10, 40, 40, mode="invalid")
        with self.assertRaises(ValueError):
            T.blur_kernel_card(c, 10, 10, mode="invalid")
        with self.assertRaises(ValueError):
            T.attention_matrix(c, 10, 10, mode="invalid")
        with self.assertRaises(ValueError):
            T.image_card(c, 10, 10, 40, 40, proxy="unknown_modality")


class TestRenderAuditAndFetch(unittest.TestCase):
    def test_audit_flags_tiny_text_black_box_and_overflow(self):
        from render_and_audit import audit_svg

        bad_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 990 300">
          <rect x="20" y="20" width="160" height="80" fill="#DDEEFF" stroke="#000000" stroke-width="3.0"/>
          <text x="50" y="60" font-size="9">TooTiny</text>
          <rect x="950" y="20" width="80" height="40" fill="#EEEEEE"/>
        </svg>"""
        report = audit_svg(ET.fromstring(bad_svg), width_pt=495.0)
        self.assertGreaterEqual(len(report["tiny_texts"]), 1)
        self.assertGreaterEqual(len(report["heavy_black_cards"]), 1)
        self.assertGreaterEqual(len(report["out_of_bounds"]), 1)
        self.assertFalse(report["passed"])

    def test_audit_ignores_defs_and_clippath_and_handles_transforms(self):
        from render_and_audit import audit_svg

        clean_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 990 300">
          <defs>
            <clipPath id="c1"><rect x="-50" y="-50" width="1200" height="400"/></clipPath>
            <rect id="tpl" x="950" y="0" width="200" height="100" fill="#DDD" stroke="#000" stroke-width="4"/>
          </defs>
          <g transform="translate(100, 100)">
            <rect x="0" y="0" width="120" height="50" rx="8" fill="#D7E8FF" stroke="none"/>
            <text x="60" y="25" font-size="14" transform="rotate(-90 60 25)">Vertical</text>
          </g>
        </svg>"""
        report = audit_svg(ET.fromstring(clean_svg), width_pt=495.0)
        self.assertEqual(report["tiny_texts"], [])
        self.assertEqual(report["heavy_black_cards"], [])
        self.assertEqual(report["out_of_bounds"], [])
        self.assertTrue(report["passed"])

    def test_index_registration_helper_idempotent(self):
        from fetch_arxiv_figures import append_index_entry

        with tempfile.TemporaryDirectory() as tmp:
            idx = Path(tmp) / "INDEX.md"
            idx.write_text("# Index\n\n| File | Venue | Paradigm | Notes |\n|---|---|---|---|\n", encoding="utf-8")
            added1 = append_index_entry(idx, "ref_test.png", "CVPR", "Pansharpening", "Test entry")
            added2 = append_index_entry(idx, "ref_test.png", "CVPR", "Pansharpening", "Duplicate entry")
            self.assertTrue(added1)
            self.assertFalse(added2)
            txt = idx.read_text(encoding="utf-8")
            self.assertEqual(txt.count("ref_test.png"), 1)
            self.assertIn("Pansharpening", txt)

    def test_parse_pages_and_crop_geometry(self):
        from fetch_arxiv_figures import parse_crop_geometry, parse_pages

        self.assertEqual(parse_pages("1,3,5-7,3"), [1, 3, 5, 6, 7])
        self.assertEqual(parse_crop_geometry("1200x700+80+100"), "1200x700+80+100")
        self.assertEqual(parse_crop_geometry("80,100,1200,700"), "1200x700+80+100")
        with self.assertRaises(ValueError):
            parse_pages("0")
        with self.assertRaises(ValueError):
            parse_crop_geometry("bad_crop")

    def test_grid_cube_3d_variants_and_anchors(self):
        from canvas import ArchCanvas
        from render_and_audit import audit_svg
        import tensors as T

        c = ArchCanvas(venue="tgrs", layout="double", height_pt=200)
        g1 = T.grid_cube_3d(c, 40, 60, w=48, h=48, depth=18, rows=3, cols=3, slices=3, label="X_in", dims="H×W×C")
        g2 = T.grid_cube_3d(
            c, 160, 60, w=44, h=44, depth=14, rows=2, cols=2, slices=4,
            palette=["sky", "mint", "lavender", "peach"], label="Split",
        )
        g3 = T.grid_cube_3d(c, 280, 60, w=40, h=40, depth=12, rows=3, cols=3, slices=2, palette=["peach"])
        for g in (g1, g2, g3):
            for k in ("left", "right", "top", "bottom", "center", "x", "y", "w", "h", "front_box"):
                self.assertIn(k, g)
        root = ET.fromstring(c.to_svg())
        report = audit_svg(root, width_pt=c.width_pt)
        self.assertTrue(report["passed"], f"Unexpected audit issues: {report['warnings']}")

    def test_cli_eight_venues_audit_only_strict_exit_codes(self):
        from render_and_audit import main as audit_main
        from themes import VENUE_LAYOUTS, get_width_pt

        expected_venues = {"cvpr", "iccv", "eccv", "neurips", "icml", "iclr", "tpami", "tgrs"}
        self.assertTrue(expected_venues.issubset(set(VENUE_LAYOUTS.keys())))

        with tempfile.TemporaryDirectory() as tmp:
            for venue in sorted(expected_venues):
                vw = get_width_pt(venue) * 2.0
                p_good = Path(tmp) / f"good_{venue}.svg"
                p_good.write_text(
                    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw:.1f} 200">'
                    f'<rect x="20" y="20" width="120" height="50" rx="5" fill="#D7E8FF" stroke="none"/>'
                    f'<text x="80" y="45" font-size="14">Clean</text></svg>',
                    encoding="utf-8",
                )
                self.assertEqual(
                    audit_main([str(p_good), "--venue", venue, "--audit-only", "--strict"]),
                    0,
                    f"Expected strict audit pass for venue={venue}",
                )

            vw_tpami = get_width_pt("tpami") * 2.0
            p_bad = Path(tmp) / "bad_tpami.svg"
            p_bad.write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw_tpami:.1f} 200">'
                f'<text x="80" y="45" font-size="9">Tiny</text></svg>',
                encoding="utf-8",
            )
            self.assertEqual(audit_main([str(p_bad), "--venue", "tpami", "--audit-only", "--strict"]), 1)

            vw_tgrs_s = get_width_pt("tgrs", "single") * 2.0
            p_tgrs_s = Path(tmp) / "good_tgrs_single.svg"
            p_tgrs_s.write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw_tgrs_s:.1f} 200">'
                f'<rect x="20" y="20" width="120" height="50" rx="5" fill="#D7E8FF" stroke="none"/>'
                f'<text x="80" y="45" font-size="14">Clean</text></svg>',
                encoding="utf-8",
            )
            self.assertEqual(
                audit_main([str(p_tgrs_s), "--venue", "tgrs", "--layout", "single", "--audit-only", "--strict"]),
                0,
            )

    def test_de_ai_audit_checks_and_cli_flag(self):
        from canvas import ArchCanvas
        from icons import render_icon
        from render_and_audit import audit_svg, main as audit_main
        import tensors as T

        # 1. Nested dashed containers (depth=2) vs side-by-side single-level dashed containers
        c_nested = ArchCanvas(venue="cvpr", layout="double", height_pt=140)
        c_nested.stage_group(20, 20, 400, 180, title="Outer")
        c_nested.stage_group(40, 55, 360, 120, title="Inner")
        rep_nested = audit_svg(ET.fromstring(c_nested.to_svg()), width_pt=c_nested.width_pt, de_ai=True)
        self.assertEqual(rep_nested["max_dashed_depth"], 2)
        self.assertEqual(len(rep_nested["nested_dashed_containers"]), 1)
        self.assertFalse(rep_nested["passed"])

        c_flat = ArchCanvas(venue="cvpr", layout="double", height_pt=140)
        c_flat.stage_group(20, 20, 220, 160, title="Stage A")
        c_flat.stage_group(260, 20, 220, 160, title="Stage B")
        rep_flat = audit_svg(ET.fromstring(c_flat.to_svg()), width_pt=c_flat.width_pt, de_ai=True)
        self.assertEqual(rep_flat["max_dashed_depth"], 1)
        self.assertEqual(rep_flat["nested_dashed_containers"], [])
        self.assertTrue(rep_flat["passed"])

        # 2. >2 chromatic accent hues on text/arrows vs <=2 muted accents + charcoal ink
        c_rainbow = ArchCanvas(venue="cvpr", layout="double", height_pt=120)
        c_rainbow.arrow([(30, 50), (150, 50)], color="#2563EB", label="Blue")
        c_rainbow.arrow([(180, 50), (300, 50)], color="#DC2626", label="Red")
        c_rainbow.arrow([(330, 50), (450, 50)], color="#16A34A", label="Green")
        rep_rain = audit_svg(ET.fromstring(c_rainbow.to_svg()), width_pt=c_rainbow.width_pt, de_ai=True)
        self.assertGreater(len(rep_rain["accent_colors_used"]), 2)
        self.assertFalse(rep_rain["passed"])

        c_restrained = ArchCanvas(venue="cvpr", layout="double", height_pt=120)
        c_restrained.arrow([(30, 50), (150, 50)], color="ink", label="Main")
        c_restrained.arrow([(180, 50), (300, 50)], color="accent", label="Aux")
        c_restrained.arrow([(330, 50), (450, 50)], color="accent2", label="Skip")
        rep_rest = audit_svg(ET.fromstring(c_restrained.to_svg()), width_pt=c_restrained.width_pt, de_ai=True)
        self.assertLessEqual(len(rep_rest["accent_colors_used"]), 2)
        self.assertTrue(rep_rest["passed"], f"Unexpected warnings: {rep_rest['warnings']}")

        # 3. >3 circular Web-UI badge icons vs <=3
        c_badges = ArchCanvas(venue="cvpr", layout="double", height_pt=120)
        for i, name in enumerate(("snowflake", "flame", "fft", "wavelet")):
            c_badges.add(render_icon(name, x=30 + i * 50, y=40, size=24, variant="badge"), layer="nodes")
        rep_badges = audit_svg(ET.fromstring(c_badges.to_svg()), width_pt=c_badges.width_pt, de_ai=True)
        self.assertEqual(rep_badges["web_badge_icon_count"], 4)
        self.assertFalse(rep_badges["passed"])

        c_few = ArchCanvas(venue="cvpr", layout="double", height_pt=120)
        for i, name in enumerate(("snowflake", "flame", "lock")):
            c_few.add(render_icon(name, x=30 + i * 50, y=40, size=24, variant="badge"), layer="nodes")
        rep_few = audit_svg(ET.fromstring(c_few.to_svg()), width_pt=c_few.width_pt, de_ai=True)
        self.assertEqual(rep_few["web_badge_icon_count"], 3)
        self.assertTrue(rep_few["passed"])

        # 4. Synthetic vector image_card proxy vs real embedded image + CLI --de-ai gate
        c_proxy = ArchCanvas(venue="cvpr", layout="double", height_pt=120)
        T.image_card(c_proxy, 40, 40, 60, 60, proxy="pan", caption="PAN")
        rep_proxy = audit_svg(ET.fromstring(c_proxy.to_svg()), width_pt=c_proxy.width_pt, de_ai=True)
        self.assertEqual(rep_proxy["vector_proxy_count"], 1)
        self.assertFalse(rep_proxy["passed"])

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            img_file = tmp_dir / "real_pan.png"
            img_file.write_bytes(base64.b64decode(_TINY_PNG_B64))
            c_real = ArchCanvas(venue="cvpr", layout="double", height_pt=120)
            T.image_card(c_real, 40, 40, 60, 60, img_path=img_file, caption="PAN")
            rep_real = audit_svg(ET.fromstring(c_real.to_svg()), width_pt=c_real.width_pt, de_ai=True)
            self.assertEqual(rep_real["vector_proxy_count"], 0)
            self.assertTrue(rep_real["passed"], f"Unexpected warnings: {rep_real['warnings']}")

            proxy_svg = tmp_dir / "proxy.svg"
            c_proxy.save(proxy_svg)
            # Without --de-ai, strict checks only hard print/geometry -> passes (0)
            self.assertEqual(audit_main([str(proxy_svg), "--venue", "cvpr", "--audit-only", "--strict"]), 0)
            # With --de-ai, strict catches synthetic vector proxy -> fails (1)
            self.assertEqual(
                audit_main([str(proxy_svg), "--venue", "cvpr", "--audit-only", "--strict", "--de-ai"]),
                1,
            )


if __name__ == "__main__":
    unittest.main()
