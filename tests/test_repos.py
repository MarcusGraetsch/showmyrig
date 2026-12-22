import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from showmyrig.collect_repos import collect, repo_ref


class RepositoryCollectorTests(unittest.TestCase):
    def test_repository_url_removes_credentials_and_query(self):
        self.assertEqual(repo_ref("https://user:token@git.example.test/team/app.git?x=1"), "git.example.test/team/app.git")
        self.assertEqual(repo_ref("https://git.example.test/team/app.git?token=hidden"), "git.example.test/team/app.git")

    @patch("showmyrig.collect_repos.git")
    def test_collects_repository_and_pipeline_markers_without_content(self, git):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            repo = root / "app"
            (repo / ".git").mkdir(parents=True)
            (repo / ".github" / "workflows").mkdir(parents=True)
            (repo / ".github" / "workflows" / "deploy.yml").write_text("secret workflow content")
            (repo / "Dockerfile").write_text("private build content")
            def fake(args, cwd):
                if args == ["rev-parse", "--show-toplevel"]:
                    return str(repo) + "\n"
                if args == ["symbolic-ref", "--short", "HEAD"]:
                    return "main\n"
                if args[:2] == ["config", "--get-regexp"]:
                    return "remote.origin.url https://git.example.test/team/app.git?token=hidden\n"
                return ""
            git.side_effect = fake
            data = collect([("workspace", root)])
            text = json.dumps(data)
            self.assertIn("app", text)
            self.assertIn("deploy.yml", text)
            self.assertIn("Dockerfile", text)
            self.assertIn("git.example.test/team/app.git", text)
            self.assertNotIn("token=hidden", text)
            self.assertNotIn("secret workflow content", text)
            self.assertNotIn("private build content", text)

