"""SHOBS-SCHED 1.5.0 (John 5 Dec 2026, review prep F2/F3/F6): the installers are SHOBS-P's (2.3.5, #83) with only the
app's name, start file and self-test line changed: Windows tries every usable Python with ready-made packages only;
Mac and Linux get run_linux.sh, run_selftest.sh and the Tk 8.6 check; the self-test's exit code says how it went
(0 passed, 10 checks failed, 11 crashed). The stray 1.4.1 manual .html at the top of the repository is gone."""
from __future__ import annotations

import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(name: str, mode: str = "r"):
    with open(os.path.join(HERE, name), mode, **({} if "b" in mode else {"encoding": "utf-8"})) as fh:
        return fh.read()


class Installers(unittest.TestCase):
    def test_windows_script(self):
        ps1 = read("setup_python.ps1", "rb")
        self.assertTrue(all(b < 128 for b in ps1), "setup_python.ps1 must stay ASCII (Windows PowerShell 5.1)")
        self.assertIn(b"\r\n", ps1)
        self.assertNotIn(b"\n", ps1.replace(b"\r\n", b""), "CRLF throughout")
        for text in (b"--only-binary=:all:", b"Find-UsablePythons", b"Get-PythonRank", b"$OK Self-test passed",
                     b"'sched_app.py'", b"[string]$ProfileName = 'SHOBS-SCHED'", b"^RESULT: (\\d+)"):
            self.assertIn(text, ps1)
        for text in (b"clearv_app", b"photutils", b"Name 'SHOBS-P'", b"'SHOBS-P'"):
            self.assertNotIn(text, ps1)
        bat = read("Run self-test.bat", "rb")
        self.assertNotIn(b"Done. The log is", bat)

    def test_mac_linux_scripts(self):
        sh = read("shobs_setup.sh")
        for text in ("--tk86", "--only-binary=:all:", "python_rank", '"$APP_DIR/sched_app.py"', "shobs-sched.desktop",
                     "shobs_sched.png"):
            self.assertIn(text, sh)
        for text in ("clearv_app", "photutils", "transit fits"):
            self.assertNotIn(text, sh)
        for name in ("run_linux.sh", "Run self-test.command"):
            text = read(name)
            self.assertIn("✔ Self-test passed", text)
            self.assertIn("could not run (setup failed", text)
            self.assertIn("grep -m1 '^RESULT:'", text)
        self.assertIn('exec bash "$here/run_linux.sh" --selftest', read("run_selftest.sh"))
        self.assertFalse(os.path.exists(os.path.join(HERE, "start_linux.sh")))
        modes = subprocess.run(["git", "-C", HERE, "ls-files", "-s", "run_linux.sh", "run_selftest.sh",
                                "shobs_setup.sh", "Start SHOBS-SCHED.command", "Run self-test.command",
                                "Create shortcut.command"],
                               capture_output=True, text=True).stdout.split("\n")
        if any(modes):                                   # (a git checkout: the zip copies these modes)
            for line in filter(None, modes):
                self.assertTrue(line.startswith("100755"), line)
        for name in ("shobs_setup.sh", "run_linux.sh", "run_selftest.sh", "Start SHOBS-SCHED.command",
                     "Run self-test.command", "Create shortcut.command"):
            self.assertNotIn("\r", read(name), name)
            self.assertEqual(subprocess.run(["bash", "-n", os.path.join(HERE, name)]).returncode, 0, name)

    def test_tk86_check(self):
        out = subprocess.run([sys.executable, os.path.join(HERE, "shobs_check_python.py"), "--tk86"],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn("SHOBSVER=", out.stdout)

    def test_selftest_exit_codes(self):
        src = read("selftest.py")
        self.assertIn("return 0 if not FAILS else 10", src)
        self.assertIn("return 11", src)
        self.assertIn("sys.exit(run())", src)

    def test_stray_manual_html_gone(self):
        self.assertEqual([n for n in os.listdir(HERE) if n.lower().endswith(".html")], [])


if __name__ == "__main__":
    unittest.main()
