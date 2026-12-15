"""Exercise the documented viewport CLI with independent layout cases."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "skills" / "game-creator" / "scripts" / "viewport.py"


class ViewportTests(unittest.TestCase):
    def run_view(self, mode, *args, status=0):
        process = subprocess.run(
            [sys.executable, str(TOOL), "--design", "1600x900", "--mode", mode, *args],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(process.returncode, status, process.stderr + process.stdout)
        self.assertNotIn("Traceback", process.stderr)
        if status != 2:
            return json.loads(process.stdout)

    def test_landscape_to_portrait(self):
        wide, tall = self.run_view("cover", "--view", "1920x1080", "--view",
                                   "900x1600@0,60,0,60", "--protect", "1200,350,160,120", status=1)
        self.assertTrue(wide["passed"])
        self.assertEqual(tall["safe_design_ltrb"], [546.875, 33.75, 1053.125, 866.25])
        self.assertEqual(tall["failures"], [{"rect": 1, "edges": ["right"],
                                             "visibility": "outside", "safe_fraction": 0.0}])

    def test_centered_marker_survives_portrait(self):
        self.run_view("cover", "--view", "900x1600@0,60,0,60", "--protect", "720,350,160,120")

    def test_letterbox_ignores_cutout_in_margins(self):
        row, = self.run_view("contain", "--view", "2400x900@300,0,0,0",
                             "--protect", "0,0,1600,900")
        self.assertEqual(row["offset_xy"], [400, 0])
        self.assertEqual(row["safe_design_ltrb"], [0, 0, 1600, 900])

    def test_asymmetric_insets_and_edge_contact(self):
        row, = self.run_view("width", "--view", "800x450@25,0,0,10",
                             "--protect", "50,0,1550,880", "--protect", "49,0,1551,881", status=1)
        failure, = row["failures"]
        self.assertEqual(failure["rect"], 2)
        self.assertEqual(failure["edges"], ["left", "bottom"])
        self.assertEqual(failure["visibility"], "partial")
        self.assertAlmostEqual(failure["safe_fraction"], 1550 * 880 / (1551 * 881))

    def test_half_visible_marker_and_adjacent_outside(self):
        row, = self.run_view("cover", "--view", "900x900", "--protect", "1200,350,100,120",
                             "--protect", "1250,350,100,120", status=1)
        self.assertEqual([failure["safe_fraction"] for failure in row["failures"]], [0.5, 0.0])

    def test_fixed_height_exposes_more_world_on_ultrawide(self):
        row, = self.run_view("height", "--view", "2400x900")
        self.assertEqual(row["safe_design_ltrb"], [-400, 0, 2000, 900])

    def test_content_fully_obscured(self):
        row, = self.run_view("contain", "--view", "1600x3200@0,2100,0,0", status=1)
        self.assertIsNone(row["safe_design_ltrb"])

    def test_invalid_input(self):
        for view in ("0x500", "800x450@400,0,400,0", "800x450@0,-1,0,10", "900x1600@"):
            with self.subTest(view=view):
                self.run_view("height", "--view", view, status=2)
        self.run_view("cover", "--view", "800x450", "--protect", "1590,0,11,10", status=2)


if __name__ == "__main__":
    unittest.main()
