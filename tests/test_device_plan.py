"""Run the standalone pane planner in isolation and check geometry, not screenshots."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills/device-adaptation"


def landscape(*cases):
    return dict(orientation="landscape", minimum=[480, 270], cases=list(cases))


class DevicePlanTests(unittest.TestCase):
    def run_cli(self, status, *batches):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            script = shutil.copy(SKILL / "scripts/plan.py", root)
            paths = []
            for i, obj in enumerate(batches):
                path = root / f"cases-{i}.json"
                text = obj if isinstance(obj, str) else json.dumps(obj)
                path.write_text(text, encoding="utf-8-sig")
                paths.append(path)
            proc = subprocess.run([sys.executable, "-I", script, *paths], cwd=root,
                                  capture_output=True, encoding="utf-8", timeout=10)
            self.assertEqual(proc.returncode, status, (proc.stdout, proc.stderr))
            reports = json.loads(proc.stdout)
            self.assertEqual(len(reports), len(paths))
            return reports

    def test_bundled_profiles(self):
        reports = self.run_cli(0, *((SKILL / "assets" / name).read_text(encoding="utf-8")
                                    for name in ["landscape.json", "portrait.json"]))
        self.assertTrue(all(row["matched"] for report in reports for row in report["results"]))
        horizontal = {row["id"]: row for row in reports[0]["results"]}
        self.assertEqual(horizontal["lower"]["rect"], [0, 370, 1200, 350])
        self.assertEqual(horizontal["right"]["rect"], [580, 0, 860, 600])
        self.assertEqual(horizontal["book"]["notice"], [0, 0, 590, 720])

    def test_guide_as_written(self):
        guide = (SKILL / "references/planner.md").read_text(encoding="utf-8")
        doc = json.loads(guide.split("```json")[1].split("```")[0])
        rows = self.run_cli(0, doc)[0]["results"]
        self.assertEqual([row["reason"] for row in rows],
                         ["ok", "ok", "orientation", "size", "segments", "ok"])
        self.assertTrue(all(row["matched"] for row in rows))
        self.assertEqual(rows[1]["rect"], [47, 0, 750, 369])
        self.assertEqual(rows[4]["notice"], [0, 0, 590, 720])
        self.assertIsNone(rows[4]["rect"])
        self.assertEqual(rows[5]["rect"], [0, 370, 1200, 338])

    def test_filter_before_picking_and_tie_break(self):
        cases = landscape(
            dict(id="large vertical", viewport=[1300, 750],
                 segments=[[0, 0, 600, 750], [640, 0, 660, 410]]),
            dict(id="equal areas", viewport=[1200, 800],
                 segments=[[610, 420, 590, 380], [610, 0, 590, 380], [0, 0, 590, 380]]),
            dict(id="touch", viewport=[960, 270.5],
                 segments=[[0, 0, 480, 270.5], [480, 0, 480, 270.5]], insets=[0, .5, 0, 0]),
            dict(id="no intersection", viewport=[920, 300], segments=[[0, 0, 30, 300]],
                 insets=[30, 0, 0, 0]))
        snapped, continuous = self.run_cli(0, cases, dict(cases, snap=False))
        a, b, c, d = snapped["results"]
        self.assertEqual(a["rect"], [640, 0, 660, 410])
        self.assertEqual(b["rect"], [0, 0, 590, 380])
        self.assertIsNone(c["rect"])
        self.assertEqual(c["notice"], [0, 1, 480, 269])
        self.assertEqual(continuous["results"][2]["rect"], [0, .5, 480, 270])
        self.assertIsNone(d["notice"])
        self.assertEqual(d["usable"], [])
        self.assertEqual(d["mode"], "gate")

    def test_single_orientation_and_thresholds(self):
        wide = landscape(dict(id="square", viewport=[480, 480]),
                         dict(id="narrow", viewport=[479.99, 270]),
                         dict(id="short", viewport=[480, 269.99]),
                         dict(id="wrong", viewport=[700, 701], segments=[[0, 0, 700, 300]]))
        tall = dict(orientation="portrait", minimum=[270, 480], cases=[
            dict(id="exact", viewport=[270, 480]), dict(id="square", viewport=[480, 480]),
            dict(id="wrong", viewport=[701, 700]), dict(id="short", viewport=[270, 479])])
        a, b = self.run_cli(0, wide, tall)
        self.assertEqual([r["reason"] for r in a["results"]], ["ok", "size", "size", "orientation"])
        self.assertEqual([r["reason"] for r in b["results"]], ["ok", "ok", "orientation", "size"])

    def test_rejected_input_and_exit_precedence(self):
        valid = dict(id="d", viewport=[1024, 768])
        bad = [landscape(), landscape(valid, valid), dict(landscape(valid), orientation="both"),
               dict(landscape(valid), snap=1),
               dict(landscape(valid), minimum=[1, 0]), '{"cases":[],"cases":[]}', 'bad json']
        for change in [dict(id=" "), dict(viewport=[True, 100]), dict(viewport=[float("inf"), 1]),
                       dict(insets=[0, 0, 1024, 0]), dict(segments=[]), dict(expect="yes"),
                       dict(segments=[[0, 0, 500, 400], [490, 0, 500, 400]]),
                       dict(segments=[[980, 0, 120, 240]]), dict(segments=[[0, 0, 0, 200]]),
                       dict(segments=[[-2, 0, 500, 500]]), dict(segment=[[0, 0, 100, 100]])]:
            bad.append(landscape(dict(valid, **change)))
        mismatch = landscape(dict(valid, expect="gate"))
        self.assertFalse(self.run_cli(1, mismatch)[0]["results"][0]["matched"])
        reports = self.run_cli(2, *bad, mismatch)
        self.assertTrue(all(row.get("error") for row in reports[:-1]))
        self.assertEqual(reports[-1]["results"][0]["mode"], "play")
