import json
import tempfile
import unittest
from pathlib import Path

from showmyrig.collect_architecture import collect


class ArchitectureMarkerTests(unittest.TestCase):
    def test_collects_named_components_without_reading_contents(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "rook-dashboard" / "src" / "kanban").mkdir(parents=True)
            (root / "working-notes" / "_site").mkdir(parents=True)
            (root / "telegram-bridge.service").write_text("private unit body")
            data = collect([("ops", root)])
            text = json.dumps(data)
            types = {o["typ"] for o in data["objekte"]}
            self.assertIn("dashboard", types)
            self.assertIn("website", types)
            self.assertIn("dienst", types)
            self.assertNotIn("private unit body", text)
            self.assertTrue(all(o["luecken"] for o in data["objekte"]))

