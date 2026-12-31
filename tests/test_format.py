import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class FormatTests(unittest.TestCase):
    def test_sorts_and_normalizes(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "domains.json"
            p.write_text(json.dumps([
                {"note": "n", "added": "2026-12-31", "match": "suffix", "category": ["sanctioned", "blocked"], "domain": "B.Example."},
                {"domain": "a.example", "category": ["blocked"], "added": "2026-12-31"},
            ]), encoding="utf-8")
            res = subprocess.run([sys.executable, str(ROOT / "scripts" / "format.py"), str(p)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            data = json.loads(p.read_text(encoding="utf-8"))
            self.assertEqual([r["domain"] for r in data], ["a.example", "b.example"])
            self.assertEqual(list(data[1].keys()), ["domain", "category", "added", "note"])
            self.assertEqual(data[1]["category"], ["blocked", "sanctioned"])
            self.assertNotIn(b"\r", p.read_bytes())


if __name__ == "__main__":
    unittest.main()
