import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock

import prepare


class UpstreamTests(unittest.TestCase):
    def test_stable_tags(self):
        refs = """a refs/tags/v1.8.1
b refs/tags/v1.10.0
c refs/tags/v1.10.0^{}
d refs/tags/v1.11.0
e refs/tags/v1.12.0-pre
f refs/tags/v1.14.0-rc1
"""
        with mock.patch.object(prepare, "command", return_value=refs):
            self.assertEqual(prepare.latest("repo", "v", "v1.8.1"), ("v1.10.0", "c"))
            with self.assertRaises(SystemExit):
                prepare.latest("repo", "v", "v1.0.0")

    def test_pinned_release_requires_exact_next_code(self):
        lock = {"android": {"versionCode": 7}}
        with mock.patch.object(prepare, "build_candidate", return_value=True) as build:
            for invalid in (None, 7, 9):
                with self.assertRaises(SystemExit):
                    prepare.rebuild(lock, invalid)
            build.assert_not_called()
            self.assertTrue(prepare.rebuild(lock, 8))
            build.assert_called_once_with(lock)

    def test_daily_update_builds_at_most_one_candidate(self):
        for orca, tailscale, dry_run in (
            (False, False, False), (True, False, False), (False, True, False),
            (True, True, False), (True, True, True),
        ):
            with self.subTest(orca=orca, tailscale=tailscale, dry_run=dry_run), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                lock = {"orca": {"tag": "android-v1.0.0", "commit": "old"},
                        "tailscale": "v1.2.0", "android": {"versionCode": 7}}
                tags = [("android-v1.0.1" if orca else "android-v1.0.0", "new"),
                        ("v1.2.1" if tailscale else "v1.2.0", "sha")]
                with (mock.patch.object(prepare, "ROOT", root),
                      mock.patch.dict(os.environ, GITHUB_OUTPUT=str(root / "output")),
                      mock.patch.object(prepare, "latest", side_effect=tags) as latest,
                      mock.patch.object(prepare, "apply_patches") as replay,
                      mock.patch.object(prepare, "update_go") as go,
                      mock.patch.object(prepare, "command", return_value="tree")):
                    changed = prepare.prepare(lock, "both", dry_run)
                self.assertEqual([c.args[0] for c in latest.call_args_list], [prepare.ORCA, prepare.TAILSCALE])
                self.assertEqual(changed, (orca or tailscale) and not dry_run)
                self.assertEqual(replay.call_count, int(changed))
                self.assertEqual(go.call_count, int(changed and tailscale))
                self.assertEqual(lock["android"]["versionCode"], 8 if changed else 7)
                self.assertEqual(lock["orca"]["commit"], "new" if changed and orca else "old")
                self.assertEqual(lock["tailscale"], "v1.2.1" if changed and tailscale else "v1.2.0")
                self.assertEqual((root / "upstream.lock").exists(), changed)
                for tag, _ in tags:
                    self.assertIn(tag, (root / "output").read_text())

    def test_second_lookup_failure_cannot_publish_a_partial_update(self):
        lock = {"orca": {"tag": "android-v1.0.0"}, "tailscale": "v1.2.0"}
        with mock.patch.object(prepare, "latest", side_effect=[("android-v1.0.1", "new"), OSError()]), \
             mock.patch.object(prepare, "build_candidate") as build:
            with self.assertRaises(OSError):
                prepare.prepare(lock, "both")
        build.assert_not_called()
        self.assertEqual(lock["orca"]["tag"], "android-v1.0.0")

    def test_no_change(self):
        lock = {"orca": {"tag": "android-v1.2.3"}, "tailscale": "v1.2.4"}
        with mock.patch.object(prepare, "latest", return_value=("android-v1.2.3", "a")):
            self.assertFalse(prepare.prepare(lock, "orca"))
        with mock.patch.object(prepare, "latest", return_value=("v1.2.3", "a")):
            self.assertFalse(prepare.prepare(lock, "tailscale"))
        with mock.patch.object(prepare, "latest", return_value=("v1.2.5", "a")):
            self.assertFalse(prepare.prepare(lock, "tailscale", True))

    def test_replay_uses_our_version_code_and_checks_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            app = repo / "mobile/app.json"
            app.parent.mkdir(parents=True)
            app.write_text('{"expo":{"android":{"versionCode":41}}}\n')
            def git(*args):
                return prepare.command("git", *args, cwd=repo)
            git("init", "-q", "--object-format=sha1")
            git("add", ".")
            git("-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-qm", "fixture")
            git("tag", "android-v1.2.3")
            (base / "patches").mkdir()
            (base / "patches/0001-example.patch").write_text(
                "diff --git a/test b/test\nnew file mode 100644\n--- /dev/null\n+++ b/test\n@@ -0,0 +1 @@\n+ok\n")
            lock = {"android": {"versionCode": 55}, "orca": {"repository": prepare.ORCA,
                    "tag": "android-v1.2.3", "commit": git("rev-parse", "HEAD")}}
            dest = base / "test"
            with mock.patch("replay.ROOT", base):
                prepare.apply_patches(dest, repo, lock)
                actual = json.loads((dest / "mobile/app.json").read_text())
                self.assertEqual(actual["expo"]["android"]["versionCode"], 55)
                self.assertEqual((dest / "test").read_text(), "ok\n")
                lock["orca"]["commit"] = "0" * 40
                with self.assertRaisesRegex(SystemExit, "tag moved"):
                    prepare.apply_patches(base / "bad", repo, lock)
