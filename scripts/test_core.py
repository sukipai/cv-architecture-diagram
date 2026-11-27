from __future__ import annotations

import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


class TestThemes(unittest.TestCase):
    def test_all_eight_venues_exact_widths_and_academic_rx(self):
        from themes import THEMES, VENUE_LAYOUTS, VenueTheme, get_theme, get_width_pt

        expected_widths = {
            ("cvpr", "double"): 495.0,
            ("cvpr", "single"): 236.25,
            ("iccv", "double"): 495.0,
            ("iccv", "single"): 236.25,
            ("eccv", "full"): 345.8,
            ("eccv", "half"): 168.0,
            ("neurips", "full"): 396.0,
            ("neurips", "half"): 190.8,
            ("icml", "double"): 486.0,
            ("icml", "single"): 234.0,
            ("iclr", "full"): 396.0,
            ("iclr", "half"): 190.8,
            ("tpami", "double"): 515.5,
            ("tpami", "single"): 252.0,
            ("tgrs", "double"): 515.5,
            ("tgrs", "single"): 252.0,
        }
        expected_rx = {
            "cvpr": 6.0,
            "iccv": 5.5,
            "eccv": 5.0,
            "neurips": 5.5,
            "icml": 5.0,
            "iclr": 5.5,
            "tpami": 4.5,
            "tgrs": 5.0,
        }
        expected_venues = {"cvpr", "iccv", "eccv", "neurips", "icml", "iclr", "tpami", "tgrs"}
        self.assertEqual(set(THEMES.keys()), expected_venues)
        self.assertEqual(set(VENUE_LAYOUTS.keys()), expected_venues)

        for (venue, layout), width_pt in expected_widths.items():
            self.assertAlmostEqual(get_width_pt(venue, layout), width_pt, places=2)
            theme = get_theme(venue)
            self.assertIsInstance(theme, VenueTheme)
            self.assertEqual(get_theme(venue, layout), theme)
            # Tightened Illustrator/PowerPoint academic corner proportions (4.0 <= rx <= 6.5)
            self.assertGreaterEqual(theme.module_rx, 4.0)
            self.assertLessEqual(theme.module_rx, 6.5)
            self.assertAlmostEqual(theme.module_rx, expected_rx[venue], places=2)
            # Zero heavy #000 black borders across all 8 venues
            self.assertNotIn(theme.palette["ink"].lower(), ("#000", "#000000"))
            for stroke_val in theme.strokes.values():
                self.assertNotIn(stroke_val.lower(), ("#000", "#000000"))
            for key in (
                "sky",
                "butter",
                "mint",
                "blush",
                "lavender",
                "peach",
                "mist",
                "surface",
                "ink",
                "muted",
                "accent",
                "accent2",
            ):
                self.assertIn(key, theme.palette)
            for font_key in ("ui", "title", "math"):
                self.assertIn(font_key, theme.fonts)

    def test_default_layouts_and_aliases(self):
        from themes import get_theme, get_width_pt

        self.assertAlmostEqual(get_width_pt("cvpr"), 495.0)
        self.assertAlmostEqual(get_width_pt("iccv"), 495.0)
        self.assertAlmostEqual(get_width_pt("eccv"), 345.8)
        self.assertAlmostEqual(get_width_pt("neurips"), 396.0)
        self.assertAlmostEqual(get_width_pt("icml"), 486.0)
        self.assertAlmostEqual(get_width_pt("iclr"), 396.0)
        self.assertAlmostEqual(get_width_pt("tpami"), 515.5)
        self.assertAlmostEqual(get_width_pt("tgrs"), 515.5)
        # Sensible double/full and single/half aliases
        self.assertAlmostEqual(get_width_pt("cvpr", "full"), 495.0)
        self.assertAlmostEqual(get_width_pt("neurips", "double"), 396.0)
        self.assertAlmostEqual(get_width_pt("icml", "half"), 234.0)
        self.assertAlmostEqual(get_width_pt("eccv", "single"), 168.0)
        self.assertAlmostEqual(get_width_pt("tpami", "full"), 515.5)
        self.assertAlmostEqual(get_width_pt("tgrs", "half"), 252.0)
        # Case-insensitive lookup
        self.assertEqual(get_theme("ICML").venue, "icml")
        self.assertEqual(get_theme("TPAMI").venue, "tpami")
        self.assertEqual(get_theme("TGRS").venue, "tgrs")
        with self.assertRaises(ValueError):
            get_theme("unknown_conf")
        with self.assertRaises(ValueError):
            get_width_pt("cvpr", "triple")

    def test_icml_and_ieee_journal_themes(self):
        from themes import get_theme

        icml = get_theme("icml")
        self.assertEqual(icml.module_rx, 5.0)
        self.assertEqual(icml.module_stroke_mode, "tinted")
        self.assertEqual(icml.palette["accent"].upper(), "#0072B2")
        self.assertEqual(icml.palette["accent2"].upper(), "#D55E00")

        tpami = get_theme("tpami")
        self.assertEqual(tpami.module_rx, 4.5)
        self.assertEqual(tpami.module_stroke_mode, "tinted")
        self.assertEqual(tpami.palette["neutral"].upper(), "#FFFFFF")

        tgrs = get_theme("tgrs")
        self.assertEqual(tgrs.module_rx, 5.0)
        self.assertEqual(tgrs.module_stroke_mode, "tinted")

    def test_shade_hex(self):
        from themes import shade_hex

        lighter = shade_hex("#4A90E2", 1.12)
        darker = shade_hex("#4A90E2", 0.85)
        self.assertTrue(lighter.startswith("#") and len(lighter) == 7)
        self.assertTrue(darker.startswith("#") and len(darker) == 7)
        self.assertGreater(int(lighter[1:3], 16), int("#4A90E2"[1:3], 16))
        self.assertLess(int(darker[1:3], 16), int("#4A90E2"[1:3], 16))
        self.assertEqual(shade_hex("#FFFFFF", 1.5), "#FFFFFF")
        self.assertEqual(shade_hex("#123456", 0.0), "#000000")
        self.assertEqual(shade_hex("#abc", 1.0), "#AABBCC")
        with self.assertRaises(ValueError):
            shade_hex("not-a-hex", 1.0)


class TestIcons(unittest.TestCase):
    EXPECTED_30 = (
        "snowflake",
        "flame",
        "lock",
        "unlock",
        "image",
        "spectrum",
        "infrared",
        "video",
        "eye",
        "text",
        "fft",
        "wavelet",
        "highpass",
        "blur_kernel",
        "patch_grid",
        "mask",
        "noise",
        "sparkles",
        "zoom",
        "conv",
        "add",
        "mul",
        "concat",
        "split",
        "downsample",
        "upsample",
        "gate",
        "norm",
        "loop",
        "loss",
    )

    def test_all_30_icons_valid_xml_both_variants(self):
        from icons import ICON_NAMES, list_icons, render_icon

        names = list_icons()
        self.assertEqual(len(ICON_NAMES), 30)
        self.assertEqual(len(names), 30)
        self.assertEqual(tuple(names), self.EXPECTED_30)
        for name in self.EXPECTED_30:
            self.assertIn(name, names)
            for variant in ("outline", "badge"):
                frag = render_icon(name, x=10, y=20, size=22, variant=variant)
                root = ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{frag}</svg>')
                self.assertGreater(len(list(root)), 0)

    def test_icon_custom_colors_and_errors(self):
        from icons import render_icon

        frag = render_icon("fft", x=0, y=0, size=24, variant="badge", color="#123456", bg="#F0F4F8")
        self.assertIn("#123456", frag)
        self.assertIn("#F0F4F8", frag)
        ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{frag}</svg>')

        with self.assertRaises(ValueError):
            render_icon("nonexistent_icon", 0, 0)
        with self.assertRaises(ValueError):
            render_icon("snowflake", 0, 0, variant="invalid")


class TestCanvas(unittest.TestCase):
    def test_canvas_geometry_and_layers(self):
        from canvas import ArchCanvas

        c = ArchCanvas(venue="cvpr", layout="double", height_pt=200)
        self.assertEqual(c.venue, "cvpr")
        self.assertEqual(c.layout, "double")
        self.assertAlmostEqual(c.width_pt, 495.0)
        self.assertAlmostEqual(c.height_pt, 200.0)
        self.assertAlmostEqual(c.w, 990.0)
        self.assertAlmostEqual(c.h, 400.0)
        self.assertEqual(tuple(c.layers.keys()), ("bg", "containers", "connectors", "nodes", "labels"))

        a1 = c.module_box(40, 80, 120, 44, "Spatial\nEncoder", role="sky", status="frozen")
        a2 = c.module_box(
            240, 80, 120, 44, "Detail\nFusion", role="peach", hero=True, status="trainable", icon="fft"
        )
        a_vert = c.module_box(380, 50, 34, 100, "Spectral Conv", role="mint", vertical=True)
        sg = c.stage_group(25, 40, 405, 130, title="Main Stage", repeat="×4")
        c.arrow([a1["right"], a2["left"]], label="F_s", curved=False, math_label=True)
        op = c.op_node(470, 102, "+")
        c.arrow([a2["right"], op["left"]], curved=True)
        c.arrow([op["bottom"], (470, 180), (540, 180)], color="#0D9488", dashed=True, label="↑4")
        c.dash_dot_divider(30, 220, 960)
        c.legend_bar(40, 345, [("snowflake", "Frozen"), ("flame", "Trainable"), ("sky", "Spatial")])
        c.label(500, 260, "Module Zoom-In", font_pt=9.0, bold=True)
        c.math_label(500, 290, "F_{out} = F_{s} + \\alpha x_T^2", font_pt=7.5)

        for anchor_dict in (a1, a2, a_vert, sg, op):
            for k in ("x", "y", "w", "h", "left", "right", "top", "bottom", "center"):
                self.assertIn(k, anchor_dict)

        svg_text = c.to_svg()
        root = ET.fromstring(svg_text)
        self.assertEqual(root.attrib["viewBox"], "0 0 990.0 400.0")
        self.assertIn("×4", svg_text)
        self.assertIn("Spatial", svg_text)
        self.assertIn("Main Stage", svg_text)

        layer_ids = [el.attrib.get("id") for el in root if el.tag.endswith("g")]
        self.assertEqual(
            layer_ids,
            ["layer-bg", "layer-containers", "layer-connectors", "layer-nodes", "layer-labels"],
        )

        for el in root.iter():
            fs = el.attrib.get("font-size")
            if fs is not None:
                self.assertGreaterEqual(float(fs), 12.0)

    def test_neurips_neutral_vs_hero_styling(self):
        from canvas import ArchCanvas

        c = ArchCanvas(venue="neurips", height_pt=180)
        self.assertAlmostEqual(c.w, 792.0)
        c.module_box(20, 20, 100, 40, "Baseline", role="sky", hero=False)
        c.module_box(160, 20, 100, 40, "Proposed", role="primary", hero=True)
        c.module_box(300, 20, 100, 40, "Adapter", role="accent")
        svg = c.to_svg()
        self.assertIn("#F8FAFC", svg)
        self.assertIn("#E0E7FF", svg)
        self.assertIn("#FFEDD5", svg)

    def test_trapezoid_and_bowtie_silhouettes(self):
        from canvas import ArchCanvas

        c = ArchCanvas(venue="tgrs", layout="double", height_pt=200)
        self.assertAlmostEqual(c.w, 1031.0)

        t_right = c.trapezoid_box(30, 40, 86, 68, direction="right", label="Enc", role="sky", status="frozen")
        t_left = c.trapezoid_box(140, 40, 86, 68, direction="left", label="Dec", role="mint", white_card=True)
        t_up = c.trapezoid_box(250, 40, 80, 56, direction="up", label="MLP", role="lavender")
        t_down = c.trapezoid_box(360, 40, 80, 56, direction="down", label="Pool", role="butter", opacity=0.4)
        bt = c.bowtie_box(480, 36, 110, 76, label="Diffusion\nU-Net", role="peach", waist=0.58, status="trainable")

        for a in (t_right, t_left, t_up, t_down, bt):
            for k in ("x", "y", "w", "h", "left", "right", "top", "bottom", "center"):
                self.assertIn(k, a)

        # Bowtie top/bottom anchors sit cleanly on the concave waist edges
        self.assertGreater(bt["top"][1], bt["y"])
        self.assertLess(bt["bottom"][1], bt["y"] + bt["h"])
        # Trapezoid right/left sloped top anchor sits inside bounding box
        self.assertGreater(t_right["top"][1], t_right["y"])
        self.assertGreater(t_up["left"][0], t_up["x"])

        with self.assertRaises(ValueError):
            c.trapezoid_box(0, 0, 50, 50, direction="diagonal")

        svg = c.to_svg()
        ET.fromstring(svg)
        self.assertIn("trapezoid-box", svg)
        self.assertIn("bowtie-box", svg)
        self.assertIn('fill="#FFFFFF"', svg)
        self.assertIn('opacity="0.40"', svg)

    def test_white_card_opacity_status_variants_and_arrow_styles(self):
        from canvas import ArchCanvas

        c = ArchCanvas(venue="tpami", layout="double", height_pt=180)
        self.assertAlmostEqual(c.w, 1031.0)

        a_white = c.module_box(30, 40, 120, 44, "ARConv", role="sky", white_card=True, status="frozen")
        a_dim = c.module_box(
            190, 40, 120, 44, "Baseline", role="mist", opacity=0.35, status="trainable", status_variant="badge"
        )
        c.arrow([a_white["right"], a_dim["left"]], style="skip_thick", label="Skip")
        c.arrow([(30, 120), (160, 120)], style="gradient", label="∇L")
        c.arrow([(200, 120), (330, 120)], style="init", label="init")
        c.arrow([(370, 120), (500, 120)], style="dashed")

        with self.assertRaises(ValueError):
            c.arrow([(0, 0), (10, 10)], style="bogus_style")
        with self.assertRaises(ValueError):
            c.module_box(0, 0, 60, 30, "Bad", status="frozen", status_variant="invalid")

        svg = c.to_svg()
        ET.fromstring(svg)
        self.assertIn('fill="#FFFFFF"', svg)
        self.assertIn('stroke-width="1.40"', svg)
        self.assertIn('opacity="0.35"', svg)
        # Compact status icon uses borderless cv-icon, badge uses cv-icon-badge
        self.assertIn('class="cv-icon cv-icon-snowflake"', svg)
        self.assertIn('class="cv-icon-badge cv-icon-flame"', svg)
        # Arrow style presets
        self.assertIn('stroke="#D1D5DB" stroke-width="4.00"', svg)
        self.assertIn('stroke="#16A34A"', svg)
        self.assertIn('stroke-dasharray="8 4 2 4"', svg)

    def test_legend_bar_alignment_and_center_x(self):
        from canvas import ArchCanvas

        c = ArchCanvas(venue="cvpr", layout="double", height_pt=160)
        items = [("snowflake", "Frozen"), ("flame", "Trainable"), ("sky", "Spatial")]

        b_left = c.legend_bar(40, 40, items, align="left")
        self.assertAlmostEqual(b_left["x"], 40.0, places=2)

        b_center = c.legend_bar(495.0, 110, items, align="center")
        self.assertAlmostEqual(b_center["center"][0], 495.0, places=2)

        b_cx = c.legend_bar(0, 180, items, center_x=495.0)
        self.assertAlmostEqual(b_cx["center"][0], 495.0, places=2)
        self.assertAlmostEqual(b_cx["w"], b_center["w"], places=2)

        with self.assertRaises(ValueError):
            c.legend_bar(0, 0, items, align="right")

        ET.fromstring(c.to_svg())

    def test_resolvers_op_nodes_and_save(self):
        from canvas import ArchCanvas

        c = ArchCanvas(venue="icml", layout="double", height_pt=150)
        self.assertAlmostEqual(c.w, 972.0)
        self.assertEqual(c.resolve_color("accent").upper(), "#0072B2")
        self.assertEqual(c.resolve_color("#ABCDEF"), "#ABCDEF")
        self.assertEqual(c.resolve_stroke("sky").upper(), "#3B82B6")
        self.assertEqual(c.resolve_stroke("#112233"), "#112233")

        for idx, sym in enumerate(("+", "*", ".", "C", "Σ")):
            c.op_node(60 + idx * 50, 80, sym)

        c.arrow([(40, 160), (140, 190), (240, 150), (340, 180)], curved=True, color="accent2")

        with self.assertRaises(ValueError):
            c.add("<g/>", layer="nonexistent_layer")
        with self.assertRaises(ValueError):
            c.arrow([(0, 0)])

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "sub" / "diagram.svg"
            saved = c.save(out)
            self.assertEqual(saved, out)
            self.assertTrue(out.exists())
            parsed = ET.fromstring(out.read_text(encoding="utf-8"))
            self.assertEqual(parsed.tag.split("}")[-1], "svg")


if __name__ == "__main__":
    unittest.main()
