# Linux Qt/PySide source access and replacement

The application is MIT licensed. Qt and PySide/Shiboken are separate dynamically loaded Linux libraries; their applicable licenses and notices are included under licenses/. This document replaces Windows-only replacement guidance for this edition. No Microsoft Windows components are included.

Obtain these sources at no charge from the maintained public source release:

- Qt 6.12.0: https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-source/qt-everywhere-src-6.12.0.zip — SHA-256 a72e89c33726d742e67edf494abf7b625eaffc756673221c9823322ecd1a32d1
- PySide 6.12.0: https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-source/pyside-setup-everywhere-src-6.12.0.zip — SHA-256 15b25c9e06f3acb8930c318192f3c20aee162f4b8d01bf4b4c60193c924cd847
- Qt WebEngine/PDF 6.140.0-rc: https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-source/qtwebengine-everywhere-src-6.140.0-rc.tar.xz — SHA-256 61257967afd9803a1db6403e86ea25c4efff8fad479bda365a9d81bfd709f621
- Source checksums: https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-source/SHA256SUMS.txt

The WebEngine/PDF archive is pinned to upstream RC commit d505fc23640d2bd6345e6483eb73daf4e19f5829. Actual archive version inspection and Linux wheel report agree on Chromium 140.0.7339.225. Engineering run 46205486560 verified anonymous access and archive hashes; run 46191665892 matched 295/295 Qt/PySide/Shiboken ELF files to pinned Linux wheels in the predecessor candidate. The current package's generated QT_LINUX_WHEEL_COMPARISON.json repeats the wheel-byte comparison. Those facts are not independent reconstruction of the vendor's exact upstream build scripts/patches/configuration. Existing Windows source maps and SPDX files are retained as historical source-side references, not Linux binary matches. The public source code for the application itself, lockfiles and build spec is available under the exact release tag and MANIFEST source commit.

## Use a compatible modified library

1. Exit Global Pulse completely and back up your data separately (default ~/.local/share/global-pulse). Close the external browser separately if used.
2. The Debian package installs /opt/global-pulse, owned by the package manager, with /usr/bin/global-pulse as launcher. Make a fresh user-owned copy, or extract the verified portable archive:

```sh
mkdir -p "$HOME/global-pulse-library-review"
cp -a /opt/global-pulse "$HOME/global-pulse-library-review/runtime"
cd "$HOME/global-pulse-library-review/runtime"
```

Use a new destination. Preserve executable modes and relative symlinks. Never make the installed application writable to other users.

3. Use the supplied MANIFEST.json, the Qt Linux wheel comparison and the relevant source/build instructions to locate the separate ELF shared objects, Python binding modules, loader aliases, matching Qt plugins/resources/translations and WebEngine helper under _internal. Build ABI-compatible x86_64 replacements from the applicable source and configuration; replace the matching library/bindings/plugins/resources as a consistent group, retaining SONAMEs, relative symlinks and loader paths. Do not replace unrelated system Qt or Python files. The portable and copied runtime are writable by their owner.
4. Test the modified runtime using an isolated data directory:

```sh
./GlobalPulse --no-start --skip-setup --data-dir "$HOME/global-pulse-library-review/test-profile"
```

Global Pulse does not enforce its release manifest at runtime to prevent compatible user modifications. The original manifest is an identity record, not a license restriction. Reverse engineering for debugging such modifications is not prohibited. Keep the original notices and respect applicable library licenses. Do not disable sandboxing or run as root. A changed runtime is no longer the original QA-tested package; compatibility with a particular modified build is not guaranteed.
