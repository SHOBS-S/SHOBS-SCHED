"""Make SHOBS-SCHED's release zip from the committed files: python tools/make_release_zip.py <out.zip> [ref]

Everything in the git tree at <ref> (default HEAD) goes in under a top folder "shobs_sched/", except what a user does
not need (the manual's sources, the build spec, these tools, git's own files). Unix permissions are kept, so the Mac
and Linux launchers stay executable after unzipping.
"""
from __future__ import annotations

import io
import re
import subprocess
import sys
import tarfile
import time
import zipfile

LEAVE_OUT = ("docs/", "tools/", "SPEC.md", ".gitignore", ".gitattributes")


def refuse_reasons(ref: str = "HEAD") -> list[str]:
    """Fable X-7 (as SHOBS-P's tool): what makes a zip from `ref` wrong. An app file (.py, launcher, installer) in
    the folder that git does not track would be left out of the zip; CITATION.cff must carry the app's version."""
    out = []
    untracked = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], check=True,
                               capture_output=True, text=True).stdout.split()
    app = [f for f in untracked if "/" not in f and f.endswith((".py", ".bat", ".ps1", ".sh", ".command"))]
    if app:
        out.append("app files git does not track (commit them first): " + ", ".join(sorted(app)))

    def show(path):
        r = subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, text=True, encoding="utf-8")
        return r.stdout if r.returncode == 0 else ""
    m = re.search(r'^APP_VERSION\s*=\s*"([^"]+)"', show("settings.py"), re.M)
    ver = m.group(1) if m else "?"
    c = re.search(r"^version:\s*\"?([^\"\n]+)", show("CITATION.cff"), re.M)
    if not c or c.group(1).strip() != ver:
        out.append(f"CITATION.cff version ({c.group(1).strip() if c else 'none'}) is not APP_VERSION {ver}")
    return out


def main(out: str, ref: str = "HEAD") -> int:
    bad = refuse_reasons(ref)
    if bad:
        for b in bad:
            print("REFUSED: " + b)
        return 1
    tar = subprocess.run(["git", "archive", "--format=tar", ref], check=True, capture_output=True).stdout
    n = 0
    with tarfile.open(fileobj=io.BytesIO(tar)) as t, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for m in t.getmembers():
            if not m.isfile() or m.name.startswith(LEAVE_OUT):
                continue
            info = zipfile.ZipInfo("shobs_sched/" + m.name, date_time=time.localtime(m.mtime)[:6])
            info.external_attr = (m.mode & 0o777 | 0o100000) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, t.extractfile(m).read())
            n += 1
    print(f"{out}: {n} files")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(*sys.argv[1:3]))
