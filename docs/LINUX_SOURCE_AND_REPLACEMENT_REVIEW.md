# Linux Qt/PySide source access and replacement — review draft

**Scope:** Ubuntu 24.04 x86_64 engineering candidate `34b7933bb1957fb33580b558eea7d731f70f18b3`. This supplement is for Security/Compliance review and is not final distribution clearance. It does not change the existing Windows release or the audited Linux packages. The Linux application code is MIT licensed; third-party components retain their own applicable terms.

## Exact reference package

- Debian: 220209884 bytes, SHA-256 `7a4c732e4332e39221924c2a8d8cb0e300a1a7a92c0f4c8ce1f03956ea9d0468`.
- Portable: 315556557 bytes, SHA-256 `fb44ed2a1352b2584473a0106d9b97b3d41333d10debf6146436b59df56a4a53`.
- [Engineering exact-package and Qt audit](https://github.com/dietrichailabs-oss/Global-News-Pulse/actions/runs/46191665892): 2977 runtime paths, 502 ELF files, 79 notice files; 295/295 audited Qt/PySide/Shiboken ELF files matched hash-locked Linux wheel files.
- [Independent QA package audit](https://github.com/dietrichailabs-oss/Global-News-Pulse/actions/runs/46204756867): streaming verification of both packages and inspection of the actual prior audit receipts passed. Anonymous GitHub metadata request returned HTTP 403. This is a metadata-access failure, not evidence that the source assets were deleted or that the independent byte audit failed.

## Source access

The existing [corresponding-source archive release](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/tag/v0.1.1-source) provides these source archives at no charge. Engineering checked its asset records after the 403; all four expected records remain present. Public retrieval must remain available; a previous verified Windows source relocation does not establish current Linux source correspondence.

| Source | SHA-256 |
|---|---|
| [Qt 6.12.0](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-source/qt-everywhere-src-6.12.0.zip) | a72e89c33726d742e67edf494abf7b625eaffc756673221c9823322ecd1a32d1 |
| [PySide 6.12.0](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-source/pyside-setup-everywhere-src-6.12.0.zip) | 15b25c9e06f3acb8930c318192f3c20aee162f4b8d01bf4b4c60193c924cd847 |
| [Qt WebEngine/PDF 6.140.0-rc](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-source/qtwebengine-everywhere-src-6.140.0-rc.tar.xz) | 61257967afd9803a1db6403e86ea25c4efff8fad479bda365a9d81bfd709f621 |

[Source checksums](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-source/SHA256SUMS.txt). The Qt WebEngine/PDF archive identifies upstream commit `d505fc23640d2bd6345e6483eb73daf4e19f5829`. Existing source-side references and Windows native comparisons are not evidence of the Linux build's exact correspondence. QA found no matching Linux ELF entries in the existing vendor SBOM evidence. The matching Linux wheel versions, actual build metadata, build scripts, configuration, patches and Linux-specific source relationship still require review; do not claim the source obligation is closed merely because a wheel matches.

## Replacing compatible dynamically loaded libraries on Linux

The Debian package installs the application tree at `/opt/global-pulse` and a launcher at `/usr/bin/global-pulse`. The portable archive contains the same application runtime in its `GlobalPulse` directory. Unlike the Windows installer, the Debian-installed tree is package-manager owned.

Prefer an isolated ordinary-user copy for library replacement and debugging. Close the application completely using Exit Completely; back up the local archive separately (default `~/.local/share/global-pulse`, or the actual XDG_DATA_HOME location). Do not make the system installation writable to other users.

For the installed Debian candidate, a possible replacement workspace is:

```sh
mkdir -p "$HOME/global-pulse-library-review"
cp -a /opt/global-pulse "$HOME/global-pulse-library-review/runtime"
cd "$HOME/global-pulse-library-review/runtime"
```

Use a new destination that does not already exist, or start with a fresh verified portable archive extracted into a user-owned directory. Preserve executable permissions and relative symbolic links. Consult the supplied MANIFEST.json and identify the actual Linux Qt shared objects, PySide and Shiboken extension modules, loader aliases, plugins, helper executable, resources and translations under `_internal`. Do not blindly replace all system Qt libraries, replace Windows DLLs, or alter the unrelated Python runtime.

Build the desired interface-compatible Linux libraries from the corresponding sources and the matching Linux build configuration. Replace the related shared libraries and compatible bindings, plugin set, resources and helper where required as a consistent group. Preserve architecture, ABI, library names/SONAMEs, symlink targets and loader paths; consult the exact vendor Linux build configuration when it is established. Do not replace the source or library notices. Test the modified copy under a separate profile:

```sh
./GlobalPulse --data-dir "$HOME/global-pulse-library-review/test-profile" --no-start --skip-setup
```

Do not run the application as root or relax Chromium sandboxing, certificate verification, system security policy or library trust to force a modified runtime to start. The application's build integrity manifest is a release identity record, not a prohibition on user modifications. Users may exercise the rights granted by the applicable component licenses, including modification/replacement and reverse engineering to debug those modifications. A changed copy is not the original QA-approved package. Restore the verified original package if the replacement is incompatible.

This procedure is a proposed platform-specific method; an actual compatible replacement/relink demonstration and review of exact build configuration are still outstanding. No claim of a successfully tested modified runtime is made.

## Notice reconciliation — evidence for reviewers

Independent QA found aggregate Qt LGPL/GPL texts and WebEngine/PDF source notices present but empty per-distribution license-file arrays for pyside6, pyside6-addons, pyside6-essentials, pyside6-pdf, pyside6-webengine and shiboken6. Their wheel metadata reports LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only. Review the actual modules and aggregate notices against the chosen applicable license path; do not silently convert empty arrays to complete coverage.

Independent QA inspected actual installed license texts and exact wheel metadata in [hosted desktop continuation](https://github.com/dietrichailabs-oss/Global-News-Pulse/actions/runs/46204920043), [QA disposition](https://github.com/dietrichailabs-oss/Global-News-Pulse/issues/185#issuecomment-7247944848). The three NOASSERTION metadata flags have concrete notice evidence for Compliance review:

| Component | Actual notice evidence | SHA-256 |
|---|---|---|
| Original Global Pulse 0.1.1 code | MIT | bbf8fc3d8cae675a393ce29ade697cd213474b681f22ad1e3b67ee1ef1d76088 |
| Natural Earth geographic data | Separate public-domain data notice | 4d390c5da30e00bbff29add16ac2efbd6e51ab621a4d01b5233bf5f5f5ca470f |
| mock 5.2.0 | BSD-2-Clause text | 5831ee149d3850b28df8ff02fb7bd07cecda81e85cc8435c20827d3922202d34 |
| sacremoses 0.2.0 | MIT text | efe03a5e303b216ad2008b100da2ac2fbe6aa3ca442f2cfb931227f996fd2ebe |

These identify actual texts, not a new license grant or rewritten historical inventory. Retain original notices. Correct final notice metadata after Compliance review without altering the existing runtime merely to rename the flags.

### Linux build identity discrepancy

QA observed Qt 6.12.0, WebEngine 6.140.0, Chromium **140.0.7339.225**, and Qt build string `Qt 6.12.0 (x86_64-little_endian-lp64 shared (dynamic) release build; by GCC 11.5.0 20240719 (Red Hat 11.5.0-5))`. The Windows notice records Chromium 140.0.7339.264. No actual Linux ELF hash matched the existing vendor SPDX evidence, and the audited Linux wheels did not include a matching vendor SBOM. The Linux build/source relationship, including exact Chromium revision and patches/configuration, remains OPEN. Compare the actual source archive revision/version before claiming correspondence; an archive version match alone would not prove exact build provenance.

### Follow-up: public archive access and Chromium version

Actual engineering run [46205486560](https://github.com/dietrichailabs-oss/Global-News-Pulse/actions/runs/46205486560), job 141167087361, completed SUCCESS. All four anonymously downloaded source assets matched their exact pinned size and SHA-256; the source checksum file verified all three archives. The WebEngine archive's actual Chromium chrome/VERSION reports **140.0.7339.225**, matching the Linux wheel. This resolves the public-download access check and establishes a version-level match, not the exact vendor Linux build/source relationship. The older Windows notice .264 discrepancy remains historical; do not infer binary/source equivalence from a version string. Review build configuration, revision/patch evidence and corresponding-source scope before distribution.

Before distribution, reconcile each flag with exact notice evidence, provide the verified Linux source/build relationship and final Linux replacement guidance, resolve applicable media/provider scope and verify the final distributed package. No product rebuild has been performed for this review draft.
