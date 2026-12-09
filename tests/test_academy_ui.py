import asyncio
import json
import subprocess
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
from pathlib import Path

from manim import Text, VGroup, Line, RIGHT, LEFT, DOWN
from academy_ui import *
from academy_ui.audio_pipeline import build_narration, probe
from academy_ui.qa_inspector import (
    check_contact_sheet_visual,
    check_scene_static_rules,
    validate_narration_json,
    verify_video,
)


class AcademyUIShowcase(AcademicScene):
    def construct(self):
        self.add_paper_backdrop()
        self.add_section_header("EP 01   /   FIG. 01", "注意力机制")
        title = Text("一个词如何读懂上下文", font=SERIF_FONT, color=INK, font_size=41)
        title.move_to((-6.55, 2.58, 0), aligned_edge=LEFT)
        self.add_to_stage(title)
        tokens = ("the", "river", "bank")
        pills = VGroup(*[make_token_pill(t, accent=QUERY_BLUE if i == 2 else INK)
                         for i, t in enumerate(tokens)])
        for x, pill in zip((-5.75, -3.51, -1.27), pills):
            pill.move_to((x, 0.38, 0))
        weights = (.08, .83, .09)
        for i, lift in enumerate((1.38, 0.86)):
            self.add_to_stage(make_attention_chord(pills[2].get_top(), pills[i].get_top(),
                                          weights[i], arc_height=lift))
        self.add_to_stage(pills)
        for pill, values in zip(pills, ((.12,.35,.84,.6),(.62,.18,.42,.93),(.7,.51,.25,.81))):
            self.add_to_stage(make_vector_bar(values, QUERY_BLUE, vertical=False).next_to(pill, DOWN, buff=.18))
        matrix = make_heatmap_matrix([[.64,.24,.12],[.14,.70,.16],weights], tokens, tokens,
                                     cell_size=.82)
        matrix.move_to((3.42,.17,0))
        self.add_to_stage(matrix, Line((.15,1.72,0),(.15,-1.48,0),color=RULE_LINE,stroke_width=1))
        formula = make_formula_card([r"\mathrm{Attention}(", "Q", ",", "K", ",", "V",
                                     r")=\mathrm{softmax}(", "Q", "K", r"^{\mathsf T}/\sqrt{d_k})", "V"],
                                    {"Q":QUERY_BLUE,"K":KEY_AMBER,"V":VALUE_GREEN}, 32)
        formula.move_to((-6.55,-1.87,0), aligned_edge=LEFT)
        self.add_to_stage(formula, make_paper_badge("Vaswani et al., 2017   ·   § 3.2.1"))


class ComponentTests(unittest.TestCase):
    def test_probability_update_after_transform(self):
        chart = make_prob_bars(["A","B"], [1,0]).scale(.6).shift(RIGHT)
        chart.set_probs([1,3])
        for row, expected in zip(chart, [.25,.75]):
            self.assertAlmostEqual(row[1].width / row[0].width, expected)

    def test_bounds_and_colors(self):
        badge = make_paper_badge("Source")
        self.assertGreaterEqual(badge.get_bottom()[1], STAGE_Y[0]-1e-8)
        card = make_formula_card(["Q","+","K","+","V"], {"Q":QUERY_BLUE,"K":KEY_AMBER,"V":VALUE_GREEN})
        self.assertEqual([card[1][i].get_color().to_hex().upper() for i in (0,2,4)],
                         [QUERY_BLUE,KEY_AMBER,VALUE_GREEN])

    def test_matrix_labels(self):
        with self.assertRaises(ValueError):
            make_heatmap_matrix([[1]], [], ["q"])

    def test_showcase_bounds(self):
        scene = AcademyUIShowcase()
        scene.construct()
        with self.assertRaises(ValueError):
            scene.add_to_stage(make_token_pill("bank").shift(DOWN*3.4))


class PipelineTests(unittest.TestCase):
    def test_scene_and_episode_clocks(self):
        async def local_voice(line, path, *args):
            subprocess.run(["ffmpeg","-loglevel","error","-f","lavfi","-i",
                            "sine=frequency=330:duration=0.4",path], check=True)

        with TemporaryDirectory() as tmp, patch("academy_ui.audio_pipeline._speak", local_voice):
            root = Path(tmp)
            spec = [dict(scene_id=id_, narration_zh="原声", subtitle_zh="短字幕",
                         pause_after_sec=.35) for id_ in ("a", "a", "b")]
            script = root/"script.json"
            script.write_text(json.dumps(spec), encoding="utf8")
            result = asyncio.run(build_narration(script, root))
            first, second = result["scenes"]
            self.assertEqual(second["beats"][0]["start"], 0)
            self.assertAlmostEqual(first["scene_duration"], second["start"])
            self.assertAlmostEqual(first["beats"][1]["start"], first["beats"][0]["end"]+.35)
            self.assertEqual((root/"narration.srt").read_text(encoding="utf8").count("短字幕"), 3)
            self.assertAlmostEqual(float(probe(root/result["audio_path"])["format"]["duration"]),
                                   result["duration"], places=5)

    def test_red_lines(self):
        self.assertEqual(check_scene_static_rules(__file__), [])
        with TemporaryDirectory() as tmp:
            script = Path(tmp)/"scene.py"
            script.write_text(
                "obj.set_color_by_tex('Q', BLUE)\n"
                "Text(text='" + "词"*32 + "')\n"
                "Text('√dₖ')\n",
                encoding="utf8",
            )
            findings = check_scene_static_rules(script)
            self.assertEqual([(f["line"], f["rule"]) for f in findings], [
                (1, "set_color_by_tex"),
                (2, "long_chinese_text"),
                (3, "unicode_math_script"),
            ])

    def test_narration_validation_and_visual_sanity(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            ok_spec = [
                {"scene_id": f"s{i}", "narration_zh": "短句讲解。", "subtitle_zh": "短句讲解。", "pause_after_sec": 0.3}
                for i in range(1, 4)
            ]
            p = root / "narration.json"
            p.write_text(json.dumps(ok_spec, ensure_ascii=False), encoding="utf8")
            self.assertTrue(validate_narration_json(p)["passed"])

            bad_spec = [{"scene_id": "s1", "narration_zh": "长句", "subtitle_zh": "这是一条明显超过二十六个中文视觉单位限制的超长单行字幕文本样例", "pause_after_sec": 0.3}]
            p2 = root / "bad.json"
            p2.write_text(json.dumps(bad_spec, ensure_ascii=False), encoding="utf8")
            self.assertFalse(validate_narration_json(p2)["passed"])

            from PIL import Image, ImageDraw
            img = Image.new("RGB", (400, 300), "#F8F5EE")
            draw = ImageDraw.Draw(img)
            for r in range(2):
                for c in range(2):
                    draw.rectangle([c*200+20, r*150+20, c*200+120, r*150+90], fill="#1D4ED8")
            sheet = root / "sheet.png"
            img.save(sheet)
            self.assertTrue(check_contact_sheet_visual(sheet, cols=2, rows=2, footer_px=10)["passed"])

    def test_qa_flags_silent_short_export(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"silent.mp4"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=s=320x240:r=10",
                            "-f","lavfi","-i","anullsrc","-t","2.2","-c:v","libx264",
                            "-c:a","aac",path], check=True)
            report = verify_video(path)
            self.assertFalse(report["passed"])
            self.assertEqual(report["checks"], dict(resolution=False, fps=False, duration=False,
                                                     audio=True, silence=False))
