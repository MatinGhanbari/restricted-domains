import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "tests" / "fixtures" / "sample.json"


class BuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "dist"
        res = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build.py"), "--input", str(SAMPLE), "--out", str(cls.out)],
            capture_output=True, text=True, encoding="utf-8",
        )
        assert res.returncode == 0, res.stderr

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def read(self, name):
        return (self.out / name).read_text(encoding="utf-8").splitlines()

    def test_plain_text(self):
        self.assertEqual(self.read("blocked.txt"), ["alpha.example", "gamma.example", "login.beta.example"])
        self.assertEqual(self.read("blocked-suffix.txt"), ["alpha.example", "gamma.example"])
        self.assertEqual(self.read("blocked-full.txt"), ["login.beta.example"])
        self.assertEqual(self.read("sanctioned.txt"), ["beta.example", "delta.example", "gamma.example"])
        self.assertEqual(self.read("sanctioned-full.txt"), ["beta.example"])
        self.assertEqual(self.read("all.txt"), [
            "alpha.example", "beta.example", "delta.example", "gamma.example", "login.beta.example"])

    def test_singbox(self):
        data = json.loads((self.out / "sanctioned.sing-box.json").read_text(encoding="utf-8"))
        self.assertEqual(data["version"], 2)
        self.assertEqual(data["rules"], [{"domain_suffix": ["delta.example", "gamma.example"], "domain": ["beta.example"]}])

    def test_clash(self):
        self.assertEqual(self.read("blocked.clash.yaml"), [
            "payload:", "  - '+.alpha.example'", "  - '+.gamma.example'", "  - 'login.beta.example'"])

    def test_dnsmasq_and_adguard(self):
        self.assertEqual(self.read("blocked.dnsmasq.conf"), [
            "server=/alpha.example/DNS_IP", "server=/gamma.example/DNS_IP", "server=/login.beta.example/DNS_IP"])
        self.assertEqual(self.read("blocked.adguard.txt"), [
            "[/alpha.example/]UPSTREAM", "[/gamma.example/]UPSTREAM", "[/login.beta.example/]UPSTREAM"])

    def test_shadowrocket(self):
        self.assertEqual(self.read("blocked.shadowrocket.list"), [
            "DOMAIN-SUFFIX,alpha.example", "DOMAIN-SUFFIX,gamma.example", "DOMAIN,login.beta.example"])

    def test_geosite_source(self):
        self.assertEqual(self.read("all.geosite.src"), [
            "suffix:alpha.example", "full:beta.example", "suffix:delta.example",
            "suffix:gamma.example", "full:login.beta.example"])

    def test_empty_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "empty.json"
            src.write_text("[]\n", encoding="utf-8")
            out = Path(tmp) / "dist"
            res = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "build.py"), "--input", str(src), "--out", str(out)],
                capture_output=True, text=True, encoding="utf-8",
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual((out / "all.txt").read_text(encoding="utf-8"), "")
            self.assertEqual(json.loads((out / "all.sing-box.json").read_text(encoding="utf-8")), {"version": 2, "rules": []})
            self.assertEqual((out / "all.clash.yaml").read_text(encoding="utf-8"), "payload: []\n")


if __name__ == "__main__":
    unittest.main()
