"""Contract tests for the copied skill, independent of any game checkout."""
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "game-creator"
sys.path.insert(0, str(SKILL / "scripts"))
from checkpoint import advance, fingerprint
from local_runtime import Conflict, Events, SQLiteSlots


class MemorySlots:
    def __init__(self):
        self.rows = {}

    def load(self, slot):
        return self.rows.get(slot, (0, None))

    def commit(self, slot, expected, payload):
        if self.load(slot)[0] != expected:
            raise Conflict(slot)
        self.rows[slot] = (expected + 1, payload)
        return expected + 1


class Checkpoints(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((SKILL / "assets/lighthouse.json").read_text(encoding="utf-8"))
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.store = SQLiteSlots(self.db)
        self.events = Events("pilot")

    def test_installed_copy_and_process_restarts(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            copy = shutil.copytree(SKILL, root / "installed skill")
            args = [sys.executable, "-I", "-B", copy / "scripts/checkpoint.py",
                    copy / "assets/lighthouse.json", "direct"]
            def invoke(*command):
                p = subprocess.run([*args, *command, "--slot", "pilot", "--db", root / "save.db"],
                                   cwd=root, capture_output=True, encoding="utf-8", timeout=10)
                self.assertEqual(p.returncode, 0, p.stderr)
                return json.loads(p.stdout)

            self.assertEqual(invoke()["revision"], 0)
            first = invoke("1", "q1")
            self.assertEqual(first["events"][0]["event_id"], "q1:0")
            self.assertEqual(first["events"][0]["commit_ms"], 1240)
            resume = invoke()
            self.assertEqual((resume["events"], resume["targets"], resume["stock"]), ([], ["a"], {"oil": 1}))
            duplicate = invoke("1", "q1")
            self.assertEqual(duplicate, dict(resume, duplicate=True))
            second = invoke("2", "q2")
            self.assertEqual((second["revision"], second["stock"], second["targets"]), (2, {"oil": 0}, ["a", "b"]))
            self.assertEqual(invoke("1", "q1"), dict(second, duplicate=True, events=[]))

    def test_same_rules_with_another_store_and_new_content(self):
        # Substitute every content ID as well as the cost. No code changes.
        config = json.loads(json.dumps(self.config).replace("oil", "crystal")
                            .replace("light_beacon", "open_gate").replace("beacon_lit", "gate_opened"))
        config["abilities"]["open_gate"]["cost"] = 2
        for store in (MemorySlots(), self.store):
            result = []
            bus = Events("gates")
            bus.subscribe(result.append)
            row = advance(store, bus, config, "direct", 1, "open")
            self.assertEqual(row["stock"], {"crystal": 0})
            self.assertEqual(result[0].kind, "gate_opened")
            with self.assertRaisesRegex(ValueError, "insufficient"):
                advance(store, bus, config, "direct", 2, "again")
            self.assertEqual(store.load("gates")[0], 1)
            self.assertEqual(len(result), 1)

    def test_readonly_failure_and_stale_writers(self):
        observed = []
        self.events.subscribe(observed.append)
        self.db.execute("PRAGMA query_only=ON")
        with self.assertRaises(sqlite3.OperationalError):
            advance(self.store, self.events, self.config, "direct", 1, "q1")
        self.assertEqual(self.store.load("pilot"), (0, None))
        self.assertFalse(observed)
        self.db.execute("PRAGMA query_only=OFF")
        advance(self.store, self.events, self.config, "direct", 1, "q1")
        old = self.store.load("pilot")
        with self.assertRaises(Conflict):
            self.store.commit("pilot", 0, "stale")
        advance(self.store, self.events, self.config, "direct", 2, "q2")
        with self.assertRaises(Conflict):
            self.store.commit("pilot", *old)
        self.assertEqual(self.store.load("pilot")[0], 2)

    def test_migration_and_corrupt_saves(self):
        binding = fingerprint(self.config, self.config["cases"]["direct"])
        legacy = dict(schema=1, binding=binding, ids=["q1"])
        self.store.commit("pilot", 0, json.dumps(legacy))
        for _ in range(2):
            self.assertEqual(advance(self.store, self.events, self.config, "direct")["targets"], ["a"])
            self.assertEqual(self.store.load("pilot")[1], json.dumps(legacy))
        advance(self.store, self.events, self.config, "direct", 2, "q2")
        self.assertEqual(json.loads(self.store.load("pilot")[1])["schema"], 2)
        for bad in ("{", '{"schema":1,"schema":2}', json.dumps(dict(legacy, schema=999)),
                    json.dumps(dict(legacy, ids=[])), json.dumps(dict(legacy, binding="changed"))):
            store = MemorySlots()
            store.commit("pilot", 0, bad)
            with self.assertRaises(ValueError):
                advance(store, self.events, self.config, "direct", 2, "q2")
            self.assertEqual(store.load("pilot"), (1, bad))

    def test_duplicate_id_and_slot_isolation(self):
        advance(self.store, self.events, self.config, "direct", 1, "q1")
        with self.assertRaisesRegex(ValueError, "reused"):
            advance(self.store, self.events, self.config, "direct", 2, "q1")
        self.config["abilities"]["light_beacon"]["cost"] = 2
        with self.assertRaisesRegex(ValueError, "changed"):
            advance(self.store, self.events, self.config, "direct", 2, "q2")
        self.assertFalse(advance(self.store, Events("other"), self.config, "direct", 1, "q1")["duplicate"])
        self.assertEqual(self.store.load("pilot")[0], 1)

    def test_listener_changes_take_effect_at_safe_boundaries(self):
        received = []

        def replace_listener(event):
            stop()
            cancel_self()
            self.events.subscribe(received.append)

        cancel_self = self.events.subscribe(replace_listener)
        stop = self.events.subscribe(received.append)
        advance(self.store, self.events, self.config, "direct", 1, "q1")
        self.assertFalse(received)
        advance(self.store, self.events, self.config, "direct", 2, "q2")
        self.assertEqual([event.event_id for event in received], ["q2:0"])
        with self.assertRaisesRegex(ValueError, "scope"):
            Events("other").publish(received[0])

    def test_fan_out_lifecycle_failure_and_reentry(self):
        received = []
        def nested(_):
            advance(self.store, self.events, self.config, "direct", 2, "q2")
        def observe(event):
            received.append((event.event_id, self.store.load(event.scope)[0]))
        cancel = self.events.subscribe(nested)
        old = self.events.subscribe(observe)
        with self.assertRaises(ValueError):
            self.events.subscribe(observe)
        first = advance(self.store, self.events, self.config, "direct", 1, "q1")
        self.assertEqual(len(first["observer_errors"]), 1)
        self.assertEqual(received, [("q1:0", 1)])
        cancel()
        old()
        self.events.subscribe(observe)
        old()
        advance(self.store, self.events, self.config, "direct", 2, "q2")
        self.assertEqual(received, [("q1:0", 1), ("q2:0", 2)])
