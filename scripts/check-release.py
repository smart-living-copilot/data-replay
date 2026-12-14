"""Verify the checkout and optionally the Python distributions and local image."""

import argparse
import os
import re
import subprocess
import tarfile
import tempfile
import tomllib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / "VERSION").read_text().strip()
DOCS = ["LICENSE", "NOTICE.md", "THIRD_PARTY_NOTICES.md"]
DOCS += [str(p.relative_to(ROOT)) for p in (ROOT / "licenses").glob("*.txt")]
DEFAULTS = {"providers/shed_eu/sources.yaml", "providers/contextact_a4h/sources.yaml"}


def check_source():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    assert re.fullmatch(r"\d+\.\d+\.\d+", VERSION) and project["version"] == VERSION
    if os.getenv("GITHUB_REF_TYPE") == "tag":
        assert os.getenv("GITHUB_REF_NAME") == f"v{VERSION}", "Release tag differs from VERSION"
    assert project["license"] == "MIT" and (ROOT / "LICENSE").read_text().startswith("MIT License")
    assert "DFKI" in (ROOT / "NOTICE.md").read_text()
    credits = (ROOT / "THIRD_PARTY_NOTICES.md").read_text()
    for path in re.findall(r"\]\((licenses/[^)]+)\)", credits):
        assert (ROOT / path).read_text().strip(), path
    assert "Creative Commons Attribution" in (ROOT / "licenses/CC-BY-4.0.txt").read_text()
    assert "14243471" in credits and "fcj2hmz5kb/3" in credits


def check_files(read, names, read_doc=None):
    read_doc = read_doc or read
    for path in DOCS:
        assert read_doc(path) == (ROOT / path).read_bytes(), path
    for path in DEFAULTS:
        assert read(path) == (ROOT / path).read_bytes(), path
    for name in names:
        if name.startswith("providers/") and not name.endswith(".py"):
            assert name in DEFAULTS, f"Unexpected provider data: {name}"
        assert not name.endswith((".env", ".csv", ".db", ".xlsx", ".zip")), name


def check_dist():
    name = f"wot_replay-{VERSION}"
    with zipfile.ZipFile(ROOT / f"dist/{name}-py3-none-any.whl") as wheel:
        check_files(
            wheel.read, wheel.namelist(),
            lambda path: wheel.read(f"{name}.dist-info/licenses/{path}"),
        )
        assert b"License-Expression: MIT" in wheel.read(f"{name}.dist-info/METADATA")
    with tarfile.open(ROOT / f"dist/{name}.tar.gz") as archive:
        def read(path):
            return archive.extractfile(f"{name}/{path}").read()

        files = [m.name.removeprefix(name + "/") for m in archive if m.isfile()]
        check_files(read, files)
        assert read("VERSION").decode().strip() == VERSION


def check_image():
    image = f"localhost/wot-replay:{VERSION}"
    env = (ROOT / ".generated/images.env").read_text().strip()
    assert env == f"WOT_REPLAY_IMAGE={image}"
    container = subprocess.check_output(["docker", "create", "--pull=never", image], text=True).strip()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp) / "app"
            docs = Path(tmp) / "docs"
            for source, dest in (("/app", app), ("/usr/share/doc/wot-replay", docs)):
                subprocess.run(["docker", "cp", f"{container}:{source}", dest], check=True)

            files = [str(p.relative_to(app)) for p in app.rglob("*") if p.is_file()]
            check_files(
                lambda path: (app / path).read_bytes(), files,
                lambda path: (docs / path).read_bytes(),
            )
    finally:
        subprocess.run(["docker", "rm", "-v", container], check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", action="store_true")
    parser.add_argument("--images", action="store_true")
    args = parser.parse_args()
    check_source()
    if args.dist:
        check_dist()
    if args.images:
        check_image()
    print(f"WoT Replay {VERSION} checks passed")
