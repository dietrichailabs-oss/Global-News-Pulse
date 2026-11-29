<p align="center">
  <img src="docs/assets/global-pulse-banner.svg" alt="Global Pulse — Dietrich AI Labs, See the world. Follow the story." width="100%">
</p>

<p align="center">
  <a href="https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/tag/v0.1.1"><img alt="Release v0.1.1" src="https://img.shields.io/badge/Release-v0.1.1-168A99?style=for-the-badge"></a>
  <img alt="Windows 10 and 11 x64" src="https://img.shields.io/badge/Windows-10%20%2F%2011%20x64-0078D4?style=for-the-badge&logo=windows11&logoColor=white">
  <a href="https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/tag/v0.1.1-linux"><img alt="Linux Ubuntu 24.04 x64" src="https://img.shields.io/badge/Linux-Ubuntu%2024.04%20x64-E95420?style=for-the-badge&logo=ubuntu&logoColor=white"></a>
  <a href="LICENSE"><img alt="MIT application license" src="https://img.shields.io/badge/License-MIT-2563EB?style=for-the-badge"></a>
  <img alt="Local-first" src="https://img.shields.io/badge/Privacy-Local--First-0F766E?style=for-the-badge">
</p>

<h1 align="center">Global Pulse 0.1.1</h1>

<p align="center">
  <strong>See the world. Follow the story.</strong><br>
  A free, local-first desktop workstation for source-linked global news, events and public information on Windows and Linux.<br>
  <strong>By Dietrich AI Labs.</strong>
</p>

<p align="center">
  <a href="https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/tag/v0.1.1"><strong>⬇ Windows download &amp; release notes</strong></a>
  &nbsp;•&nbsp;
  <a href="https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/tag/v0.1.1-linux"><strong>⬇ Linux downloads &amp; release notes</strong></a>
  &nbsp;•&nbsp;
  <a href="https://github.com/dietrichailabs-oss/Global-News-Pulse/issues"><strong>Report an issue</strong></a>
  &nbsp;•&nbsp;
  <a href="https://www.dietrichailabs.com/"><strong>Dietrich AI Labs</strong></a>
</p>

<p align="center"><sub>Windows x64 • Ubuntu 24.04 x64 • Free of charge • Core public sources require no paid account or API key</sub></p>

---

> [!NOTE]
> **Version 0.1.1 is available for Windows (November 28, 2026) and Linux (November 29, 2026).**
> The exact Windows E2 signed installer passed independent cryptographic and payload verification. The release was published before all final physical Windows and distribution acceptance records were complete. This is an early release, not a claim of complete independent platform, security, or provider certification.
>
> **Linux:** 591 regression tests passed, with independent exact-package and hosted desktop acceptance. The initial Ubuntu x64 edition opens live-video cameras in the user's external browser; embedded live video is not offered. Physical hardware, Wayland and other distributions have not received equivalent validation.

## What is Global Pulse?

Global Pulse brings publicly available news and event information into a single desktop workspace. Explore a world map, filter your local news archive, follow developing situations and prepare source-linked intelligence briefs. Use the original publisher links to check evidence rather than treating the application as an authority.

### Features

| Workspace | What you can do |
| --- | --- |
| **World Monitor** | Explore regional and global reporting on a map and filter by region, topic and time. |
| **News & evidence** | Review attributed reports, original links, developing claims and retained revisions. |
| **Situation Rooms** | Save events and revisit their evidence, timelines and changes. |
| **Intelligence Briefs** | Generate daily and weekly briefs, navigate larger report previews and export complete reports. |
| **Economy** | Review available economic indicators and country comparisons with their original source context. |
| **Alerts** | Review qualifying updates, configure notification preferences, quiet hours and source mutes. |
| **Radio & HAM/SDR** | Select public internet radio or curated WebSDR receivers, with available tuning and connection controls. |
| **Cameras** | Choose reviewed still-image views or open supported public live cameras. Windows offers embedded playback where supported; Linux opens the original provider page in your browser. |
| **Local archive & translation** | Retain settings and event records locally, with optional reviewed offline translation models. |

Global Pulse is not a video-stream aggregator: YouTube and KiwiSDR integration are not included. Radio and camera access depend on provider availability and permissions. Still-image views are not continuous video. A map marker, live camera or source report is not independent proof of an event.

## Download and get started

| Platform | Download | Requirements |
| --- | --- | --- |
| Windows | [Installer ZIP](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1/GlobalPulse-0.1.1-E2-Windows-x64-SelfSigned.zip) | Windows 10/11 x64 |
| Linux | [Debian installer (.deb)](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-linux/GlobalPulse-0.1.1-Linux-amd64.deb) | Ubuntu 24.04 x64 |
| Linux | [Portable archive (.tar.gz)](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-linux/GlobalPulse-0.1.1-Linux-x86_64-Portable.tar.gz) | Ubuntu 24.04 x64; system libraries required |

### Windows installation

**[Global Pulse 0.1.1 Windows installer ZIP](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1/GlobalPulse-0.1.1-E2-Windows-x64-SelfSigned.zip)** (249.4 MB)

The ZIP contains exactly two files: `GlobalPulse-Setup.exe` and `README.txt`.

1. Download the ZIP from GitHub and verify its SHA-256 against the release record below.
2. Extract both files into a folder. Read the included README and keep it with the installer.
3. Close any existing Global Pulse instance and back up your local archive before upgrading.
4. Run the setup normally if Windows permits it, following the installation and component-license prompts.
5. Open Global Pulse from the Start menu. Choose your interests and select **Resume** if monitoring is paused.
6. Use **Sources** to inspect collection status, **Briefs** to generate reports, and **Exit Completely** in the tray menu to stop the application.

**System requirements:** Windows 10 version 2004 (build 19041) or later, or Windows 11, 64-bit. Internet access for collection and public media. Microsoft Edge WebView2 Runtime is required for optional live-camera viewing. Additional disk space may be needed for the archive and optional translation models.

The installer is **self-signed by Dietrich AI Labs**, not signed by a publicly trusted certification authority. Windows may display trust or reputation warnings. Verify the download; never disable Windows protection or change trust settings just to run it.

<details>
<summary><strong>Verify the exact published installer (SHA-256)</strong></summary>

| File | Bytes |
| --- | ---: |
| GlobalPulse-0.1.1-E2-Windows-x64-SelfSigned.zip | 249,427,400 |
| GlobalPulse-Setup.exe (inside ZIP) | 250,095,968 |

ZIP SHA-256:
```text
7934833da53c8772162612b76b79c6be676a726e1360f2b708f3db8f10f6f273
```

EXE SHA-256:
```text
93f04537f570e95af1d265e21165ca018844178deba4070352aec3e4393730ed
```

On Windows:

```powershell
Get-FileHash .\GlobalPulse-0.1.1-E2-Windows-x64-SelfSigned.zip -Algorithm SHA256
Get-FileHash .\GlobalPulse-Setup.exe -Algorithm SHA256
```

The GitHub asset digest matches the previously approved ZIP. The embedded signature was independently verified for cryptographic integrity and unchanged installer payload. The signing certificate is self-signed and has no trusted timestamp; this does not establish public Windows publisher trust.

</details>

### Linux installation

**[Global Pulse 0.1.1 Linux release](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/tag/v0.1.1-linux)** — published November 29, 2026.

- [Debian installer (.deb)](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-linux/GlobalPulse-0.1.1-Linux-amd64.deb) (220.2 MB) — recommended.
- [Portable archive (.tar.gz)](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-linux/GlobalPulse-0.1.1-Linux-x86_64-Portable.tar.gz) (315.5 MB).
- [SHA-256 checksums](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-linux/SHA256SUMS.txt).

Download the desired package and checksum file to the same folder. For the Debian installer:

```sh
sha256sum --ignore-missing --check SHA256SUMS.txt
sudo apt install ./GlobalPulse-0.1.1-Linux-amd64.deb
global-pulse
```

The Debian package installs the required system dependencies and adds a Global Pulse application-menu entry. For portable use, extract the entire `GlobalPulse` directory into a user-owned folder, ensure required system libraries are installed, and run `./GlobalPulse` inside it.

**System requirements:** Ubuntu 24.04, x86_64 (amd64). Internet access for enabled public sources. Other distributions and architectures are not certified. Run the application as your normal desktop user, never as root.

**Linux-specific behavior:** notifications are opt-in and depend on desktop tray support. The three live-video camera entries open the original provider page using **Source**; snapshot cameras remain available inside Pulse. External browser playback is managed by that browser. Embedded live video is not offered on this release.

Your archive is stored under `$XDG_DATA_HOME/global-pulse` (default `~/.local/share/global-pulse`). Back it up before upgrading. To uninstall the Debian application, use `sudo apt remove global-pulse`; the separate user archive is retained.

[Linux user guide](https://github.com/dietrichailabs-oss/Global-News-Pulse/blob/v0.1.1-linux/docs/LINUX_RELEASE_README.md) · [Linux release notes](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/tag/v0.1.1-linux)

## Privacy and responsible use

- **Local archive:** settings, saved situations and collected records are retained on your PC. Exports are saved where you choose.
- **Public-source collection:** enabled feeds and media make network requests to their providers. Requests can expose your IP address to those services. Review source terms and enable only sources you are permitted to use.
- **Optional media and models:** Windows embedded live cameras require a separate manual connection and consent; Linux live-video cameras open original public pages only on explicit user request. Supported translation models require an optional download and then run locally.
- **Source transparency:** reporting origins, original links, timestamps and evidence qualifications are retained where available. Missing or approximate locations are not presented as exact locations.
- **Respect provider rights:** attribution, permitted use, access limits and applicable licenses remain important, including when exporting or sharing reports.

The application is informational. It is not an emergency-warning service, a guarantee of complete or independently verified reporting, or a substitute for official advice. Provider availability and interface responsiveness can vary.

## User documentation

- [Windows user guide](https://github.com/dietrichailabs-oss/Global-News-Pulse/blob/v0.1.1/docs/USER_GUIDE.md)
- [Settings and alerts](https://github.com/dietrichailabs-oss/Global-News-Pulse/blob/v0.1.1/docs/SETTINGS_ALERTS.md)
- [Known limitations and historical notes](https://github.com/dietrichailabs-oss/Global-News-Pulse/blob/v0.1.1/docs/KNOWN_LIMITATIONS.md)
- [Windows release downloads and notes](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/tag/v0.1.1)
- [Linux user guide](https://github.com/dietrichailabs-oss/Global-News-Pulse/blob/v0.1.1-linux/docs/LINUX_RELEASE_README.md)
- [Linux release downloads and notes](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/tag/v0.1.1-linux)

The Windows data directory is `%LOCALAPPDATA%\DietrichAILabs\GlobalPulse`. Exit Completely before backing it up. Preserve your data and a compatible archive backup before upgrading or rolling back. Closing the main window normally hides the application to the system tray.

## License and corresponding source

**[Corresponding-source downloads](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/tag/v0.1.1-source)** — separate from the Windows and Linux application downloads.

The [MIT License](LICENSE) covers original Global Pulse code and documentation that Dietrich AI Labs has authority to license. Third-party libraries, SDK components, datasets, feeds, publisher content and media retain their own terms and notices.

The following Qt/PySide source archives are provided without charge alongside the Windows and Linux downloads. Linux-specific verification and replacement instructions are included in the Linux package; wheel byte identity and source version matching are verified, not an independent reconstruction of the vendor's upstream Linux build configuration:

- [Qt 6.12.0 source](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-source/qt-everywhere-src-6.12.0.zip)
- [PySide 6.12.0 source](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-source/pyside-setup-everywhere-src-6.12.0.zip)
- [Qt WebEngine / PDF 6.140.0-rc source](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-source/qtwebengine-everywhere-src-6.140.0-rc.tar.xz)
- [Corresponding-source checksums](https://github.com/dietrichailabs-oss/Global-News-Pulse/releases/download/v0.1.1-source/SHA256SUMS.txt)
- [Source identities, licenses and replacement instructions](https://github.com/dietrichailabs-oss/Global-News-Pulse/blob/v0.1.1/packaging/licenses/qt-webengine-pdf/SOURCE-AND-REPLACEMENT.md) • [Qt compliance record](https://github.com/dietrichailabs-oss/Global-News-Pulse/blob/v0.1.1/packaging/licenses/QT-6.12.0-OPEN-SOURCE-COMPLIANCE.json)

- [Linux third-party notices](https://github.com/dietrichailabs-oss/Global-News-Pulse/blob/v0.1.1-linux/docs/LINUX_THIRD_PARTY_NOTICES.md) • [Linux source and library replacement instructions](https://github.com/dietrichailabs-oss/Global-News-Pulse/blob/v0.1.1-linux/docs/LINUX_SOURCE_AND_REPLACEMENT.md)

If an archive or required notice is unavailable, please report the issue to the distributor via GitHub Issues.

## Source and release identity

### Windows

Use the immutable [v0.1.1 source tag](https://github.com/dietrichailabs-oss/Global-News-Pulse/tree/v0.1.1) for the released application's source and associated licensing documentation. The tag points to `2a83254e5543e19e38c9dd5429b40ee96ae5cfad`; its runtime/test source is `d4ff8fb70b1dc8ae41b14f23ad519ca04450679a`.

The published installer is the original verified package with a signature added and a corrected accompanying README, not a rebuild from this landing-page documentation. Independent Windows regression evidence records 2,412 tests and 10 subtests passed, eight offline lifecycle checks, and 3,360 runtime files verified; scope exclusions and pending physical acceptance are distinct from those passes. [Signed-package QA evidence](https://github.com/dietrichailabs-oss/Global-News-Pulse/pull/183#issuecomment-7241332815).

### Linux

The immutable [v0.1.1-linux source tag](https://github.com/dietrichailabs-oss/Global-News-Pulse/tree/v0.1.1-linux) identifies exact application commit `0ee2ac3e0f3d466ef1a423623464adb827b22aa2`. The hosted Ubuntu build passed 591 regression tests. Independent QA verified 2,975 runtime paths, 502 ELF files and 295 matching Qt wheel ELF identities. The installed frozen application's browser-only camera controls, explicit URL dispatch to an offline test handler, normal exit and database integrity passed. Both publicly downloaded Linux packages were verified against the approved package bytes after publication.

[Linux build](https://github.com/dietrichailabs-oss/Global-News-Pulse/actions/runs/46272971159) · [Independent package audit](https://github.com/dietrichailabs-oss/Global-News-Pulse/actions/runs/46279104020) · [Final desktop acceptance](https://github.com/dietrichailabs-oss/Global-News-Pulse/actions/runs/46279981038) · [Public download verification](https://github.com/dietrichailabs-oss/Global-News-Pulse/actions/runs/46281999371)

The default branch is a repository landing page and earlier engineering source until source integration is reconciled. Do not use its checkout as the exact released build.

## Support

- **Bugs and suggestions:** [GitHub Issues](https://github.com/dietrichailabs-oss/Global-News-Pulse/issues)
- **Publisher and other software:** [DietrichAILabs.com](https://www.dietrichailabs.com/)
- Please exclude private archive contents, credentials and unnecessary personal details from public reports.

**Publisher: Dietrich AI Labs** · Copyright © 2026 Dietrich AI Labs.
