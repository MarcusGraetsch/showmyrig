import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from showmyrig.collect_agents import Scope, collect, main
from showmyrig.build import normalize, render

SECRET = "PRIVATE-CONTENT-MUST-NEVER-LEAVE"


class AgentCollectorTests(unittest.TestCase):
    def test_codex_and_claude_metadata_without_content(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            codex = root / "codex"
            claude = root / "claude"
            (codex / "skills" / "review").mkdir(parents=True)
            (codex / "skills" / "review" / "SKILL.md").write_text("private prompt text")
            (claude / "plugins" / "safe-plugin").mkdir(parents=True)
            (claude / "hooks").mkdir()
            (claude / "settings.json").write_text(json.dumps({
                "model": "claude-3-7-sonnet",
                "mcpServers": {"local-tools": {"command": "private-command"}},
                "env": {"SECRET_TOKEN": "do-not-export"},
            }))
            result = collect(codex_root=codex, claude_root=claude)
            text = json.dumps(result)
            self.assertIn("Codex", text)
            self.assertIn("Claude Code", text)
            self.assertIn("review", text)
            self.assertIn("safe-plugin", text)
            self.assertIn("local-tools", text)
            self.assertNotIn("private prompt text", text)
            self.assertNotIn("private-command", text)
            self.assertNotIn("do-not-export", text)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.oc = self.base / "oc"
        self.hm = self.base / "hm"
        self.ws = self.base / "workspace"
        for root in (self.oc, self.hm, self.ws):
            root.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def write(self, root, rel, data):
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data) if not isinstance(data, str) else data)
        return p

    def test_openclaw_metadata_links_and_no_private_payloads(self):
        self.write(self.oc, "openclaw.json", {
            "agents": {"defaults": {"model": {"primary": "provider/model-a"},
                                    "skills": ["search"]},
                       "list": [{"id": "research", "workspace": "/private/" + SECRET},
                                {"id": "limited", "skills": []}]},
            "skills": {"entries": {"search": {"enabled": True, "apiKey": SECRET},
                                  "disabled": {"enabled": False},
                                  "sk-proj-abcdefghi": {"enabled": True}}},
            "plugins": {"entries": {"bridge": {"enabled": False, "config": {"token": SECRET}}}},
            "mcp": {"servers": {"docs": {"url": "https://private/" + SECRET, "headers": {"Authorization": SECRET}}}}
        })
        self.write(self.ws, "skills/review/SKILL.md", SECRET)
        self.write(self.oc, "workspace/skills/edit/SKILL.md", SECRET)
        self.write(self.oc, "plugins/bridge/openclaw.plugin.json", SECRET)
        self.write(self.oc, ".env", SECRET)
        self.write(self.oc, "sessions/content.json", SECRET)
        jobs = self.write(self.base, "explicit-jobs.json", {"jobs": [
            {"id": SECRET, "name": SECRET, "enabled": True, "agentId": "research",
             "schedule": {"kind": "cron", "expr": "0 9 * * 1"},
             "payload": {"message": SECRET}, "delivery": {"to": SECRET}},
            {"name": SECRET, "schedule": {"kind": "at", "at": SECRET}}
        ]})
        data = collect(self.oc, jobs_json=jobs, host_source="linux", openclaw_workspaces=[self.ws])
        raw = json.dumps(data)
        for hidden in (SECRET, "sk-proj-abcdefghi", str(self.oc), "https://", "payload", "apiKey"):
            self.assertNotIn(hidden, raw)
        by_name = {o["name"]: o for o in data["objekte"]}
        self.assertIn("review", by_name)
        self.assertIn("edit", by_name)
        self.assertEqual(by_name["bridge"]["status"], "disabled (config)")
        self.assertTrue(any(r["art"] == "allows_skill" for r in by_name["research"]["beziehungen"]))
        self.assertFalse(any(r["art"] == "allows_skill" for r in by_name["limited"]["beziehungen"]))
        self.assertTrue(any(r["art"] == "configured_for" for r in by_name["Scheduled workflow 1"]["beziehungen"]))
        self.assertEqual(by_name["Schedule 1"]["attribute"]["cron"], "0 9 * * 1")
        self.assertEqual(by_name["Schedule 2"]["attribute"], {})
        self.assertFalse(any(r["art"] in ("uses", "runs_on", "nutzt") for o in data["objekte"] for r in o["beziehungen"]))
        path = self.write(self.base, "inventory.json", data)
        host = self.write(self.base, "host.json", {"objekte":[{"id":"host","name":"Example host","typ":"host"}]})
        model = normalize([("agents", path), ("linux", host)])
        self.assertFalse(model["warnings"])
        self.assertIn("located_on", {e["type"] for e in model["edges"]})
        self.assertIn("configured_for", {e["type"] for e in model["edges"]})
        self.assertNotIn(SECRET, render(model))

    def test_hermes_profiles_and_jobs(self):
        # JSON is a valid YAML subset; parser may be unavailable without agent extras.
        self.write(self.hm, "config.yaml", {"model": {"default": "vendor/example", "api_key": SECRET},
                   "mcp_servers": {"tools": {"env": {"TOKEN": SECRET}}},
                   "plugins": {"example": {"enabled": True}}})
        self.write(self.hm, "skills/category/report/SKILL.md", SECRET)
        self.write(self.hm, "cron/jobs.json", {"jobs": [{"enabled": True, "skills": ["report"],
                  "schedule": {"kind": "interval", "minutes": 60}, "prompt": SECRET}]})
        other = self.base / "other"
        other.mkdir()
        data = collect(hermes_roots=[self.hm, other])
        self.assertNotIn(SECRET, json.dumps(data))
        self.assertEqual(2, sum(o["typ"] == "agent" for o in data["objekte"]))
        self.assertFalse(any(r["art"] == "configured_for" for o in data["objekte"] for r in o["beziehungen"]))
        self.assertTrue(any(r["art"] == "configured_in" for o in data["objekte"] if o["typ"] == "workflow" for r in o["beziehungen"]))
        self.assertTrue(any(r["art"] == "configured_skill" for o in data["objekte"] for r in o["beziehungen"]))
        self.assertTrue(any(o["name"] == "report" and o["status"] == "skill files present" for o in data["objekte"]))
        self.assertEqual(len(data["objekte"]), len({o["id"] for o in data["objekte"]}))

    def test_no_follow_and_missing_or_large_config(self):
        bad = self.write(self.base, "private.json", {"agents": {"list": [{"id": "should-not-appear"}]}})
        (self.oc / "openclaw.json").symlink_to(bad)
        self.assertIsNone(Scope(self.oc).load("openclaw.json"))
        self.assertNotIn("should-not-appear", json.dumps(collect(self.oc)))
        (self.oc / "openclaw.json").unlink()
        self.write(self.oc, "openclaw.json", "x" * 100)
        with patch("showmyrig.collect_agents.MAX_BYTES", 10):
            self.assertIsNone(Scope(self.oc).load("openclaw.json"))
        self.assertIsNone(Scope(self.oc).load("../private.json"))
        self.assertIsNone(Scope(self.oc).load("openclaw.json"))

    def test_cli_exclusive_private_output(self):
        out = self.base / "out.json"
        args = ["--openclaw-root", str(self.oc), "--output", str(out)]
        self.assertEqual(0, main(args))
        self.assertEqual(0o600, out.stat().st_mode & 0o777)
        self.assertEqual(1, main(args))
        self.assertEqual(1, main(["--output", str(self.base / "bad.json")]))


if __name__ == "__main__":
    unittest.main()
