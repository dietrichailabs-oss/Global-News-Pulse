#!/usr/bin/env python3
"""Build a flat held installer download; never sign or publish anything.

The optional signed input must already have a local signing receipt. This
script verifies the original baseline and restricts PE differences to the
certificate directory, checksum, appended signature and zero alignment.
It does NOT verify the PKCS#7 cryptographic signature or Windows trust.
Independent signature and installed-copy QA remain required.
"""
import argparse
import hashlib
import re
import shutil
import struct
import zipfile
from pathlib import Path

ORIGINAL_SHA = "d3d07db8479b8ffcb458e3ed600499331c76259d1519578f9a9107157b3e773f"
ORIGINAL_SIZE = 250093699
SETUP = "GlobalPulse-Setup.exe"
README = "README.txt"
ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def pe_fields(path):
    with path.open("rb") as f:
        head = f.read(64)
        require(len(head) == 64 and head[:2] == b"MZ", "Invalid DOS header")
        pe = struct.unpack_from("<I", head, 60)[0]
        require(64 <= pe <= 1024 * 1024, "Invalid PE offset")
        f.seek(pe)
        hdr = f.read(24)
        require(len(hdr) == 24 and hdr[:4] == b"PE\0\0", "Invalid PE header")
        length = struct.unpack_from("<H", hdr, 20)[0]
        opt = f.read(length)
        require(len(opt) == length and length >= 2, "Invalid optional header")
        magic = struct.unpack_from("<H", opt)[0]
        require(magic in (0x10B, 0x20B), "Unsupported PE type")
        dirs = 96 if magic == 0x10B else 112
        sec = dirs + 8 * 4
        require(length >= sec + 8 and struct.unpack_from("<I", opt, dirs - 4)[0] >= 5,
                "Missing security directory")
        offset, size = struct.unpack_from("<II", opt, sec)
        return pe + 24 + 64, pe + 24 + sec, offset, size


def verify_signed_payload(original, signed):
    checksum, directory, oldoff, oldsize = pe_fields(original)
    check2, dir2, off, size = pe_fields(signed)
    require((checksum, directory) == (check2, dir2) and oldoff == oldsize == 0,
            "Unexpected original or signed PE layout")
    padding = (-ORIGINAL_SIZE) % 8
    require(off == ORIGINAL_SIZE + padding and size >= 8 and off + size == signed.stat().st_size,
            "Unexpected signature table placement")
    # Compare all original bytes except the two PE fields Authenticode updates.
    with original.open("rb") as a, signed.open("rb") as b:
        pos = 0
        for start, end in [(checksum, checksum + 4), (directory, directory + 8),
                           (ORIGINAL_SIZE, ORIGINAL_SIZE)]:
            require(pos <= start <= end <= ORIGINAL_SIZE, "Invalid comparison bounds")
            remaining = start - pos
            while remaining:
                n = min(1024 * 1024, remaining)
                require(a.read(n) == b.read(n), "Installer payload differs")
                remaining -= n
            a.seek(end)
            b.seek(end)
            pos = end
        require(b.read(padding) == b"\0" * padding, "Nonzero alignment bytes")
        header = b.read(8)
        require(len(header) == 8, "Missing WIN_CERTIFICATE")
        n, revision, kind = struct.unpack("<IHH", header)
        require(revision == 0x0200 and kind == 2 and n >= 8 and
                ((n + 7) & ~7) == size, "Unexpected WIN_CERTIFICATE structure")
        b.seek(off + n)
        require(b.read(size - n) == b"\0" * (size - n), "Nonzero signature padding")


def prepare(args):
    original = args.unsigned.resolve()
    require(original.is_file() and original.stat().st_size == ORIGINAL_SIZE
            and digest(original) == ORIGINAL_SHA, "Wrong frozen clean installer")
    installer = original
    status = "Unsigned held validation copy. Not a public release."
    if args.signed is not None:
        require(args.signed_sha256 and re.fullmatch(r"[0-9a-fA-F]{64}", args.signed_sha256),
                "Supply the exact SHA-256 from the local signing receipt")
        installer = args.signed.resolve()
        require(installer.is_file() and installer != original and
                digest(installer) == args.signed_sha256.lower(), "Signed input hash mismatch")
        verify_signed_payload(original, installer)
        status = ("Self-signed Authenticode installer. This is not a publicly trusted "
                  "certificate or a guarantee against SmartScreen warnings. "
                  "Do not bypass Windows security. Verify the final release record.")
    elif args.signed_sha256:
        raise ValueError("Signed hash without signed input")
    expected = digest(installer)
    out = args.stage.resolve()
    require(not out.exists(), "Stage must be a new directory")
    if args.zip is not None:
        archive = args.zip.resolve()
        require(not archive.exists() and archive.parent != out and out not in archive.parents,
                "ZIP must be a new file outside the two-file stage")
        require(archive.parent.is_dir(), "ZIP parent directory does not exist")
    out.mkdir(parents=True)
    shutil.copyfile(installer, out / SETUP)
    require(digest(out / SETUP) == expected, "Staged installer hash mismatch")
    text = (ROOT / "docs/RELEASE_README.txt").read_text(encoding="utf-8")
    for token, value in {"@INSTALLER_BYTES@":str(installer.stat().st_size),
                         "@INSTALLER_SHA256@":expected,
                         "@SIGNATURE_STATUS@":status,
                         "@MIT_LICENSE@":(ROOT / "LICENSE").read_text(encoding="utf-8").strip()}.items():
        require(text.count(token) == 1, "Missing or duplicated README token: " + token)
        text = text.replace(token, value)
    (out / README).write_bytes((text.rstrip() + "\n").encode("utf-8"))
    require({p.name for p in out.iterdir()} == {SETUP, README}, "Unexpected stage contents")
    if args.zip is not None:
        with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as z:
            for name in (SETUP, README):
                z.write(out / name, name)
        with zipfile.ZipFile(archive) as z:
            require(z.namelist() == [SETUP, README], "Unexpected ZIP entries")
            with z.open(SETUP) as f:
                require(hashlib.file_digest(f, "sha256").hexdigest() == expected,
                        "ZIP installer bytes differ")
            require(z.read(README) == (out / README).read_bytes(), "ZIP README differs")
        print("FLAT_ZIP_SHA256", digest(archive))
    print("FLAT_STAGE_PASS", expected, installer.stat().st_size,
          "signed-payload-comparison-only" if args.signed else "unsigned-held")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--unsigned", type=Path, required=True)
    p.add_argument("--signed", type=Path)
    p.add_argument("--signed-sha256")
    p.add_argument("--stage", type=Path, required=True)
    p.add_argument("--zip", type=Path, help="Optional local single ZIP; omit for Actions direct upload")
    prepare(p.parse_args())
