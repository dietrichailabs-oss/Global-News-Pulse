"""Build and smoke a held Linux-only package from the frozen application payload."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata as metadata
import json
import os
import pathlib
import platform
import re
import shutil
import sqlite3
import struct
import subprocess
import sys
from datetime import datetime, timezone

from package_manifest import (RUNTIME_COMPONENTS, REVIEWED_LICENSE_FALLBACKS,
                              REVIEWED_LICENSE_ROOT, QT_COMPLIANCE_FILES,
                              QT_EXPECTED_DISTRIBUTIONS, QT_FORBIDDEN_RUNTIME_PREFIXES,
                              QT_FORBIDDEN_QML_FRAGMENTS)
from qt_distribution import materialize_notice_parts

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "2a83254e5543e19e38c9dd5429b40ee96ae5cfad"
RUNTIME = "d4ff8fb70b1dc8ae41b14f23ad519ca04450679a"
VERSION = "0.1.1"
PACKAGE = "global-pulse"
DEPS = (
    "libc6 (>= 2.39), libstdc++6, libgcc-s1, libegl1, libopengl0, libgl1, "
    "libglib2.0-0t64, libx11-6, libx11-xcb1, libxcb1, libxcb-cursor0, "
    "libxcb-xinerama0, libxcb-randr0, libxcb-render-util0, libxcb-image0, "
    "libxcb-keysyms1, libxcb-icccm4, libxcb-shape0, libxcb-xfixes0, libxcb-sync1, "
    "libxkbcommon0, libxkbcommon-x11-0, libfontconfig1, libfreetype6, libdbus-1-3, "
    "libpulse0, libasound2t64, libnss3, libnspr4, libxcomposite1, libxdamage1, "
    "libxfixes3, libxrandr2, libxext6, libdrm2, libgbm1, fonts-dejavu-core, xdg-utils"
)
def check(condition, message):
    if not condition:
        raise RuntimeError(message)

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")

def run(args, **kwargs):
    return subprocess.run([str(a) for a in args], check=True, **kwargs)

def canonical(name):
    return re.sub(r"[-_.]+", "-", name).lower()

def inventory(root, *, exclude_manifest=True):
    root = root.resolve(strict=True)
    rows = []
    for p in sorted(root.rglob("*")):
        relative = p.relative_to(root).as_posix()
        if exclude_manifest and relative == "MANIFEST.json":
            continue
        if p.is_symlink():
            link = os.readlink(p)
            check(not os.path.isabs(link) and p.resolve(strict=True).is_relative_to(root),
                  f"Unsafe or escaped runtime symlink: {relative}")
            rows.append({"path": relative, "type": "symlink", "target": link})
        elif p.is_file():
            rows.append({"path":relative, "type":"file", "bytes":p.stat().st_size,
                         "sha256":sha(p), "mode":oct(p.stat().st_mode & 0o777)})
        else:
            check(p.is_dir(), f"Unexpected runtime object: {relative}")
    return rows

def runtime_gate(root):
    check((root/"GlobalPulse").is_file() and os.access(root/"GlobalPulse", os.X_OK), "Missing Linux executable")
    with (root/"GlobalPulse").open("rb") as f:
        header = f.read(20)
    check(header[:6] == b"\x7fELF\x02\x01" and struct.unpack("<H",header[18:20])[0] == 62,
          "Executable is not ELF x86_64")
    seen = set()
    for p in root.rglob("*"):
        rel = "/" + p.relative_to(root).as_posix().lower()
        base = p.name.lower().removeprefix("lib")
        check(not p.name.lower().endswith((".exe", ".dll")) or p.name.lower().endswith(".dll.so"),
              f"Unexpected Windows binary: {rel}")
        check(not any(base.startswith(x) for x in QT_FORBIDDEN_RUNTIME_PREFIXES),
              f"Forbidden Qt native module: {rel}")
        qml = rel.replace("/pyside6/qt/qml/", "/pyside6/qml/")
        check(not any(x in qml for x in QT_FORBIDDEN_QML_FRAGMENTS), f"Forbidden Qt QML module: {rel}")
        if p.is_file():
            seen.add(base)
    for prefix in ("qt6core.so", "qt6gui.so", "qt6widgets.so", "qt6network.so", "qt6webenginecore.so"):
        check(any(x.startswith(prefix) for x in seen), f"Missing Linux Qt component: {prefix}")
    check("qtwebengineprocess" in seen, "Qt WebEngine helper missing")
    check(not (root/"notifications").exists() and not (root/"camera").exists(), "Windows helper bundled")

def license_inventory(root):
    out = root/"licenses"
    out.mkdir()
    rows = []
    for dist in sorted(metadata.distributions(), key=lambda x: canonical(x.metadata.get("Name",""))):
        name = canonical(dist.metadata.get("Name",""))
        if name not in RUNTIME_COMPONENTS:
            continue
        copied = []
        target = out/(name+"-"+dist.version)
        for item in dist.files or []:
            path = pathlib.Path(str(item))
            if not any(x in path.name.lower() for x in ("license", "licence", "copying", "notice", "copyright")):
                continue
            actual = pathlib.Path(dist.locate_file(item))
            if not actual.is_file() or actual.stat().st_size > 5*1024*1024:
                continue
            target.mkdir(exist_ok=True)
            name_safe = re.sub(r"[^A-Za-z0-9_.-]","_",str(item))
            dest = target/name_safe
            shutil.copyfile(actual,dest)
            copied.append(dest.relative_to(root).as_posix())
        fallback = REVIEWED_LICENSE_FALLBACKS.get((name, str(dist.version)))
        if not copied and fallback:
            target.mkdir(exist_ok=True)
            dest = target/fallback
            shutil.copyfile(REVIEWED_LICENSE_ROOT/fallback,dest)
            copied.append(dest.relative_to(root).as_posix())
        rows.append({"name":name,"version":dist.version,"license_files":sorted(set(copied)),
                     "license":dist.metadata.get("License-Expression") or dist.metadata.get("License") or "NOASSERTION"})
    by_name = {x["name"]:x for x in rows}
    for name, version in QT_EXPECTED_DISTRIBUTIONS.items():
        check(by_name.get(name,{}).get("version")==version, f"Unpinned Qt distribution: {name}")
    qt = out/"qt-open-source"
    qt.mkdir()
    for name in QT_COMPLIANCE_FILES:
        shutil.copyfile(REVIEWED_LICENSE_ROOT/name,qt/name)
    bundle = REVIEWED_LICENSE_ROOT/"qt-webengine-pdf"
    mapping = json.loads((bundle/"SOURCE_MAP.json").read_text())
    # These are source/notice reference inputs; do not copy the Windows PE
    # comparison receipt as evidence that Linux ELF binaries were mapped.
    source_dir = qt/"corresponding-source"
    source_dir.mkdir()
    shutil.copyfile(bundle/"SOURCE_MAP.json",source_dir/"SOURCE_MAP.json")
    shutil.copyfile(ROOT/"docs/LINUX_SOURCE_AND_REPLACEMENT.md",source_dir/"SOURCE-AND-REPLACEMENT.md")
    expected = mapping["documents"]["SOURCE-NOTICES.txt"]
    materialize_notice_parts(bundle,source_dir/"SOURCE-NOTICES.txt",expected)
    for p in sorted(bundle.glob("*.source.spdx")):
        shutil.copyfile(p,source_dir/p.name)
    for p in sorted(bundle.glob("*.spdx.json")):
        shutil.copyfile(p,source_dir/p.name)
    for name in ("LICENSE.txt","LICENSE"):
        p = pathlib.Path(sys.base_prefix)/name
        if p.is_file():
            shutil.copyfile(p,out/("Python-"+platform.python_version()+"-"+name))
    # Reconcile only the actual exact license texts inspected by independent QA.
    reviewed = {
        "global-pulse": ("0.1.1","MIT","bbf8fc3d8cae675a393ce29ade697cd213474b681f22ad1e3b67ee1ef1d76088"),
        "mock": ("5.2.0","BSD-2-Clause","5831ee149d3850b28df8ff02fb7bd07cecda81e85cc8435c20827d3922202d34"),
        "sacremoses": ("0.2.0","MIT","efe03a5e303b216ad2008b100da2ac2fbe6aa3ca442f2cfb931227f996fd2ebe"),
    }
    for name,(version,expression,digest) in reviewed.items():
        row=by_name[name]
        check(row["version"]==version and any(sha(root/p)==digest for p in row["license_files"]),
              f"Previously reviewed license identity changed: {name}")
        row["original_license_metadata"]=row["license"]
        row["license"]=expression
        row["license_evidence_sha256"]=digest
    shared=[(qt/name).relative_to(root).as_posix() for name in ("Qt-LGPL-3.0-only.txt","Qt-GPL-3.0-only.txt","Chromium-140-BSD-LICENSE.txt","PDFium-BSD-Apache-LICENSE.txt")]
    shared.append((source_dir/"SOURCE-NOTICES.txt").relative_to(root).as_posix())
    for name in QT_EXPECTED_DISTRIBUTIONS:
        by_name[name]["shared_notice_references"]=shared
        by_name[name]["notice_scope"]="Aggregate Qt texts; original per-wheel license-file list preserved"
    # Match every shipped Qt/PySide/Shiboken ELF by exact bytes to the
    # hash-locked Linux wheel files, rather than Windows PE/SPDX hashes.
    wheels={}
    for name in QT_EXPECTED_DISTRIBUTIONS:
        dist=metadata.distribution(name)
        for item in dist.files or []:
            p=pathlib.Path(dist.locate_file(item))
            if not p.is_file():
                continue
            with p.open("rb") as f:
                if f.read(4)!=b"\x7fELF":
                    continue
            wheels.setdefault(p.name,[]).append({"distribution":name,"version":dist.version,"wheel_path":str(item),"sha256":sha(p)})
    mapped=[]
    for p in sorted(root.rglob("*")):
        rel=p.relative_to(root)
        if p.is_symlink() or not p.is_file() or not any(part.lower() in {"pyside6","shiboken6"} for part in rel.parts):
            continue
        with p.open("rb") as f:
            if f.read(4)!=b"\x7fELF":
                continue
        digest=sha(p)
        matches=[w for w in wheels.get(p.name,[]) if w["sha256"]==digest]
        check(matches,f"Unmatched Linux Qt wheel ELF: {rel}")
        mapped.append({"path":rel.as_posix(),"sha256":digest,"wheel_matches":matches})
    check(bool(mapped),"No Linux Qt ELF wheel matches")
    from PySide6.QtCore import qVersion,QLibraryInfo
    from PySide6.QtWebEngineCore import qWebEngineVersion,qWebEngineChromiumVersion
    check(qVersion()=="6.12.0" and qWebEngineVersion()=="6.140.0" and qWebEngineChromiumVersion()=="140.0.7339.225","Unexpected Linux Qt build identity")
    write_json(out/"QT_LINUX_WHEEL_COMPARISON.json",{"scope":"Exact Linux packaged ELF-to-wheel byte mapping; not independently reconstructed vendor upstream build provenance","qt":qVersion(),"qt_build":QLibraryInfo.build(),"webengine":qWebEngineVersion(),"chromium":qWebEngineChromiumVersion(),"matched":len(mapped),"unmatched":0,"files":mapped})
    inventory_data = {"scope":"Initial Linux release notice inventory; aggregate Qt and historical Windows evidence are distinguished",
                      "distributions":rows,
                      "missing_license_texts":[x["name"] for x in rows if not x["license_files"]],
                      "unresolved_license_metadata":[x["name"] for x in rows if x["license"]=="NOASSERTION"],
                      "linux_elf_source_mapping":"Exact shipped ELF-to-wheel mapping recorded in QT_LINUX_WHEEL_COMPARISON.json; verified source archive version match; exact vendor build configuration not independently reconstructed",
                      "source_reference":"https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/tag/v0.1.1-source"}
    write_json(out/"LINUX_LICENSE_INVENTORY.json",inventory_data)
    return inventory_data

def prepare(runtime, out):
    check(sys.platform=="linux" and platform.machine()=="x86_64" and os.geteuid()!=0,"Build requires ordinary Linux x64 user")
    runtime = runtime.resolve(strict=True)
    out.mkdir(parents=True,exist_ok=False)
    runtime_gate(runtime)
    shutil.copyfile(ROOT/"LICENSE",runtime/"LICENSE")
    # Linux-facing instructions replace Windows-specific user/notice copy.
    shutil.copyfile(ROOT/"docs/LINUX_RELEASE_README.md",runtime/"README.md")
    shutil.copyfile(ROOT/"docs/LINUX_THIRD_PARTY_NOTICES.md",runtime/"THIRD_PARTY_NOTICES.md")
    shutil.copyfile(ROOT/"docs/LINUX_RELEASE_README.md",runtime/"USER_GUIDE.md")
    licenses = license_inventory(runtime)
    source = subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    manifest = {"source":source,"windows_source_tag":BASE,"windows_runtime":RUNTIME,
                "platform":"Ubuntu 24.04 x86_64 initial Linux release candidate","files":inventory(runtime),
                "manifest_excludes_self":True,"public_release":"OWNER SCOPE APPROVED; EXACT PACKAGE VERIFICATION REQUIRED"}
    write_json(runtime/"MANIFEST.json",manifest)
    # Package-manager-owned application files; user archive is never included.
    stage = out/"deb-root"
    installed = stage/"opt/global-pulse"
    installed.parent.mkdir(parents=True)
    shutil.copytree(runtime,installed,symlinks=True)
    desktop_dir=stage/"usr/share/applications"
    desktop_dir.mkdir(parents=True)
    (desktop_dir/"global-pulse.desktop").write_text(
        "[Desktop Entry]\nType=Application\nName=Global Pulse\nComment=Global news and public-source monitoring\n"
        "Exec=global-pulse\nIcon=global-pulse\nTerminal=false\nCategories=Network;News;\n",encoding="utf-8")
    icon_dir=stage/"usr/share/icons/hicolor/256x256/apps"
    icon_dir.mkdir(parents=True)
    shutil.copyfile(ROOT/"global_pulse/resources/pulse.png",icon_dir/"global-pulse.png")
    bin_dir=stage/"usr/bin"
    bin_dir.mkdir(parents=True)
    launcher=bin_dir/"global-pulse"
    launcher.write_text("#!/bin/sh\nexec /opt/global-pulse/GlobalPulse \"$@\"\n",encoding="utf-8")
    launcher.chmod(0o755)
    doc=stage/"usr/share/doc/global-pulse"
    doc.mkdir(parents=True)
    shutil.copyfile(ROOT/"LICENSE",doc/"copyright")
    debian=stage/"DEBIAN"
    debian.mkdir()
    (debian/"control").write_text(
        f"Package: {PACKAGE}\nVersion: {VERSION}-1\nSection: net\nPriority: optional\nArchitecture: amd64\n"
        "Maintainer: Dietrich AI Labs <dietrichailabs@gmail.com>\n"
        f"Depends: {DEPS}\nHomepage: https://github.com/dietrichailabs-oss/Global-News-Pulse\n"
        "Description: Global Pulse public-source monitoring workstation\n"
        " Linux engineering candidate for Ubuntu 24.04 x64.\n",encoding="utf-8")
    check(inventory(installed)==manifest["files"],"Debian staging payload mismatch")
    files = out/"packages"
    files.mkdir()
    deb=files/"GlobalPulse-0.1.1-Linux-amd64-HELD.deb"
    run(["dpkg-deb","--root-owner-group","-Zxz","--build",stage,deb])
    archive=files/"GlobalPulse-0.1.1-Linux-x86_64-Portable-HELD.tar.gz"
    run(["tar","-czf",archive,"-C",runtime.parent,runtime.name])
    extract=out/"deb-extracted"
    run(["dpkg-deb","-x",deb,extract])
    verify_payload(extract/"opt/global-pulse",manifest)
    portable=out/"portable-extracted"
    portable.mkdir()
    run(["tar","-xzf",archive,"-C",portable])
    verify_payload(portable/runtime.name,manifest)
    checksums="".join(f"{sha(p)}  {p.name}\n" for p in sorted(files.iterdir()))
    (files/"SHA256SUMS.txt").write_text(checksums,encoding="utf-8")
    shutil.copyfile(runtime/"MANIFEST.json",out/"MANIFEST.json")
    shutil.copyfile(runtime/"licenses/LINUX_LICENSE_INVENTORY.json",out/"LINUX_LICENSE_INVENTORY.json")
    write_json(out/"PACKAGE_RECEIPT.json",{"source":source,"files":len(manifest["files"]),
                "status":"BUILT_AND_EXTRACTED_PAYLOAD_VERIFIED_PENDING_TESTS",
                "missing_license_texts":licenses["missing_license_texts"],
                "unresolved_license_metadata":licenses["unresolved_license_metadata"],
                "assets":[{"name":p.name,"bytes":p.stat().st_size,"sha256":sha(p)} for p in sorted(files.iterdir())]})
    print("Linux held packages built; both extracted payloads verified.",flush=True)

def verify_payload(root, manifest):
    check(inventory(root)==manifest["files"],f"Installed or extracted payload differs: {root.name}")
    check(json.loads((root/"MANIFEST.json").read_text())==manifest,"Manifest itself differs")

def smoke(runtime,out,label):
    check(os.geteuid()!=0,"Do not run GUI as root")
    out.mkdir(parents=True,exist_ok=False)
    exe=runtime/"GlobalPulse"
    version=subprocess.check_output([str(exe),"--version"],text=True,timeout=30)
    check("0.1.1" in version,"Version mismatch")
    env=os.environ.copy()
    env["QT_QPA_PLATFORM"]="xcb"
    env["XDG_DATA_HOME"]=str(out/"xdg-data")
    env["XDG_CONFIG_HOME"]=str(out/"xdg-config")
    env["XDG_CACHE_HOME"]=str(out/"xdg-cache")
    env["QTWEBENGINE_DISABLE_SANDBOX"]="0"
    env.pop("QTWEBENGINE_CHROMIUM_FLAGS",None)
    env.pop("DISPLAY",None)
    checks=[]
    for kind in ("empty","synthetic"):
        profile=out/(kind+"-profile")
        image=out/(kind+".png")
        args=[exe,"--no-start","--skip-setup","--data-dir",profile,"--snapshot",image]
        if kind=="synthetic":
            args += ["--demo","--fixture",ROOT/"tests/fixtures/crisis.json",
                     "--snapshot-first-fixture-event","--snapshot-size","1440x940"]
        with (out/(kind+".log")).open("wb") as log:
            run(["xvfb-run","-a","-s","-screen 0 1600x1000x24",*args],env=env,timeout=120,stdout=log,stderr=subprocess.STDOUT)
        check(image.is_file() and image.stat().st_size>1000,"GUI snapshot missing")
        d=json.loads(image.with_suffix(".json").read_text())
        check(d.get("platform_backend")=="xcb" and d.get("image_saved") and d.get("ascii_font_coverage"),
              "Actual XCB GUI snapshot or fonts failed")
        db=profile/("synthetic.sqlite3" if kind=="synthetic" else "global-pulse.sqlite3")
        check(db.is_file(),"Expected isolated database missing")
        with sqlite3.connect(f"file:{db}?mode=ro",uri=True) as conn:
            counts={t:conn.execute("SELECT count(*) FROM "+t).fetchone()[0] for t in ("reports","events")}
        if kind=="empty":
            check(not any(counts.values()),"Paused fresh archive not empty")
        else:
            check(all(counts.values()) and not (profile/"global-pulse.sqlite3").exists() and d.get("synthetic_selected_event"),
                  "Synthetic archive isolation or selected event failed")
        checks.append({"kind":kind,"image_sha256":sha(image),"counts":counts,"backend":"xcb"})
    write_json(out/"SMOKE.json",{"status":"PASS","scope":"Hosted Ubuntu Xvfb XCB offline launch/render/clean exit",
        "label":label,"version":version.strip(),"checks":checks,"live_media":"NOT RUN",
        "linux_native_notifications":"NOT EXERCISED BY THIS SNAPSHOT","physical_desktop":"NOT RUN","independent_qa":"PENDING"})
    print("Linux GUI smoke PASS",label,flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=("prepare","verify","smoke"))
    p.add_argument("--runtime",type=pathlib.Path,required=True)
    p.add_argument("--out",type=pathlib.Path,required=True)
    p.add_argument("--label",default="frozen")
    a=p.parse_args()
    if a.action=="prepare":
        prepare(a.runtime,a.out)
    elif a.action=="verify":
        verify_payload(a.runtime,json.loads(a.out.read_text()))
        print("Exact runtime verification PASS",a.runtime)
    else:
        smoke(a.runtime,a.out,a.label)
