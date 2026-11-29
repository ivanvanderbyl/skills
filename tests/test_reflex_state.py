"""Tests for skills/reflex-pattern/scripts/reflex_state.py. Run: python3 -m unittest discover tests"""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HELPER = Path(__file__).resolve().parent.parent / "skills/reflex-pattern/scripts/reflex_state.py"


def run(repo, *args):
    result = subprocess.run([sys.executable, "-I", str(HELPER), *args, "--repo", str(repo)], capture_output=True, text=True)
    return result.returncode, (json.loads(result.stdout) if result.returncode == 0 else result.stderr)


def schema_1_project(root, decisions):
    state = root / ".reflex"
    (state / "runs").mkdir(parents=True)
    (state / "evidence").mkdir()
    (state / "status.md").write_text("# Status\n")
    (state / "decisions.md").write_text("# Decisions\n" + decisions)
    paths = {"status": ".reflex/status.md", "decisions": ".reflex/decisions.md", "runs": ".reflex/runs", "evidence": ".reflex/evidence"}
    (state / "manifest.json").write_text(json.dumps({"schema_version": 1, "paths": paths}))
    return state


class Migrate(unittest.TestCase):
    def test_refuses_old_decision_headings_then_numbers_after_renamed_ones(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            state = schema_1_project(root, "\n## D1 · First\n\nText.\n\n## D2 · Second\n\nText.\n")

            code, message = run(root, "migrate")
            self.assertEqual(code, 2)
            self.assertIn("## D1 · First", message)
            self.assertEqual(json.loads((state / "manifest.json").read_text())["schema_version"], 1)

            decisions = state / "decisions.md"
            decisions.write_text(decisions.read_text().replace("## D1 ·", "## D-001 ·").replace("## D2 ·", "## D-002 ·"))
            code, result = run(root, "migrate")
            self.assertEqual(code, 0, result)
            code, result = run(root, "decide", "--title", "Third", "--decision", "d", "--reason", "r",
                               "--authority", "assumption", "--authority-ref", "default")
            self.assertEqual(code, 0, result)
            self.assertEqual(result["id"], "D-003")


class SkillCopy(unittest.TestCase):
    def test_next_reports_a_state_written_by_another_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(run(root, "init")[0], 0)
            code, view = run(root, "next")
            self.assertEqual(code, 0)
            self.assertEqual(view["skill_copy"]["digest"], view["skill_copy"]["recorded_digest"])
            self.assertNotIn("copy of the skill", view["do"])

            manifest_path = root / ".reflex/manifest.json"
            manifest = json.loads(manifest_path.read_text())
            manifest["skill"]["digest"] = "0" * 16
            manifest_path.write_text(json.dumps(manifest))
            code, view = run(root, "next")
            self.assertIn("differs from the one that last recorded this state", view["do"])

            self.assertEqual(run(root, "init")[0], 0)
            code, view = run(root, "next")
            self.assertNotIn("differs", view["do"])


if __name__ == "__main__":
    unittest.main()
