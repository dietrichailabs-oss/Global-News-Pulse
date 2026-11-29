# Global Pulse 0.1.1 — Linux edition

Free, MIT-licensed Global Pulse public-source monitoring application for Ubuntu 24.04 x86_64. This initial Linux edition is separate from the Windows download. Debian derivatives, Wayland and Nyx OS have not received equivalent acceptance; ARM is not supported by this build.

## Install

Download the amd64 Debian package from the Linux release. Verify its SHA-256 against the release checksums, then run:

```sh
sudo apt install ./GlobalPulse-0.1.1-Linux-amd64.deb
global-pulse
```

Launch from Applications → Global Pulse. Run as an ordinary desktop user, never as root. For the portable archive, extract the entire GlobalPulse directory to a user-owned folder, install required Ubuntu system libraries if needed, and execute `./GlobalPulse` from that directory. The Debian package installs the needed system dependencies automatically.

## Features and Linux-specific limits

News monitoring, crisis map, source attribution, local archive, intelligence briefs, economic observations, radio/HAM and reviewed snapshot camera bank use the cross-platform implementation. Provider availability varies. Actual live audio, all live sources and optional translation models have not received full Linux provider acceptance.

- Notifications are opt-in and use the desktop's Qt tray support. If unsupported, alerts remain in Pulse history. Notification clicks reopen the dashboard, not a guessed event. Hosted X11 testing confirmed a visible tray balloon and suppression behavior; other desktops may behave differently.
- The three live-video camera entries open the original public source in your default browser using **Source**. Embedded live playback is not offered on this first Linux edition: tested Qt supports VP9 but not H.264, and live video was not verified. Snapshot cameras remain available inside Pulse. The external browser is a separate application; Pulse does not control or close its playback. Provider terms apply. No new codec binaries, recording, stream extraction or automatic live connections.
- Keep browser sandboxing enabled. Do not run the GUI as root or set Chromium no-sandbox flags.
- Hosted Ubuntu X11 tests do not establish physical hardware, other distributions, or every desktop's support.

Data is stored separately under `$XDG_DATA_HOME/global-pulse` (default `~/.local/share/global-pulse`). Back up the archive before updates. Remove the Debian app with `sudo apt remove global-pulse`; its separate user archive is retained.

## Source and third-party licenses

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), `licenses/LINUX_LICENSE_INVENTORY.json` and `licenses/qt-open-source/corresponding-source/SOURCE-AND-REPLACEMENT.md`. Source code for this exact application build is identified in MANIFEST.json and the Linux release tag. The no-charge Qt/PySide source downloads are maintained at https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/tag/v0.1.1-source. The Windows SDK and WebView2 helper are not shipped on Linux. Historical Windows source records do not establish Linux binary provenance.
