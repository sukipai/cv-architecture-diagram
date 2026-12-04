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
    def test_all_12_primitives_render_valid_svg_and_anchors(self):
        from canvas import ArchCanvas
        from render_and_audit import audit_svg
        import tensors as T

        c = ArchCanvas(venue="cvpr", layout="double", height_pt=360)
        a_cube = T.cuboid_3d(c, 30, 40, 26, 72, depth=14, color="sky", label="F_1", dims="H×W×C")
        a_stack = T.feature_stack(c, 100, 45, 42, 54, count=4, color="mint", label="LRMS")
        a_enc = T.unet_pyramid(c, 190, 35, stages=3, mode="encoder", color="sky")
        a_dec = T.unet_pyramid(c, 330, 35, stages=3, mode="decoder", color="peach")
        a_cw = T.channel_weights(c, 500, 40, 18, 60, bars=6, color="accent", label="CA")
        a_pg = T.patch_grid(c, 30, 180, size=60, rows=4, cols=4, highlight=[(1, 1), (1, 2)])
        a_mg = T.masked_grid(c, 110, 180, size=60, rows=4, cols=4, mask_indices=[(0, 1), (2, 2)])
        a_tok = T.token_strip(c, 200, 195, count=6, cls_token=True)
        a_iso = T.isometric_grid(c, 340, 205, rows=4, cols=4, highlight_region=(1, 1, 3, 3, "#D7E8FF"))
        a_att = T.attention_matrix(c, 500, 180, size=60, n=5, mode="diagonal")
        a_img = T.image_card(c, 600, 180, 56, 56, proxy="pan", caption="PAN")
        a_lrms = T.image_card(c, 690, 180, 56, 56, proxy="lrms", stacked=3, caption="LRMS")
        a_gcube = T.grid_cube_3d(c, 790, 180, w=48, h=48, depth=18, rows=3, cols=3, slices=3, label="X_in", dims="H×W×C")
        a_zoom = T.zoom_callout(c, a_cube, {"x": 30, "y": 290, "w": 220, "h": 90}, color="accent")

        all_anchors = (
            a_cube, a_stack, a_enc, a_dec, a_cw,
            a_pg, a_mg, a_tok, a_iso, a_att, a_img, a_lrms, a_gcube, a_zoom,
        )
        for a in all_anchors:
            for k in ("left", "right", "top", "bottom", "center", "x", "y", "w", "h"):
                self.assertIn(k, a)
        self.assertEqual(len(a_enc["stage_anchors"]), 3)
        self.assertEqual(len(a_dec["stage_anchors"]), 3)
        for corner in ("tl", "tr", "br", "bl"):
            self.assertIn(corner, a_iso)

        svg_text = c.to_svg()
        self.assertNotIn("cv-image-proxy", svg_text)
        root = ET.fromstring(svg_text)
        self.assertEqual(root.tag.split("}")[-1], "svg")

        report = audit_svg(root, width_pt=495.0)
        self.assertEqual(report["tiny_texts"], [], f"Unexpected tiny_texts: {report['tiny_texts']}")
        self.assertEqual(report["heavy_black_cards"], [])
        self.assertEqual(report["out_of_bounds"], [], f"Unexpected out_of_bounds: {report['out_of_bounds']}")
        self.assertEqual(report["vector_proxy_count"], 0)
        self.assertTrue(report["passed"], f"Unexpected warnings: {report['warnings']}")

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

        # 1. Authentic 2-level dashed containers + thin #14171A ink borders + 3+ semantic colors MUST PASS!
        c_authentic = ArchCanvas(venue="tgrs", layout="double", height_pt=128, style="classic_ink")
        c_authentic.stage_group(20, 15, 990, 210, title="Macro Pipeline", fill="mat_cream")
        c_authentic.tabbed_group(38, 48, 300, 145, title="HFEM", role="sky", tab_style="top_banner")
        c_authentic.tabbed_group(364, 48, 300, 145, title="LFMM", role="peach", tab_style="top_banner")
        s1 = c_authentic.layer_stack(60, 92, [("Conv", "mint"), ("Sigmoid", "lavender"), ("CA", "sky")], strip_w=40, strip_h=80)
        op1 = c_authentic.op_node(250, 132, "*", r=10.0)
        c_authentic.arrow([s1["right"], op1["left"]])
        s2 = c_authentic.layer_stack(386, 92, [("Norm", "lavender"), ("SSM", "peach"), ("MLP", "sky")], strip_w=40, strip_h=80)
        op2 = c_authentic.op_node(576, 132, "+", r=10.0)
        c_authentic.arrow([s2["right"], op2["left"]])
        c_authentic.legend_card(696, 62, 290, [("+", "Add"), ("*", "Gate"), ("sky", "HFEM"), ("peach", "LFMM")], cols=2)
        c_authentic.arrow([(338, 115), (364, 115)], color="#1D5FA7", label="Blue")
        c_authentic.arrow([(338, 145), (364, 145)], color="#D96B27", label="Orange")
        c_authentic.arrow([(338, 175), (364, 175)], color="#C92A2A", label="Crimson")
        rep_auth = audit_svg(ET.fromstring(c_authentic.to_svg()), width_pt=c_authentic.width_pt, de_ai=True)
        self.assertEqual(rep_auth["max_dashed_depth"], 2)
        self.assertEqual(rep_auth["nested_dashed_containers"], [])
        self.assertEqual(rep_auth["heavy_black_cards"], [])
        self.assertTrue(rep_auth["passed"], f"Authentic CV hierarchy failed audit: {rep_auth['warnings']}")

        # Extreme 4-level Russian-doll dashed nesting is still caught
        c_extreme = ArchCanvas(venue="cvpr", layout="double", height_pt=180)
        c_extreme.stage_group(10, 10, 500, 280)
        c_extreme.stage_group(25, 25, 460, 240)
        c_extreme.stage_group(40, 40, 420, 200)
        c_extreme.stage_group(55, 55, 380, 160)
        rep_ext = audit_svg(ET.fromstring(c_extreme.to_svg()), width_pt=c_extreme.width_pt, de_ai=True)
        self.assertGreaterEqual(rep_ext["max_dashed_depth"], 4)
        self.assertFalse(rep_ext["passed"])

        # 2. Pure box-and-arrow Mermaid flowchart (10 boxes, 9 arrows, 0 images/3D/layer_stack) is flagged
        c_flow = ArchCanvas(venue="cvpr", layout="double", height_pt=160)
        boxes = [c_flow.module_box(20 + i * 92, 60, 74, 38, f"Step {i}") for i in range(10)]
        for i in range(9):
            c_flow.arrow([boxes[i]["right"], boxes[i + 1]["left"]])
        rep_flow = audit_svg(ET.fromstring(c_flow.to_svg()), width_pt=c_flow.width_pt, de_ai=True)
        self.assertTrue(rep_flow["pure_box_flowchart"])
        self.assertFalse(rep_flow["passed"])

        # 3. >3 circular Web-UI badge icons vs <=3
        c_badges = ArchCanvas(venue="cvpr", layout="double", height_pt=120)
        for i, name in enumerate(("snowflake", "flame", "lock", "unlock")):
            c_badges.add(render_icon(name, x=30 + i * 50, y=40, size=24, variant="badge"), layer="nodes")
        rep_badges = audit_svg(ET.fromstring(c_badges.to_svg()), width_pt=c_badges.width_pt, de_ai=True)
        self.assertEqual(rep_badges["web_badge_icon_count"], 4)
        self.assertFalse(rep_badges["passed"])

        # 4. Synthetic vector cv-image-proxy clipart vs real embedded image + CLI --de-ai gate
        c_proxy = ArchCanvas(venue="cvpr", layout="double", height_pt=120)
        c_proxy.add('<g class="cv-image-proxy"><rect x="40" y="40" width="60" height="60" fill="#CBD5E1"/></g>', layer="nodes")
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
            self.assertEqual(audit_main([str(proxy_svg), "--venue", "cvpr", "--audit-only", "--strict"]), 0)
            self.assertEqual(
                audit_main([str(proxy_svg), "--venue", "cvpr", "--audit-only", "--strict", "--de-ai"]),
                1,
            )

    def test_five_independent_anti_ai_gates_cannot_be_bypassed_by_single_image(self):
        from canvas import ArchCanvas
        import cv_ops as CV
        from render_and_audit import audit_svg

        scene = CV.synthesize_test_scene(64, seed=3)

        def _base_canvas_with_image_and_stack() -> ArchCanvas:
            """Previously bypassed pure_box_flowchart because real_image_count>=1 and layer_stack_count>=1."""
            c = ArchCanvas(venue="cvpr", layout="double", height_pt=180, style="classic_ink")
            CV.real_image_tile(c, 24, 40, 52, 52, scene, label="PAN")
            c.layer_stack(96, 36, [("LN", "lavender"), ("Conv", "mint")], strip_w=20, strip_h=60)
            return c

        # Gate 1: Prose bloat (>26 chars or >=5 English words or lowercase prose skip phrase)
        c_prose = _base_canvas_with_image_and_stack()
        c_prose.arrow([(150, 66), (340, 66)], label="same-scale encoder guide")
        rep_prose = audit_svg(ET.fromstring(c_prose.to_svg()), width_pt=c_prose.width_pt, de_ai=True)
        self.assertGreaterEqual(len(rep_prose["prose_bloat_texts"]), 1)
        self.assertFalse(rep_prose["passed"])

        # Gate 2: Leaked LaTeX macro / bare math underscore fails EVEN --strict (de_ai=False)
        for bad_label in (r"\alpha_i", "frac{H}{4}", "{out}", "C_ms", "÷ σ_i"):
            c_leak = _base_canvas_with_image_and_stack()
            c_leak.label(260, 70, bad_label)
            rep_leak = audit_svg(ET.fromstring(c_leak.to_svg()), width_pt=c_leak.width_pt, de_ai=False)
            self.assertGreaterEqual(len(rep_leak["leaked_macros"]), 1, f"Did not flag leaked token: {bad_label!r}")
            self.assertFalse(rep_leak["passed"])

        # Gate 3 (v3): Horizontal macro blocks in tight layout PASS, while text overflow, hollow boxes,
        # node collisions, dead canvas margins, and bubbly rx>=6.5 SaaS cards are caught!
        c_horiz_ok = ArchCanvas(venue="cvpr", layout="double", height_pt=68, style="classic_ink")
        CV.real_image_tile(c_horiz_ok, 24, 34, 52, 52, scene, label="PAN")
        c_horiz_ok.layer_stack(96, 28, [("LN", "lavender"), ("Conv", "mint")], strip_w=20, strip_h=60)
        for i in range(5):
            c_horiz_ok.module_box(160 + i * 160, 38, 120, 38, f"Block {i}", role="sky")
        rep_horiz = audit_svg(ET.fromstring(c_horiz_ok.to_svg()), width_pt=c_horiz_ok.width_pt, de_ai=True)
        self.assertFalse(rep_horiz["horizontal_button_bias"])
        self.assertTrue(rep_horiz["passed"], f"Horizontal macro flow failed: {rep_horiz['warnings']}")

        # Gate 3b: Text overflow inside a narrow module box fails even --strict
        c_ov = _base_canvas_with_image_and_stack()
        c_ov.module_box(200, 40, 60, 36, "UltraLongModuleNameOverflow", role="sky")
        rep_ov = audit_svg(ET.fromstring(c_ov.to_svg()), width_pt=c_ov.width_pt, de_ai=False)
        self.assertGreaterEqual(len(rep_ov["text_overflow_boxes"]), 1)
        self.assertFalse(rep_ov["passed"])

        # Gate 3c: Node collision fails --de-ai
        c_col = _base_canvas_with_image_and_stack()
        c_col.module_box(220, 40, 90, 44, "Mod A", role="sky")
        c_col.module_box(255, 52, 90, 44, "Mod B", role="peach")
        rep_col = audit_svg(ET.fromstring(c_col.to_svg()), width_pt=c_col.width_pt, de_ai=True)
        self.assertGreaterEqual(len(rep_col["node_collisions"]), 1)
        self.assertFalse(rep_col["passed"])

        # Gate 3d: Hollow container + dead canvas margin fail --de-ai
        c_hol = _base_canvas_with_image_and_stack()
        c_hol.stage_group(170, 24, 420, 210, title="Hollow Stage")
        c_hol.module_box(190, 60, 50, 26, "Tiny", role="mint")
        rep_hol = audit_svg(ET.fromstring(c_hol.to_svg()), width_pt=c_hol.width_pt, de_ai=True)
        self.assertGreaterEqual(len(rep_hol["hollow_containers"]), 1)
        self.assertFalse(rep_hol["passed"])

        c_dead = ArchCanvas(venue="cvpr", layout="double", height_pt=300, style="classic_ink")
        for i in range(5):
            c_dead.module_box(20 + i * 90, 20, 72, 34, f"B{i}", role="sky")
        rep_dead = audit_svg(ET.fromstring(c_dead.to_svg()), width_pt=c_dead.width_pt, de_ai=True)
        self.assertIsNotNone(rep_dead["dead_canvas_margin"])
        self.assertFalse(rep_dead["passed"])

        # Gate 3e: Bubbly rx>=6.5 cards fail --de-ai
        c_bub = ArchCanvas(venue="cvpr", layout="double", height_pt=60, style="classic_ink")
        for i in range(4):
            c_bub.module_box(30 + i * 220, 30, 140, 40, f"SaaS {i}", role="sky", rx=8.0)
        rep_bub = audit_svg(ET.fromstring(c_bub.to_svg()), width_pt=c_bub.width_pt, de_ai=True)
        self.assertGreaterEqual(len(rep_bub["bubbly_cards"]), 3)
        self.assertFalse(rep_bub["passed"])

        # Gate 4: Sublabel card abuse (> 1 cv-sublabel)
        c_sub = _base_canvas_with_image_and_stack()
        c_sub.op_pill(180, 36, "DWConv", role="sky")
        c_sub.module_box(240, 44, 96, 44, "Encoder", role="sky", sublabel="3×3 + GELU")
        c_sub.module_box(360, 44, 96, 44, "Decoder", role="peach", sublabel="Up + Conv")
        rep_sub = audit_svg(ET.fromstring(c_sub.to_svg()), width_pt=c_sub.width_pt, de_ai=True)
        self.assertEqual(rep_sub["sublabel_count"], 2)
        self.assertFalse(rep_sub["passed"])

        # Gate 5a: Postage-stamp primary image (< 20pt / < 40 SVG units)
        c_stamp = ArchCanvas(venue="cvpr", layout="double", height_pt=150, style="classic_ink")
        CV.real_image_tile(c_stamp, 24, 40, 28, 28, scene, label="Tiny")
        c_stamp.op_pill(80, 36, "Conv", role="mint")
        rep_stamp = audit_svg(ET.fromstring(c_stamp.to_svg()), width_pt=c_stamp.width_pt, de_ai=True)
        self.assertGreaterEqual(len(rep_stamp["postage_stamp_images"]), 1)
        self.assertFalse(rep_stamp["passed"])

        # Gate 5b: Cloned uniform dashed stage boxes (>= 4 identical w x h stage boxes)
        c_clone = _base_canvas_with_image_and_stack()
        for i in range(4):
            c_clone.stage_group(180 + i * 190, 30, 170, 110, title=f"Stage {i + 1}")
        rep_clone = audit_svg(ET.fromstring(c_clone.to_svg()), width_pt=c_clone.width_pt, de_ai=True)
        self.assertEqual(len(rep_clone["cloned_stage_boxes"]), 4)
        self.assertFalse(rep_clone["passed"])


if __name__ == "__main__":
    unittest.main()
