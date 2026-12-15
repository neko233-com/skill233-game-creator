"""Exercise measured game layout reports, including the guide's repro case."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "game-creator"


class LayoutTests(unittest.TestCase):
    def reports(self, status, *frames):
        with tempfile.TemporaryDirectory() as root:
            paths = []
            for i, frame in enumerate(frames):
                path = Path(root, f"{i}.json")
                path.write_text(json.dumps(frame), encoding="utf-8-sig")
                paths.append(path)
            p = subprocess.run(
                [sys.executable, "-I", SKILL / "scripts/layout_check.py", *paths],
                cwd=root, timeout=10, capture_output=True, encoding="utf-8")
            self.assertEqual(p.returncode, status, (p.stderr, p.stdout))
            return json.loads(p.stdout)

    def test_example_and_fix(self):
        doc = (SKILL / "references/adaptation.md").read_text(encoding="utf-8")
        frame = json.loads(doc.split("```json")[1].split("```")[0])
        result, = self.reports(1, frame)
        self.assertEqual(result["issues"], [
            dict(id="cost", part="ink", outside="box", excess={"right": 37})])
        frame["items"][0]["box"][2] += 37
        result, = self.reports(0, frame)
        self.assertTrue(result["passed"])
        self.assertEqual((result["items"], result["targets"]), (2, 1))

    def test_edges_and_hit_areas(self):
        a, b = [0, 0, 50, 90], [50, 0, 50, 90]
        frame = dict(safe=[0, 0, 100, 100], exclusions=[[0, 90, 100, 10]],
                     items=[dict(id="a", box=a, hit=a), dict(id="b", box=b, hit=b)])
        changed = dict(frame, items=[dict(id="a", box=a, hit=[-1, 0, 51.5, 91],
                                          clip=[0, 0, 60, 90]), frame["items"][1]])
        good, bad = self.reports(1, frame, changed)
        self.assertTrue(good["passed"])
        self.assertFalse(bad["passed"])
        self.assertEqual(bad["issues"], [
            dict(id="a", part="hit", outside="safe", excess={"left": 1}),
            dict(id="a", part="hit", outside="clip", excess={"left": 1, "bottom": 1}),
            dict(id="a", part="hit", exclusion=0, overlap=[0, 90, 50.5, 1]),
            dict(id="a", part="hit", conflicts_with="b", overlap=[50, 0, .5, 90])])

    def test_invalid_frames_and_status_precedence(self):
        r = [0, 0, 10, 10]
        item = dict(id="ok", box=r)
        cases = [[], [item, item], [dict(item, hits=r)], [dict(item, ink=[0, 0, 1])],
                 [dict(item, hit=[0, 0, True, 1])], [dict(item, clip=[0, 0, 1, 0])],
                 [dict(item, box=[0, 0, float("nan"), 1])]]
        reports = self.reports(2, *(dict(safe=r, items=items) for items in cases),
                               dict(safe=[0, 0, 1, 1], items=[item]))
        self.assertTrue(all("error" in row for row in reports[:-1]))
        self.assertTrue(reports[-1]["issues"])

    def test_color_guide_matches_preview(self):
        doc = (SKILL / "references/palette.md").read_text(encoding="utf-8")
        html = (SKILL / "assets/ui-lab.html").read_text(encoding="utf-8")
        colors = json.loads(re.search(r"^const presets = (.*);$", html, re.M)[1])
        rows = [re.findall(r"#[0-9A-F]{6}", line) for line in doc.splitlines() if "| " in line and "#" in line]
        self.assertEqual(list(colors.values()), [list(col) for col in zip(*rows)])
        for name in colors:
            self.assertIn(name, doc)
