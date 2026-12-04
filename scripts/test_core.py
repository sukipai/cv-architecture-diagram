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
            "cvpr": 2.4,
            "iccv": 2.6,
            "eccv": 2.4,
            "neurips": 2.8,
            "icml": 2.6,
            "iclr": 2.8,
            "tpami": 2.2,
            "tgrs": 2.4,
        }
        expected_venues = {"cvpr", "iccv", "eccv", "neurips", "icml", "iclr", "tpami", "tgrs"}
        self.assertEqual(set(THEMES.keys()), expected_venues)
        self.assertEqual(set(VENUE_LAYOUTS.keys()), expected_venues)

        for (venue, layout), width_pt in expected_widths.items():
            self.assertAlmostEqual(get_width_pt(venue, layout), width_pt, places=2)
            theme = get_theme(venue)
            self.assertIsInstance(theme, VenueTheme)
            self.assertEqual(get_theme(venue, layout), theme)
            # Crisp Visio/Illustrator academic corner proportions (2.0 <= rx <= 3.2)
            self.assertGreaterEqual(theme.module_rx, 2.0)
            self.assertLessEqual(theme.module_rx, 3.2)
            self.assertAlmostEqual(theme.module_rx, expected_rx[venue], places=2)
            self.assertNotEqual(theme.module_stroke_mode, "none")
            # Hand-crafted flat academic style: no Web SaaS drop shadows by default
            self.assertFalse(theme.shadow_enabled)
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
            self.assertIn("STIXGeneral", theme.fonts["title"])
            self.assertIn("STIXGeneral", theme.fonts["math"])
            self.assertNotIn("Avenir Next", theme.fonts["ui"])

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
        self.assertEqual(icml.module_rx, 2.6)
        self.assertEqual(icml.module_stroke_mode, "tinted")
        self.assertEqual(icml.palette["accent"].upper(), "#0072B2")
        self.assertEqual(icml.palette["accent2"].upper(), "#D55E00")

        tpami = get_theme("tpami")
        self.assertEqual(tpami.module_rx, 2.2)
        self.assertEqual(tpami.module_stroke_mode, "tinted")
        self.assertEqual(tpami.palette["neutral"].upper(), "#FFFFFF")

        tgrs = get_theme("tgrs")
        self.assertEqual(tgrs.module_rx, 2.4)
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
    EXPECTED_4 = ("snowflake", "flame", "lock", "unlock")

    def test_all_4_state_icons_valid_xml_both_variants(self):
        from icons import ICON_NAMES, list_icons, render_icon

        names = list_icons()
        self.assertEqual(len(ICON_NAMES), 4)
        self.assertEqual(len(names), 4)
        self.assertEqual(tuple(names), self.EXPECTED_4)
        for name in self.EXPECTED_4:
            self.assertIn(name, names)
            for variant in ("outline", "badge"):
                frag = render_icon(name, x=10, y=20, size=18, variant=variant)
                root = ET.fromstring(f'<svg xmlns="http://www.w3.org/2000/svg">{frag}</svg>')
                self.assertGreater(len(list(root)), 0)

    def test_icon_custom_colors_and_errors(self):
        from icons import render_icon

        frag = render_icon("snowflake", x=0, y=0, size=18, variant="badge", color="#123456", bg="#F0F4F8")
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
            240, 80, 120, 44, "Detail\nFusion", role="peach", hero=True, status="trainable", icon="flame"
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
        # v2.0 defaults: transparent dashed stage_group with inline crimson repeat & flat-swatch legend
        self.assertIn('class="stage-group-dashed"', svg_text)
        self.assertIn('class="stage-repeat"', svg_text)
        self.assertIn("#B83B3A", svg_text)
        self.assertNotIn("cv-icon-badge", svg_text)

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
        # Arrow style presets (v2.0 hand-crafted fine strokes)
        self.assertIn('stroke="#D1D5DB" stroke-width="3.40"', svg)
        self.assertIn('stroke="#3B7D4F"', svg)
        self.assertIn('stroke-dasharray="7 3.5 2 3.5"', svg)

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

    def test_math_label_greek_subscripts_and_macros(self):
        from canvas import ArchCanvas

        c = ArchCanvas(venue="cvpr", layout="double", height_pt=120)
        c.math_label(120, 60, "Φ_θ", font_pt=8.0)
        c.math_label(260, 60, "f_φ", font_pt=8.0)
        c.math_label(500, 60, r"\Phi_\theta + \Theta^\Psi \ominus \Omega_\eta", font_pt=8.0)

        root = ET.fromstring(c.to_svg())
        texts = [el for el in root.iter() if el.tag.endswith("text")]
        self.assertEqual(len(texts), 3)

        full_strings = ["".join(t.itertext()) for t in texts]
        self.assertEqual(full_strings[0], "Φθ")
        self.assertEqual(full_strings[1], "fφ")
        self.assertIn("Φθ", full_strings[2])
        self.assertIn("ΘΨ", full_strings[2])
        self.assertIn("⊖", full_strings[2])
        self.assertIn("Ωη", full_strings[2])
        for s in full_strings:
            self.assertNotIn("_", s)
            self.assertNotIn("^", s)
        # Subscript/superscript tspans must be emitted for Greek targets
        for t in texts:
            tspans = [ch for ch in t if ch.tag.endswith("tspan")]
            self.assertGreaterEqual(len(tspans), 1)

    def test_op_node_minus_and_junction_dot(self):
        from canvas import ArchCanvas

        c = ArchCanvas(venue="cvpr", layout="double", height_pt=120)
        m1 = c.op_node(80, 60, "-")
        m2 = c.op_node(140, 60, "sub")
        m3 = c.op_node(200, 60, "⊖")
        jd = c.junction_dot(260, 60)

        for a in (m1, m2, m3, jd):
            for k in ("x", "y", "w", "h", "left", "right", "top", "bottom", "center", "r"):
                self.assertIn(k, a)

        root = ET.fromstring(c.to_svg())
        op_groups = [el for el in root.iter() if el.attrib.get("class") == "op-node"]
        self.assertEqual(len(op_groups), 3)
        for g in op_groups:
            lines = [ch for ch in g if ch.tag.endswith("line")]
            self.assertEqual(len(lines), 1, "Minus operator should render exactly one horizontal stroke")

        conn_layer = next(el for el in root if el.attrib.get("id") == "layer-connectors")
        dots = [el for el in conn_layer.iter() if el.attrib.get("class") == "junction-dot"]
        self.assertEqual(len(dots), 1)

    def test_panel_box_renders_below_connectors_layer(self):
        from canvas import ArchCanvas

        c = ArchCanvas(venue="cvpr", layout="double", height_pt=140)
        p = c.panel_box(40, 30, 260, 140, title="Internal Module")
        b1 = c.module_box(60, 80, 80, 36, "Conv", role="sky")
        b2 = c.module_box(200, 80, 80, 36, "GELU", role="mint")
        c.arrow([b1["right"], b2["left"]])

        for k in ("x", "y", "w", "h", "left", "right", "top", "bottom", "center"):
            self.assertIn(k, p)

        svg = c.to_svg()
        ET.fromstring(svg)
        self.assertIn('class="panel-box"', svg)
        self.assertLess(svg.index('class="panel-box"'), svg.index('id="layer-connectors"'))
        self.assertLess(svg.index('id="layer-connectors"'), svg.index('id="layer-nodes"'))

    def test_stage_group_repeat_collision_avoidance_and_pill_variant(self):
        from canvas import ArchCanvas

        c = ArchCanvas(venue="cvpr", layout="double", height_pt=140)
        # Narrow box with wide title -> repeat should auto-shift to bottom-right
        c.stage_group(20, 20, 180, 110, title="Very Long Spatial Stage Title", repeat="×4")
        # Wide box with short title -> repeat stays at top-right
        c.stage_group(230, 20, 320, 110, title="Stage", repeat="×4")
        # Explicit opt-in pill variant
        c.stage_group(580, 20, 220, 110, title="Pill", repeat="×2", repeat_style="pill")

        with self.assertRaises(ValueError):
            c.stage_group(20, 150, 100, 50, repeat="×2", repeat_style="bad")
        with self.assertRaises(ValueError):
            c.stage_group(20, 150, 100, 50, repeat="×2", repeat_pos="left")

        root = ET.fromstring(c.to_svg())
        repeats = [el for el in root.iter() if el.attrib.get("class") == "stage-repeat"]
        self.assertEqual(len(repeats), 3)
        # First repeat (text) shifted near bottom (y = 20 + 110 - 7.5 = 122.5)
        self.assertGreater(float(repeats[0].attrib["y"]), 100.0)
        # Second repeat (text) stays near top (y = 20 + 14.4 + 2.5 = 36.9)
        self.assertLess(float(repeats[1].attrib["y"]), 50.0)
        # Third repeat (group pill) contains a <rect>
        self.assertTrue(any(ch.tag.endswith("rect") for ch in repeats[2]))

    def test_legend_bar_flat_swatch_ops_and_overflow_guard(self):
        from canvas import ArchCanvas
        from render_and_audit import audit_svg

        c = ArchCanvas(venue="cvpr", layout="double", height_pt=140)
        long_items = [
            ("+", "Residual Add"),
            ("-", "High-Pass Sub"),
            ("*", "Elementwise Mul"),
            ("C", "Channel Concat"),
            ("sky", "Spatial Branch"),
            ("mint", "Spectral Branch"),
            ("peach", "Detail Injection"),
            ("lavender", "Cross-Modal Attention"),
        ]
        bar = c.legend_bar(0, 80, long_items, center_x=c.w * 0.5, bg="#F8F9FB")
        self.assertGreaterEqual(bar["x"], 5.9)
        self.assertLessEqual(bar["x"] + bar["w"], c.w - 5.9)

        svg = c.to_svg()
        root = ET.fromstring(svg)
        report = audit_svg(root, width_pt=c.width_pt, de_ai=True)
        self.assertEqual(report["out_of_bounds"], [])
        self.assertEqual(report["web_badge_icon_count"], 0)
        self.assertTrue(report["passed"], f"Unexpected warnings: {report['warnings']}")

        # Opt-in badge variant still renders cv-icon-badge when explicitly requested
        c2 = ArchCanvas(venue="cvpr", layout="double", height_pt=100)
        c2.legend_bar(20, 40, [("snowflake", "Frozen")], variant="badge")
        self.assertIn("cv-icon-badge", c2.to_svg())

    def test_v2_1_serif_defaults_op_pill_legend_card_and_math_macros(self):
        import inspect
        from canvas import ArchCanvas
        from render_and_audit import audit_svg
        from themes import STYLE_PRESETS, build_reference_theme

        # Issue #3: All 4 presets + baseline venues default to academic serif; sans is explicit opt-in
        for name, preset in STYLE_PRESETS.items():
            self.assertIn("Times New Roman", preset.fonts["ui"], f"{name} must default to SERIF_FONTS")
        t_sans = build_reference_theme("cvpr", style="soft_pill", font_mode="sans")
        self.assertIn("Helvetica Neue", t_sans.fonts["ui"])

        # Issue #2: sublabel removed from advertised module_box signature
        sig_params = inspect.signature(ArchCanvas.module_box).parameters
        self.assertNotIn("sublabel", sig_params)

        c = ArchCanvas(venue="cvpr", layout="double", height_pt=180, style="soft_pill")
        # op_pill defaults: vertical=True, w=18.5, h=58, rx=2.4, font-weight=400
        p1 = c.op_pill(40, 50, "Conv 3×3", role="mint")
        p2 = c.op_pill(65, 50, "SiLU", role="butter")
        self.assertAlmostEqual(p1["w"], 18.5)
        self.assertAlmostEqual(p1["h"], 58.0)
        c.arrow([p1["right"], p2["left"]])

        # legend_card in bottom-right corner pocket
        lcard = c.legend_card(
            680,
            110,
            260,
            [
                ("+", "Add"),
                ("*", "Gate"),
                ("C", "Concat"),
                ("arrow", "Flow"),
                ("dashed_arrow", "Skip"),
                ("mint", "Conv"),
            ],
            cols=3,
        )
        self.assertAlmostEqual(lcard["w"], 260.0)
        self.assertLessEqual(lcard["x"] + lcard["w"], c.w)

        # Issue #4: math_label cleans spacing macros, \text{}, \div, \emptyset, \sim, \top (without \to collision), and inline \frac{a}{b}
        c.math_label(
            320,
            80,
            r"C_{\text{ms}} \; \div \! \sigma_i + \frac{Q^\top}{4} + \emptyset \sim \mathcal{N}(0, 1)",
            font_pt=7.5,
        )

        svg = c.to_svg()
        self.assertIn('markerWidth="5.0"', svg)
        self.assertIn('stroke-width="1.08"', svg)
        self.assertIn('stroke-linejoin="miter"', svg)
        self.assertIn('font-weight="400"', svg)
        self.assertIn('class="legend-card-frame"', svg)
        self.assertNotIn(r"\;", svg)
        self.assertNotIn("frac{", svg)

        rep = audit_svg(ET.fromstring(svg), width_pt=c.width_pt, de_ai=True)
        self.assertEqual(rep["leaked_macros"], [])
        self.assertTrue(rep["passed"], f"Unexpected audit warnings: {rep['warnings']}")

    def test_v3_layout_helpers_row_col_ortho_and_fit_group_bbox(self):
        from canvas import ArchCanvas

        c = ArchCanvas(venue="cvpr", layout="double", height_pt=140)
        xs = c.row(20.0, [40.0, 50.0, 40.0], total_w=210.0)
        self.assertEqual(xs, [20.0, 100.0, 190.0])
        ys = c.col(30.0, [20.0, 30.0], gap=10.0)
        self.assertEqual(ys, [30.0, 60.0])
        self.assertGreater(c.estimate_text_width("Spatial Attention"), c.estimate_text_width("LN"))

        b1 = c.module_box(xs[0], ys[0], 60.0, 30.0, "Encoder", role="sky")
        b2 = c.module_box(xs[2], ys[1], 60.0, 30.0, "Decoder", role="peach")
        c.ortho_connect(b1["right"], b2["left"], via="hvh")
        gx, gy, gw, gh = c.fit_group_bbox([b1, b2], pad=(10.0, 20.0, 10.0, 10.0))
        self.assertAlmostEqual(gx, 10.0)
        self.assertAlmostEqual(gy, 10.0)
        self.assertAlmostEqual(gw, 250.0)
        self.assertAlmostEqual(gh, 90.0)
        c.stage_group(gx, gy, gw, gh, title="Stage")
        svg = c.to_svg()
        self.assertIn('stroke-linejoin="miter"', svg)
        ET.fromstring(svg)


if __name__ == "__main__":
    unittest.main()
