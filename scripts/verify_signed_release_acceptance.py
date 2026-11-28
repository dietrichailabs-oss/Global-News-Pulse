#!/usr/bin/env python3
"""Read-only exact signed-package and installed-file verification for local QA.

Does not install, execute, sign, delete, change trust settings, or authorize release.
Run on the physical Windows test PC. Use the independently accepted original
receipts ZIP (artifact 15230589401), not a manifest generated from the install.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import zipfile

SOURCE = "d4ff8fb70b1dc8ae41b14f23ad519ca04450679a"
ZIP_SHA = "7934833da53c8772162612b76b79c6be676a726e1360f2b708f3db8f10f6f273"
EXE_SHA = "93f04537f570e95af1d265e21165ca018844178deba4070352aec3e4393730ed"
README_SHA = "336686c1cf0cc3d247ffe7064e27fcfc69d329724d99db244a63f34bbbf10d41"
RECEIPTS_SHA = "4a7b5cd21554da8b2e9de7b3f43204c89324edda6dccf0dc14cdc3b965c64b1f"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verify_zip(path):
    require(path.stat().st_size == 249427400 and digest(path) == ZIP_SHA,
            "Signed ZIP differs from independent QA receipt")
    with zipfile.ZipFile(path) as z:
        require(len(z.namelist()) == 2 and set(z.namelist()) ==
                {"GlobalPulse-Setup.exe", "README.txt"}, "Not the exact two-file flat ZIP")
        require(z.getinfo("GlobalPulse-Setup.exe").file_size == 250095968, "Wrong EXE size")
        with z.open("GlobalPulse-Setup.exe") as f:
            require(hashlib.file_digest(f, "sha256").hexdigest() == EXE_SHA, "Wrong signed EXE")
        readme = z.read("README.txt")
        require(hashlib.sha256(readme).hexdigest() == README_SHA, "Wrong corrected README")
        require(EXE_SHA in readme.decode("utf-8-sig").lower(), "README does not identify signed EXE")
    return {"zip_sha256": ZIP_SHA, "signed_exe_sha256": EXE_SHA, "readme_sha256": README_SHA,
            "scope": "Exact QA-accepted archive identity; not independent signature or trust verification."}


def verify_installed(receipts, root):
    require(receipts.stat().st_size == 356726 and digest(receipts) == RECEIPTS_SHA,
            "Wrong original receipt archive")
    with zipfile.ZipFile(receipts) as z:
        names = [n for n in z.namelist() if PurePosixPath(n).name == "MANIFEST.json"]
        require(len(names) == 1, "Expected one original manifest")
        raw = z.read(names[0])
    doc = json.loads(raw)
    require(doc["source"]["git_commit"] == SOURCE and doc["manifest_excludes_self"] is True,
            "Manifest provenance differs")
    entries = doc["files"]
    require(len(entries) == 3360, "Unexpected original manifest count")
    require(root.is_dir(), "Install directory missing")
    require((root / "MANIFEST.json").read_bytes() == raw, "Installed manifest differs from original")
    expected = {"manifest.json"}
    for record in entries:
        name = record["path"]
        rel = PurePosixPath(name)
        require(not rel.is_absolute() and "\\" not in name and ":" not in name and
                all(p not in {"", ".", ".."} for p in name.split("/")), "Unsafe manifest path")
        require(name.casefold() not in expected, "Duplicate manifest path")
        expected.add(name.casefold())
        path = root.joinpath(*rel.parts)
        require(path.is_file() and not path.is_symlink() and
                path.resolve().is_relative_to(root) and path.stat().st_size == record["bytes"]
                and digest(path) == record["sha256"], "Installed file mismatch: " + name)
    extras = []
    for path in root.rglob("*"):
        if path.is_file():
            name = path.relative_to(root).as_posix()
            if name.casefold() not in expected:
                extras.append(name)
    unexpected = [n for n in extras if not re.fullmatch(r"unins[0-9]{3}\.(exe|dat|msg)", n, re.I)]
    require(not unexpected, "Unexpected installed files: " + repr(unexpected[:25]))
    return {"manifest_sha256": hashlib.sha256(raw).hexdigest(), "manifest_files_verified": 3360,
            "installer_generated_extra_files": sorted(extras), "source": SOURCE,
            "scope": "Installed file identity only; interactive lifecycle and Windows trust not tested."}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--zip", type=Path, required=True, help="QA-corrected self-signed ZIP")
    p.add_argument("--receipts", type=Path, help="Original artifact 15230589401 ZIP")
    p.add_argument("--installed-root", type=Path)
    args = p.parse_args()
    require((args.receipts is None) == (args.installed_root is None),
            "Provide both --receipts and --installed-root for post-install verification")
    result = {"archive": verify_zip(args.zip)}
    if args.receipts is not None:
        result["installed"] = verify_installed(args.receipts, args.installed_root.resolve())
    print(json.dumps(result, indent=2))
