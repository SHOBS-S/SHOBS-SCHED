"""SHOBS-SCHED 1.5.0: the shared files and installers come from the private shobs-build-kit (kit 1.0.2, first sync).
shared_check re-hashes every file listed in shared_manifest.json; it replaces the per-file hash pins and the sibling
compares with SHOBS-FLUX / SHOBS-DATA / SHOBS-P checkouts, and needs no sibling, so it never skips."""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import shared_check  # noqa: E402


def rows() -> list:
    with open(os.path.join(HERE, "shared_manifest.json"), encoding="utf-8") as fh:
        return json.load(fh)["files"]


class SharedFiles(unittest.TestCase):
    def test_every_shared_file_matches_the_manifest(self):
        self.assertEqual(shared_check.check(), [])

    def test_manifest_lists_the_kit_files(self):
        names = {r["file"] for r in rows()}
        for name in ("shobs_update.py", "shobs_profile.py", "shobs_data_link.py", "shared_check.py",
                     "setup_python.ps1", "make_shortcuts.ps1", "run_windows.bat", "Create shortcuts.bat",
                     "Run self-test.bat", "shobs_setup.sh", "run_linux.sh", "run_selftest.sh",
                     "Start SHOBS-SCHED.command", "Run self-test.command", "Create shortcut.command",
                     "shobs_check_python.py"):
            self.assertIn(name, names)

    def test_a_hand_edit_is_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            for r in rows():
                dst = os.path.join(tmp, r["file"])
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copyfile(os.path.join(HERE, r["file"]), dst)
            shutil.copyfile(os.path.join(HERE, "shared_manifest.json"), os.path.join(tmp, "shared_manifest.json"))
            self.assertEqual(shared_check.check(tmp), [])
            with open(os.path.join(tmp, "shobs_update.py"), "a", encoding="utf-8") as fh:
                fh.write("# a local edit\n")
            os.remove(os.path.join(tmp, "run_linux.sh"))
            got = shared_check.check(tmp)
            self.assertEqual(len(got), 2, got)
            self.assertTrue(any(g.startswith("shobs_update.py differs") for g in got), got)
            self.assertIn("run_linux.sh is missing", got)

    def test_windows_line_endings_are_not_a_difference(self):
        with tempfile.TemporaryDirectory() as tmp:
            for r in rows():
                with open(os.path.join(HERE, r["file"]), "rb") as fh:
                    data = fh.read().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
                with open(os.path.join(tmp, r["file"]), "wb") as fh:
                    fh.write(data)
            shutil.copyfile(os.path.join(HERE, "shared_manifest.json"), os.path.join(tmp, "shared_manifest.json"))
            self.assertEqual(shared_check.check(tmp), [])

    def test_selftest_runs_the_check(self):
        with open(os.path.join(HERE, "selftest.py"), encoding="utf-8") as fh:
            self.assertIn("shared_check.check()", fh.read())


if __name__ == "__main__":
    unittest.main()
