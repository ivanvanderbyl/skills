import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/reflex-pattern/scripts"))
import visual_journey


class VisualJourneyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.output = Path(tmp.name)
        (self.output / "results").mkdir()
        self.rows = []
        for target in ("ios", "web"):
            attempt = dict(status="passed", artifacts=[], steps=[])
            for label in ("list", "detail"):
                filename = f"{target}-{label}.png"
                data = b"\x89PNG\r\n\x1a\n" + filename.encode()
                (self.output / "results" / filename).write_bytes(data)
                attempt["steps"].append(dict(api="app.screenshot", status="passed",
                                             label=label, artifacts=[label]))
                attempt["artifacts"].append(dict(id=label, kind="screenshot", path=filename,
                    mediaType="image/png", sha256=hashlib.sha256(data).hexdigest()))
            self.rows.append(dict(kind="test", selected=True, targetId=target, platform=target,
                                  status="passed", testId="inbox", attempts=[attempt]))

    def render(self):
        run = dict(id="run-id", status="passed", exitCode=0, results=self.rows)
        (self.output / "report.json").write_text(json.dumps(dict(schemaVersion="report-1", run=run)))
        visual_journey.render(self.output, ["ios", "web"], ["list", "detail"], "fixture", "rev")

    def test_browser_first_at_each_checkpoint(self):
        self.render()
        html = (self.output / "compare.html").read_text()
        self.assertEqual(html.count("data:image/png"), 4)
        for section in html.split("<h2>")[1:]:
            self.assertLess(section.index("web (web)"), section.index("ios (ios)"))

    def test_missing_browser(self):
        self.rows.pop()
        with self.assertRaisesRegex(ValueError, "each requested target"):
            self.render()

    def test_wrong_journey(self):
        self.rows[1]["testId"] = "other"
        with self.assertRaisesRegex(ValueError, "different tests"):
            self.render()

    def test_checkpoint_order_and_coverage(self):
        steps = self.rows[0]["attempts"][0]["steps"]
        steps.reverse()
        with self.assertRaisesRegex(ValueError, "expected checkpoints"):
            self.render()
        steps.pop()
        with self.assertRaisesRegex(ValueError, "expected checkpoints"):
            self.render()

    def test_changed_capture(self):
        (self.output / "results/web-detail.png").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "altered capture"):
            self.render()

    def test_skipped_host(self):
        self.rows[0]["status"] = "skipped"
        with self.assertRaisesRegex(ValueError, "skipped"):
            self.render()
