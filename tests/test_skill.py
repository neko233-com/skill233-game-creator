"""Behavioral checks for the bundled fixture and integrity checks for the skill."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "game-creator"
FIXTURE = SKILL / "assets" / "lighthouse.json"
TOOL = SKILL / "scripts" / "game_config.py"


class ConfigTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "test.json"
        self.data = json.loads(FIXTURE.read_text(encoding="utf-8"))
        self.direct = self.data["cases"]["direct"]

    def run_cli(self, *args, status=0):
        p = subprocess.run([sys.executable, "-X", "utf8", str(TOOL), *args],
                           encoding="utf-8", capture_output=True, timeout=10)
        self.assertEqual(p.returncode, status, p.stdout + p.stderr)
        self.assertNotIn("Traceback", p.stderr)
        return p

    def save(self):
        self.file.write_text(json.dumps(self.data), encoding="utf-8")

    def test_baseline(self):
        self.run_cli("check", FIXTURE)
        rows = json.loads(self.run_cli("simulate", FIXTURE).stdout)
        self.assertEqual(rows["shortage"]["step"], 2)
        self.assertEqual(rows["detour"]["events"], ["beacon_lit"] * 2)
        first = rows["direct"]["trace"][0]
        self.assertEqual((first["commit_ms"], first["free_ms"], first["ready_ms"]),
                         (1240, 1600, 2040))

    def test_candidate_preserves_source_and_refuses_overwrite(self):
        original = FIXTURE.read_bytes()
        args = ("edit", FIXTURE, "light_beacon", "--cost", "2", "--out", self.file)
        result = json.loads(self.run_cli(*args, status=1).stdout)
        for key, step in {"direct": 2, "shortage": 1, "detour": 3}.items():
            self.assertEqual(result[key]["result"], "insufficient")
            self.assertEqual(result[key]["step"], step)
            self.assertFalse(result[key]["passed"])
        self.assertEqual(original, FIXTURE.read_bytes())
        saved = self.file.read_bytes()
        self.run_cli(*args, status=2)
        self.assertEqual(saved, self.file.read_bytes())

    def test_new_balance_changes_remainder(self):
        self.data["abilities"]["light_beacon"]["cost"] = 2
        self.data["resources"]["oil"]["cap"] = 4
        for name, case in self.data["cases"].items():
            case["start"]["oil"] = 4 if name == "direct" else 3
        self.save()
        report = json.loads(self.run_cli("simulate", self.file, status=1).stdout)
        self.assertEqual(report["shortage"]["final"], {"oil": 1})
        self.data["cases"]["shortage"]["expect"]["final"]["oil"] = 1
        self.save()
        self.run_cli("check", self.file)

    def test_cooldown_and_recovery_boundaries(self):
        for t, reason in [(1599, "busy"), (1600, "cooldown"), (2039, "cooldown"), (2040, "ok")]:
            with self.subTest(at_ms=t):
                self.direct["steps"][1]["at_ms"] = t
                self.save()
                report = self.run_cli("simulate", self.file, status=int(reason != "ok"))
                self.assertEqual(json.loads(report.stdout)["direct"]["result"], reason)

    def test_same_target_is_not_charged_twice(self):
        self.direct["steps"][1]["target"] = "a"
        self.save()
        row = json.loads(self.run_cli("simulate", self.file, status=1).stdout)["direct"]
        self.assertEqual((row["result"], row["final"], row["events"]),
                         ("used", {"oil": 1}, ["beacon_lit"]))

    def test_overflow(self):
        self.data["cases"]["detour"]["steps"][0]["amount"] = 6
        self.save()
        row = json.loads(self.run_cli("simulate", self.file, status=1).stdout)["detour"]
        self.assertEqual(row["trace"][0]["overflow"], 4)
        self.assertEqual(row["final"]["oil"], 1)

    def test_event_sequence_is_checked(self):
        self.direct["expect"]["events"].pop()
        self.save()
        self.run_cli("check", self.file, status=1)

    def test_invalid_edit_has_no_output(self):
        self.run_cli("edit", FIXTURE, "light_beacon", "--commit-ms", "601",
                     "--out", self.file, status=2)
        self.assertFalse(self.file.exists())

    def test_bad_inputs(self):
        for obj, key, bad in [
            (self.direct["steps"][1], "at_ms", 50),
            (self.direct["steps"][0], "use", "missing"),
            (self.direct["start"], "oil", True),
            (self.direct["start"], "oil", -1),
            (self.data["abilities"]["light_beacon"], "event", "missing"),
            (self.data, "schema", 9),
        ]:
            with self.subTest(key=key, value=bad):
                original = obj[key]
                obj[key] = bad
                self.save()
                self.run_cli("check", self.file, status=2)
                obj[key] = original
        self.file.write_text('{"schema": 1, "schema": 1}', encoding="utf-8")
        self.assertIn("duplicate", self.run_cli("check", self.file, status=2).stderr)


class PackageTests(unittest.TestCase):
    def test_standalone_install(self):
        # A copied skill must work without the host repository or game checkout.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            copied = shutil.copytree(SKILL, root / "game-creator")
            for name, args in [
                ("game_config.py", ["check", str(copied / "assets" / "lighthouse.json")]),
                ("viewport.py", ["--design", "1600x900", "--view", "390x844", "--mode", "cover",
                                 "--protect", "720,350,160,120"]),
            ]:
                subprocess.run([sys.executable, "-I", str(copied / "scripts" / name), *args],
                               cwd=root, check=True, capture_output=True, timeout=10)

    def test_reachable_resources(self):
        seen = set()
        queue = [SKILL / "SKILL.md"]
        while queue:
            path = queue.pop()
            if path in seen:
                continue
            seen.add(path)
            self.assertTrue(path.is_file(), path)
            if path.suffix != ".md":
                continue
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                if "://" not in link and not link.startswith("#"):
                    child = (path.parent / link.split("#")[0]).resolve()
                    self.assertIn(SKILL, child.parents)
                    queue.append(child)
        for folder in ("references", "scripts", "assets"):
            for path in (SKILL / folder).iterdir():
                if path.is_file():
                    self.assertIn(path, seen)


if __name__ == "__main__":
    unittest.main()
