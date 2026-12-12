"""Tests for skills/reflex-pattern/scripts/reflex_state.py. Run: python3 -m unittest discover tests"""

import hashlib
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


class Receipts(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "app.txt"
        self.source.write_text("before\n")
        self.ledger = self.root / ".reflex/ledger.json"
        self.call("init")
        self.call("target", "--name", "web", "--inputs", "app.txt")
        self.call("item", "--title", "Open a record", "--acceptance", "Shows the title", "--state", "active")
        self.call("start")

    def call(self, *args):
        code, result = run(self.root, *args)
        self.assertEqual(code, 0, result)
        return result

    def review_setup(self):
        def git(*args):
            return subprocess.check_output(["git", "-C", str(self.root), *args], text=True).strip()
        git("init", "-q")
        git("add", "app.txt", ".reflex/product.md")
        git("-c", "user.name=Fixture", "-c", "user.email=test@example.org", "commit", "-qm", "review revision")
        self.capture = self.root / ".reflex/evidence/capture.png"
        self.capture.parent.mkdir(exist_ok=True)
        return ("--revision", git("rev-parse", "HEAD"), "--implementer", "build", "--reviewer", "review")

    def test_ui_needs_independent_evidence_and_current_inventory(self):
        review = self.review_setup()
        self.call("item", "--id", "F-001", "--ui", "--behaviour", "Title")
        self.capture.write_bytes(b"capture")
        args = ("receipt", "--item", "F-001", "--command", "run", "--executed", "1", "--result", "passed")
        self.call(*args, "--check", "web:journey", "--behaviour", "B-001")
        def row():
            return self.call("next")["matrix"][0]
        self.assertEqual(row()["state"], "active")
        self.assertEqual(row()["checks"], {"web:visual": "not-run"})
        check = (*args, "--check", "web:visual")
        evidence = ("--evidence", ".reflex/evidence/capture.png")
        before = self.ledger.read_bytes()
        for flags in (review, evidence, (*review, *evidence, "--reviewer", " BUILD "),
                      (*review, *evidence, "--revision", "old"), (*review, *evidence, "--skipped", "1"),
                      (*review, "--evidence", "https://")):
            self.assertEqual(run(self.root, *check, *flags)[0], 2)
            self.assertEqual(self.ledger.read_bytes(), before)
        self.source.write_text("uncommitted")
        self.assertEqual(run(self.root, *check, *review, *evidence)[0], 2)
        self.source.write_text("before\n")
        self.call(*check, *review, *evidence)
        self.assertEqual(row()["state"], "verified")
        self.call("compact-evidence")
        self.assertTrue(self.capture.exists())
        self.call("item", "--id", "F-001", "--behaviour", "Retry")
        self.call(*args, "--check", "web:journey", "--behaviour", "B-002")
        self.assertEqual(row()["checks"]["web:visual"], "stale")
        self.assertEqual([c["state"] for c in row()["apps"]["web"]], ["present", "present"])
        self.call(*check, *review, *evidence)
        self.assertEqual(row()["state"], "verified")
        self.capture.unlink()
        self.assertEqual(row()["checks"]["web:visual"], "stale")

    def test_old_comparison_and_missing_identifier_never_clear_ui(self):
        review = self.review_setup()
        self.call("item", "--id", "F-001", "--ui-id", "missing.title")
        for kind in ("journey", "visual"):
            self.call("receipt", "--item", "F-001", "--check", "web:" + kind, "--command", "check",
                      "--result", "passed", "--executed", "1", "--evidence", "https://example.org/screen", *review)
        view = self.call("next")
        self.assertEqual(view["matrix"][0]["state"], "active")
        self.assertEqual(view["attention"][0]["state"], "identifier-missing")
        ledger = json.loads(self.ledger.read_text())
        del ledger["items"][0]["receipts"][-1]["reviewer"]
        self.ledger.write_text(json.dumps(ledger))
        self.assertEqual(self.call("next")["matrix"][0]["checks"]["web:visual"], "stale")

    def test_visual_reviews_must_cover_one_revision(self):
        review = self.review_setup()
        self.call("target", "--name", "ios", "--inputs", "app.txt")
        self.call("item", "--id", "F-001", "--ui")
        args = ("receipt", "--item", "F-001", "--result", "passed", "--command", "check", "--executed", "1",
                "--evidence", "https://example.org/review")
        self.call(*args, "--check", "ios:visual", *review)
        subprocess.check_call(["git", "-C", str(self.root), "-c", "user.name=Fixture",
                               "-c", "user.email=test@example.org", "commit", "-qm", "new build", "--allow-empty"])
        sha = subprocess.check_output(["git", "-C", str(self.root), "rev-parse", "HEAD"], text=True).strip()
        self.call(*args, "--check", "web:visual", *review, "--revision", sha)
        self.assertEqual(self.call("next")["matrix"][0]["checks"]["ios:visual"], "stale")
        self.call(*args, "--check", "ios:visual", *review, "--revision", sha)
        self.assertEqual(self.call("next")["matrix"][0]["checks"]["ios:visual"], "passed")

    def test_motion_and_visual_follow_selected_hosts_and_review_spec(self):
        review = self.review_setup()
        self.call("item", "--id", "F-001", "--motion", "--review-spec", ".reflex/product.md")
        self.call("target", "--name", "ios", "--inputs", "app.txt")
        for kind in ("motion", "visual"):
            self.call("receipt", "--item", "F-001", "--check", "web:" + kind, "--command", "inspect",
                      "--executed", "1", "--result", "passed", "--evidence", "https://example.org/report", *review)
        checks = self.call("next")["matrix"][0]["checks"]
        for kind in ("motion", "visual"):
            self.assertEqual(checks["web:" + kind], "passed")
            self.assertEqual(checks["ios:" + kind], "not-run")
        (self.root / ".reflex/product.md").write_text("new fixture")
        checks = self.call("next")["matrix"][0]["checks"]
        self.assertEqual(checks["web:motion"], "stale")
        self.assertEqual(checks["web:visual"], "stale")

    def test_scoped_user_exceptions_and_revocation(self):
        self.call("item", "--id", "F-001", "--ui", "--behaviour", "Retry")
        case = ("receipt", "--item", "F-001", "--check", "web:journey", "--result", "different",
                "--behaviour", "B-001", "--decision")
        waive = ("waive", "--item", "F-001", "--check", "web:visual", "--decision")
        def decide(scope, authority="user", *extra):
            return self.call("decide", "--title", "Decision", "--reason", "test", "--decision", "exception",
                             "--scope", scope, "--authority", authority, "--authority-ref", "fixture", *extra)["id"]
        scope = "F-001 web:journey B-001"
        for invalid in (decide(scope, "experiment"), decide("F-002 web:journey B-001")):
            self.assertEqual(run(self.root, *case, invalid)[0], 2)
        original = decide(scope, "assumption")
        confirmation = decide(scope, "user", "--confirms", original)
        self.call(*case, original)
        self.assertEqual(run(self.root, *waive, confirmation)[0], 2)
        waived = decide("F-001 web:visual")
        self.call(*waive, waived)
        self.assertEqual(self.call("next")["matrix"][0]["state"], "verified")
        decide(scope, "user", "--supersedes", confirmation)
        decide("F-001 web:visual", "user", "--supersedes", waived)
        row = self.call("next")["matrix"][0]
        self.assertEqual(row["state"], "active")
        self.assertEqual(row["apps"]["web"][0]["state"], "stale")
        self.assertEqual(row["checks"]["web:visual"], "not-run")

    def test_setup_starts_with_platform_core_and_page_choices(self):
        product = self.root / ".reflex/product.md"
        template = product.read_text()
        for term in ("web, iOS and Android", "Rust", "Foundation-free Swift", "Wasm", "Page maps", "Liquid Glass"):
            self.assertIn(term, template)
        product.write_text("Existing project")
        self.call("init")
        self.assertEqual(product.read_text(), "Existing project")

    def test_defer_and_restore_host_preserves_ledger_and_reopens_only_its_passes(self):
        review = (*self.review_setup(), "--evidence", "https://example.org/ios")
        ios = ("target", "--name", "ios", "--inputs", "app.txt")
        self.call(*ios)
        self.call("item", "--id", "F-001", "--behaviour", "Title is visible", "--require", "ios:visual")
        receipt = ("receipt", "--item", "F-001", "--command", "run checks", "--executed", "1")
        for name in ("ios", "web"):
            self.call(*receipt, "--check", name + ":journey", "--behaviour", "B-001", "--result", "present")
        self.call(*receipt, "--check", "web:visual", "--result", "passed", *review[:-1], "https://example.org/web")
        self.call(*receipt, "--check", "ios:visual", "--result", "passed", *review)
        self.assertEqual(self.call("next")["matrix"][0]["state"], "verified")
        before = self.ledger.read_bytes()
        decision = self.call("decide", "--title", "Defer iOS", "--decision", "Web first", "--reason", "Scope",
                             "--authority", "user", "--authority-ref", "Move iOS to next quarter")
        self.call("defer-target", "--name", "ios", "--decision", decision["id"])
        view = self.call("next")
        self.assertEqual(set(view["targets"]), {"web"})
        self.assertEqual(view["deferred_targets"]["ios"], {"inputs": ["app.txt"], "decision": decision["id"]})
        self.assertEqual(set(view["matrix"][0]["apps"]), {"web"})
        self.assertEqual(view["matrix"][0]["checks"], {"web:visual": "passed"})
        self.assertEqual(view["matrix"][0]["state"], "verified")
        self.assertEqual(before, self.ledger.read_bytes())
        self.call(*ios)
        view = self.call("next")
        self.assertEqual(view["deferred_targets"], {})
        row = view["matrix"][0]
        self.assertEqual(row["apps"]["ios"][0]["state"], "stale")
        self.assertEqual(row["checks"]["ios:visual"], "stale")
        self.assertEqual(row["apps"]["web"][0]["state"], "present")
        self.call(*receipt, "--check", "ios:journey", "--behaviour", "B-001", "--result", "present")
        self.call(*receipt, "--check", "ios:visual", "--result", "passed", *review)
        self.call(*ios)
        self.assertEqual(self.call("next")["matrix"][0]["state"], "verified")

    def test_defer_refuses_core_last_host_and_non_user_decisions(self):
        self.call("target", "--name", "core", "--inputs", "app.txt")
        for name in ("core", "web", "unknown"):
            self.assertEqual(run(self.root, "defer-target", "--name", name, "--decision", "D-001")[0], 2)
        self.call("target", "--name", "android", "--inputs", "app.txt")
        for authority in ("experiment", "assumption"):
            d = self.call("decide", "--title", "No runner", "--decision", "Skip", "--reason", "Test",
                          "--authority", authority, "--authority-ref", "Unavailable")
            self.assertEqual(run(self.root, "defer-target", "--name", "android", "--decision", d["id"])[0], 2)
        self.assertEqual(set(self.call("next")["targets"]), {"core", "web", "android"})

    def test_implicit_behaviour_keeps_the_journey_check_and_replaces_its_receipt(self):
        args = ("receipt", "--item", "F-001", "--check", "web:journey", "--result", "passed", "--command", "run checks")
        self.call(*args, "--executed", "3")
        before = self.ledger.read_text().splitlines()
        self.call(*args, "--executed", "2")
        after = self.ledger.read_text().splitlines()
        self.assertEqual(len(after), len(before))
        self.assertEqual(sum(a != b for a, b in zip(before, after)), 1)
        with self.ledger.open() as stream:
            receipts = json.load(stream)["items"][0]["receipts"]
        self.assertEqual([receipt["executed"] for receipt in receipts], [2])
        row = self.call("next")["matrix"][0]
        self.assertEqual(row["checks"], {"web:journey": "passed"})
        self.assertEqual(row["state"], "verified")
        self.assertEqual(row["apps"]["web"], [{"id": "acceptance", "text": "Shows the title", "state": "present"}])

    def test_adding_first_behaviour_preserves_prior_slice_proof_without_verifying_it(self):
        self.call("receipt", "--item", "F-001", "--check", "web:journey", "--result", "passed",
                  "--command", "run acceptance journey", "--executed", "1")
        self.assertEqual(self.call("next")["matrix"][0]["state"], "verified")
        self.call("item", "--title", "Close a record", "--acceptance", "Hides the title")

        self.call("item", "--id", "F-001", "--behaviour", "A record opens with its current title")
        view = self.call("next")
        self.assertEqual(view["phase"], "expand")
        row = view["matrix"][0]
        self.assertEqual(row["state"], "active")
        self.assertEqual(row["apps"]["web"][0]["state"], "not-checked")
        self.assertEqual(self.call("item", "--id", "F-002", "--state", "active")["item"]["state"], "active")

    def test_named_behaviours_report_per_app_state_and_resume_note(self):
        (self.root / "ios.txt").write_text("iOS source\n")
        self.call("target", "--name", "ios", "--inputs", "ios.txt")
        self.call("receipt", "--item", "F-001", "--check", "web:journey", "--result", "passed",
                  "--command", "old acceptance journey", "--executed", "1")
        self.call("item", "--id", "F-001", "--behaviour", "The title is shown", "--behaviour", "A retry control is shown")
        view = self.call("next")
        self.assertEqual(view["phase"], "slice")
        row = view["matrix"][0]
        self.assertEqual(row["apps"]["web"][0]["state"], "not-checked")

        args = ("receipt", "--item", "F-001", "--check", "web:journey", "--behaviour", "B-002")
        self.call(*args, "--result", "missing", "--note", "No control in the record view")
        before = self.ledger.read_text().splitlines()
        self.call(*args, "--result", "missing", "--note", "No control after a network error")
        after = self.ledger.read_text().splitlines()
        self.assertEqual(len(before), len(after))
        self.assertEqual(sum(a != b for a, b in zip(before, after)), 1)
        for target, behaviour in (("web", "B-001"), ("ios", "B-002")):
            self.call("receipt", "--item", "F-001", "--check", target + ":journey", "--behaviour", behaviour,
                      "--result", "present", "--command", "run journey", "--executed", "1")
        self.call("resume-note", "--item", "F-001", "--status", "First draft", "--next", "Inspect retry")
        self.call("resume-note", "--item", "F-001", "--status", "iOS retry works", "--next", "Add retry on web",
                  "--blocker", "Waiting for the error fixture")
        self.source.write_text("changed web source\n")

        row = self.call("next")["matrix"][0]
        self.assertEqual(row["resume"], {"status": "iOS retry works", "next": "Add retry on web",
                                         "blocker": "Waiting for the error fixture"})
        self.assertEqual(row["apps"]["web"][1], {"id": "B-002", "text": "A retry control is shown", "state": "missing",
                                                 "why": "No control after a network error"})
        self.assertEqual([cell["state"] for cell in row["apps"]["web"]], ["stale", "missing"])
        self.assertEqual([cell["state"] for cell in row["apps"]["ios"]], ["not-checked", "present"])
        # A write refreshes the generated block from the current tree; next itself is read-only.
        self.call("item", "--id", "F-001")
        status = (self.root / ".reflex/status.md").read_text()
        for text in ("Add retry on web", "Waiting for the error fixture", "No control after a network error"):
            self.assertIn(text, status)
        self.assertNotIn("First draft", status)

    def test_different_needs_an_accepted_decision(self):
        self.call("item", "--id", "F-001", "--behaviour", "A retry control is shown")
        args = ("receipt", "--item", "F-001", "--check", "web:journey", "--behaviour", "B-001", "--result", "different")
        self.call("decide", "--title", "Automatic retry", "--decision", "Retry automatically", "--reason", "Avoid interruption",
                  "--authority", "assumption", "--authority-ref", "Default")
        before = self.ledger.read_bytes()
        for options in ((), ("--decision", "D-001"), ("--decision", "D-999")):
            self.assertEqual(run(self.root, *args, *options)[0], 2)
            self.assertEqual(self.ledger.read_bytes(), before)
        self.call("decide", "--title", "Confirm automatic retry", "--decision", "Retry automatically", "--reason", "Avoid interruption",
                  "--authority", "user", "--authority-ref", "Use automatic retry", "--confirms", "D-001")
        self.call(*args, "--decision", "D-001")
        self.assertEqual(self.call("next")["matrix"][0]["apps"]["web"], [
            {"id": "B-001", "text": "A retry control is shown", "state": "different", "decision": "D-001"},
        ])

    def test_schema_2_keeps_latest_check_states_and_prior_slice_proof(self):
        self.call("target", "--name", "ios", "--inputs", "ios.txt")
        ios = self.root / "ios.txt"
        ios.write_text("iOS source\n")
        for check in ("web:journey", "ios:journey", "web:binding"):
            self.call("receipt", "--item", "F-001", "--check", check, "--result", "passed",
                      "--command", "run checks", "--executed", "1")
        ledger = json.loads(self.ledger.read_text())
        receipts = ledger["items"][0]["receipts"]
        web, _, binding = receipts
        early_failure = dict(web, result="failed", command="older failed run", at="2000-01-01")
        latest_failure = dict(binding, result="failed", note="Binding broke", at="2000-01-01")
        receipts[:] = [early_failure, *receipts, latest_failure]
        ios.write_text("iOS source changed\n")
        manifest_path = self.root / ".reflex/manifest.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["schema_version"] = ledger["schema_version"] = 2
        manifest_path.write_text(json.dumps(manifest))
        self.ledger.write_text(json.dumps(ledger))

        self.assertEqual(self.call("next")["phase"], "legacy")
        self.assertTrue(self.call("migrate")["migrated"])
        view = self.call("next")
        self.assertEqual(view["schema_version"], 3)
        self.assertEqual(view["phase"], "expand")
        self.assertEqual(view["matrix"][0]["checks"], {"web:journey": "passed", "ios:journey": "stale", "web:binding": "failed"})
        self.assertEqual([(a["check"], a["state"]) for a in view["attention"]], [("web:binding", "failed"), ("ios:journey", "stale")])
        latest = json.loads(self.ledger.read_text())["items"][0]["receipts"]
        self.assertEqual({r["check"]: (r["result"], r["command"]) for r in latest}, {
            "web:journey": ("passed", "run checks"), "ios:journey": ("passed", "run checks"),
            "web:binding": ("failed", "run checks"),
        })
        self.assertEqual(len(latest), 3)
        self.assertFalse(self.call("migrate")["migrated"])

    def test_receipt_without_output_adds_a_line_per_item_and_stales_on_source_change(self):
        self.call("item", "--title", "Close a record", "--acceptance", "Hides the title")
        before = self.ledger.read_text()
        receipt_args = ("receipt", "--item", "F-001", "--item", "F-002", "--check", "web:integration",
                        "--result", "passed")
        for options in (("--executed", "1"), ("--command", "run checks", "--executed", "0"),
                        ("--command", "run checks", "--executed", "2", "--failed", "1")):
            with self.subTest(options=options):
                self.assertEqual(run(self.root, *receipt_args, *options)[0], 2)
                self.assertEqual(self.ledger.read_text(), before)
        for count in (3, 2):
            self.call(*receipt_args, "--command", "run\nchecks", "--executed", str(count))
            after = self.ledger.read_text()
            self.assertEqual(len(after.splitlines()) - len(before.splitlines()), 2 if count == 3 else 0)
            before = after
        self.assertEqual([item["receipts"][-1]["command"] for item in json.loads(after)["items"]],
                         ["run\nchecks", "run\nchecks"])
        self.assertFalse((self.root / ".reflex/evidence").exists())
        self.assertEqual([row["checks"]["web:integration"] for row in self.call("next")["matrix"]],
                         ["passed", "passed"])
        self.source.write_text("after\n")
        self.assertEqual([row["checks"]["web:integration"] for row in self.call("next")["matrix"]],
                         ["stale", "stale"])

    def test_compact_evidence_preserves_states_and_only_deletes_eligible_files(self):
        review = self.review_setup()
        evidence = self.root / ".reflex/evidence"
        evidence.mkdir(exist_ok=True)
        cases = {
            "journey": ("pass.txt", "passed"),
            "integration": ("missing.txt", "passed"),
            "binding": ("changed.txt", "passed"),
            "store": ("failure.txt", "failed"),
            "visual": ("screen.png", "passed"),
            "motion": ("https://example.org/recording", "passed"),
            "unit": ("app.txt", "passed"),
        }
        paths = {}
        hash_before = hashlib.sha256(b"original\n").hexdigest()
        for kind, (name, result) in cases.items():
            if name.startswith("https://") or name == "app.txt":
                paths[kind] = name
            else:
                (evidence / name).write_text("original\n")
                paths[kind] = (evidence / name).relative_to(self.root).as_posix()
            self.call("receipt", "--item", "F-001", "--check", "web:" + kind, "--result", result,
                      "--command", "run checks", "--executed", "1", "--note", "details", "--evidence", paths[kind], *review)
        (evidence / "missing.txt").unlink()
        (evidence / "changed.txt").write_text("different\n")
        orphan = evidence / "incoming" / "orphan.txt"
        orphan.parent.mkdir()
        orphan.write_text("orphan\n")
        (orphan.parent / "keep.png").write_text("image\n")
        before = self.call("next")
        self.assertEqual(before["matrix"][0]["checks"], {
            "web:journey": "passed", "web:integration": "stale", "web:binding": "stale",
            "web:store": "failed", "web:visual": "passed", "web:motion": "passed", "web:unit": "passed",
        })

        # A normal write compacts JSON formatting without migrating file evidence.
        legacy = json.loads(self.ledger.read_text())
        self.ledger.write_text(json.dumps(legacy, indent=2) + "\n")
        self.assertEqual(self.call("next"), before)
        self.call("item", "--id", "F-001")
        self.assertEqual(json.loads(self.ledger.read_text()), legacy)
        self.assertEqual(self.call("next"), before)

        report = self.call("compact-evidence", "--keep", "*.png")
        self.assertEqual(set(report["removed"]), {paths["journey"], paths["store"]})
        self.assertEqual(set(report["invalid"]), {paths["integration"], paths["binding"]})
        self.assertIn(orphan.relative_to(self.root).as_posix(), report["unreferenced"])
        self.assertTrue(orphan.exists())
        after = json.loads(self.ledger.read_text())
        for receipt in after["items"][0]["receipts"]:
            kind = receipt["check"].split(":")[1]
            if kind in ("journey", "store"):
                self.assertNotIn("evidence", receipt)
                self.assertNotIn("evidence_sha256", receipt)
                self.assertEqual(receipt["archived_evidence"], {"path": paths[kind], "sha256": hash_before})
                self.assertFalse((self.root / paths[kind]).exists())
            else:
                self.assertEqual(receipt["evidence"], paths[kind])
        self.assertEqual(self.call("next"), before)

        compacted = self.ledger.read_bytes()
        self.assertEqual(self.call("compact-evidence", "--keep", "*.png")["removed"], [])
        self.assertEqual(self.ledger.read_bytes(), compacted)
        report = self.call("compact-evidence", "--keep", "*.png", "--prune-unreferenced")
        self.assertEqual(report["removed"], [orphan.relative_to(self.root).as_posix()])
        self.assertFalse(orphan.exists())
        self.assertTrue((orphan.parent / "keep.png").is_file())
        self.assertTrue((evidence / "screen.png").is_file())
        self.assertTrue((evidence / "changed.txt").is_file())
        self.assertEqual(self.call("next"), before)


if __name__ == "__main__":
    unittest.main()
