import importlib.util
import unittest
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "skills/game-creator/scripts/route_check.py"
SPEC = importlib.util.spec_from_file_location("route_check", PATH)
TOOL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(TOOL)


class Routes(unittest.TestCase):
    def setUp(self):
        self.nodes = {"a": {"active": 0, "to": ["b", "c"]},
                      "b": {"active": 50, "to": ["a", "d"]},
                      "c": {"active": 20, "to": ["d"]},
                      "d": {"active": 7, "to": []}}
        self.graph = {"start": "a", "ends": ["d"], "nodes": self.nodes}

    def test_shortcut_despite_retry_cycle(self):
        self.assertEqual(TOOL.shortest(self.graph)["d"], {"seconds": 27, "path": ["a", "c", "d"]})

    def test_trap(self):
        self.nodes["b"]["to"] = ["b"]
        with self.assertRaises(ValueError):
            TOOL.shortest(self.graph)

    def test_reachability(self):
        self.nodes["a"]["to"] = ["c"]
        with self.assertRaises(ValueError):
            TOOL.shortest(self.graph)

    def test_duration(self):
        for bad in [-1, True, float("nan")]:
            self.nodes["c"]["active"] = bad
            with self.assertRaises(ValueError):
                TOOL.shortest(self.graph)
