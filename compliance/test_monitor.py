import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent

class MonitorCLI(unittest.TestCase):
    def invoke(self, observed):
        with tempfile.TemporaryDirectory() as work:
            p = Path(work)
            source = p/"obs.json"
            source.write_text(observed if isinstance(observed, str) else json.dumps(observed))
            r = subprocess.run([sys.executable, str(ROOT/"monitor.py"), "--observed", str(source), "--out", work,
                                "--as-of", "2026-12-20T00:00:00Z"], capture_output=True, text=True)
            evidence = p/"evidence.json"
            if evidence.exists():
                self.assertTrue((p/"evidence.csv").exists() and (p/"summary.md").exists())
            return r.returncode, json.loads(evidence.read_text())["results"] if evidence.exists() else []

    def test_success(self):
        inv = json.loads((ROOT/"fixtures/inventory.json").read_text())
        code, rows = self.invoke({k: {**v, "captured_at": "2026-12-19T23:00:00Z"} for k, v in inv.items()})
        self.assertEqual(code, 0)
        self.assertEqual({r["status"] for r in rows}, {"PASS"})

    def test_drift_and_stale(self):
        code, rows = self.invoke(json.loads((ROOT/"fixtures/observed.json").read_text()))
        self.assertEqual(code, 2)
        self.assertEqual([r["control"] for r in rows if r["status"] == "FAIL"], ["AI-101"])
        self.assertEqual(sum(r["status"] == "UNKNOWN" for r in rows), 3)

    def test_bad_and_missing_receipts(self):
        code, rows = self.invoke({"claims-assistant": {"captured_at": "not-a-date"}})
        self.assertEqual(code, 1)
        self.assertTrue(all(r["status"] == "UNKNOWN" for r in rows))

    def test_truthy_string_does_not_pass(self):
        code, rows = self.invoke({"claims-assistant":{"captured_at":"2026-12-19T23:00:00Z","human_review":"true"}})
        self.assertEqual(code, 1)
        self.assertEqual(next(r for r in rows if r["control"] == "AI-102")["status"], "UNKNOWN")

    def test_unregistered(self):
        code, rows = self.invoke({"new-ai": {}})
        self.assertEqual(code, 2)
        self.assertEqual(rows[-1]["control"], "AI-000")

    def test_bad_json(self):
        self.assertEqual(self.invoke("{")[0], 3)

if __name__ == "__main__":
    unittest.main()
