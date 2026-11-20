#!/usr/bin/env python3
"""check-deb.py DEB : kilix-pdf installs the viewer and the core reports 0.1.0."""

import subprocess
import sys
import tempfile
from pathlib import Path


def fail(message: str) -> None:
    print(f"check-deb: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    if len(sys.argv) != 2:
        fail("usage: check-deb.py DEB")
    deb = Path(sys.argv[1])
    fields = subprocess.run(
        ["dpkg-deb", "-f", str(deb), "Package", "Version", "Architecture"],
        check=True, capture_output=True, text=True).stdout
    for needle in ("Package: kilix-pdf\n", "Version: 0.1.0+packaging1\n"):
        if needle not in fields:
            fail(f"unexpected fields:\n{fields}")
    arch = ""
    for line in fields.splitlines():
        if line.startswith("Architecture: "):
            arch = line.split(": ", 1)[1]
    if arch not in {"amd64", "arm64"}:
        fail(f"unexpected architecture:\n{fields}")
    with tempfile.TemporaryDirectory(prefix="kilix-pdf-deb.") as raw:
        root = Path(raw)
        subprocess.run(["dpkg-deb", "-x", str(deb), str(root)], check=True)
        core = root / "usr/bin/kilix-pdf-core"
        viewer = root / "usr/bin/kilix-pdf-viewer"
        if not core.is_file() or not viewer.is_file():
            fail("commands missing")
        for flag in ("--help", "--probe"):
            ran = subprocess.run([str(core), flag], check=False, capture_output=True, text=True)
            if ran.returncode != 0:
                fail(f"{flag} failed ({ran.returncode}):\n{ran.stdout}\n{ran.stderr}")
            if flag == "--probe" and "kilix-pdf 0.1.0" not in ran.stdout:
                fail(f"probe did not report the version:\n{ran.stdout}")
            if flag == "--help" and "usage: kilix-pdf-core" not in ran.stdout:
                fail(f"help did not report usage:\n{ran.stdout}")
    print("check-deb: passed")


if __name__ == "__main__":
    main()
