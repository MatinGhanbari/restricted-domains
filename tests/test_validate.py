import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures"


def run_validate(path):
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "validate.py"), str(path)],
        capture_output=True, text=True, encoding="utf-8",
    )


class ValidateTests(unittest.TestCase):
    def assert_fails(self, name, needle):
        res = run_validate(FIX / name)
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn(needle, res.stderr)

    def test_repo_domains_file_is_valid(self):
        res = run_validate(ROOT / "domains.json")
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_good_fixture(self):
        res = run_validate(FIX / "good.json")
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_sample_fixture(self):
        res = run_validate(FIX / "sample.json")
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_duplicates(self):
        self.assert_fails("duplicates.json", "duplicate:")

    def test_redundant_subdomain(self):
        self.assert_fails("redundant.json", "redundant:")

    def test_bad_domain(self):
        self.assert_fails("bad-domain.json", "schema:")

    def test_bad_category(self):
        self.assert_fails("bad-category.json", "schema:")

    def test_bad_date(self):
        self.assert_fails("bad-date.json", "date:")

    def test_extra_property(self):
        self.assert_fails("extra-property.json", "schema:")


if __name__ == "__main__":
    unittest.main()
