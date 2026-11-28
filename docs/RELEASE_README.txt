GLOBAL PULSE 0.1.1 / E2
Dietrich AI Labs | https://www.dietrichailabs.com
Windows x64 desktop news and public-source monitoring workstation

START HERE
==========
1. Extract this ZIP into a folder. It contains only GlobalPulse-Setup.exe
   and this README.txt. There is no second archive to extract.
2. Verify the installer SHA-256 shown below against the actual file and the
   trusted release record. In PowerShell:
   Get-FileHash .\GlobalPulse-Setup.exe -Algorithm SHA256
3. Close any running Global Pulse using its tray menu's Exit Completely.
   Back up the existing archive and settings before an upgrade:
   %LOCALAPPDATA%\DietrichAILabs\GlobalPulse
4. Run GlobalPulse-Setup.exe as an ordinary Windows user. Follow the setup
   prompts, read the component terms, and choose the installation location
   or leave its per-user default. An optional desktop shortcut is available.
   Do not disable Windows security or install an untrusted root certificate.
5. Open Global Pulse from Start. Choose your interests and whether to begin
   monitoring. Use Resume if monitoring is paused. Core configured public
   sources require no paid account or API key.

REQUIREMENTS AND DOWNLOAD INTEGRITY
===================================
64-bit Windows 10 version 2004 (build 19041) or later, or Windows 11.
Internet access is needed for live sources and media. The Microsoft Edge
WebView2 Runtime is required for live camera viewing; it is not installed by
this setup. Allow sufficient local disk space for the application, optional
translation models, and retained archive.

Installer: GlobalPulse-Setup.exe
Bytes: @INSTALLER_BYTES@
SHA-256: @INSTALLER_SHA256@
Signature: @SIGNATURE_STATUS@
Application/runtime source: d4ff8fb70b1dc8ae41b14f23ad519ca04450679a

USING GLOBAL PULSE
=================
Monitor: explore the map and feed; pan, zoom, search countries, and filter
by category, region or time. Select a report to inspect its evidence and
original source. Map locations may be approximate; missing locations are
not invented. Sources shows collection status and retry eligibility.
Refresh asks for eligible checks; it does not override provider intervals.

Briefs: choose Daily or Weekly and Generate. Large reports have navigable
preview pages; use the page control to read them. Export saves the complete
available report, not just the displayed page. Use the original source links
to verify evidence. Respect the applicable source terms when exporting or
sharing content.

Situations: save a selected event and reopen it to review changes. Economy
shows retained indicator observations, not real-time crisis predictions.
Alerts shows retained qualifying updates; Windows notification permissions
and Do Not Disturb affect visible notifications.

Radio: choose AM/FM/Internet Radio or HAM/SDR, select a receiver and use
Connect. WebSDR endpoints vary in tuning support; some open externally.
Cameras: select a still-image view or a manual live choice. Choose Connect
and review the consent prompt. Live video never starts merely by selecting
a camera or enabling automatic still images. Press Play if needed. Provider
availability varies; use Source to open the original provider page when
embedded playback is unavailable. Cameras show area context, not proof of
a reported incident. YouTube and KiwiSDR are not included.

Stop all media ends playback independently of monitoring. Closing the main
window normally hides the dashboard in the tray; double-click the radar
icon to reopen it. Use Exit Completely to stop the application.

TROUBLESHOOTING AND DATA
========================
- Initializing or a large Brief can take time. Allow the current operation
  to finish; do not repeatedly click Generate. The Sources page distinguishes
  provider outages, backoff and stale data.
- If a live player fails, check WebView2 and the original provider page.
  Do not circumvent provider restrictions or Windows security.
- To remove obsolete files from an older installation, exit completely,
  back up data, uninstall the old program, then install this one.
- Uninstall normally preserves the local archive, settings and exports.
  E2 uses archive schema 2; do not open a newer archive with an older build.
  A rollback requires the earlier application and its compatible backup.
- Optional local translation models may require separate consented downloads.
  The installed USER_GUIDE.md, SETTINGS_ALERTS.md, KNOWN_LIMITATIONS.md and
  THIRD_PARTY_NOTICES.md provide further detail.
- Global Pulse is an informational tool, not an emergency warning service.
  Verify important reports with appropriate authorities. No source or
  publisher endorsement, completeness or uninterrupted availability is implied.
- Support and source: https://github.com/dietrichailabs-oss/Global-News-Pulse/issues
  Do not post private archive contents, credentials or unnecessary personal data.

LICENSE AND CORRESPONDING SOURCE
================================
Dietrich AI Labs distributes its original authorized application code under
MIT. Third-party code, libraries, SDK components, datasets, feeds, publisher
content and media remain subject to their own terms; MIT does not relicense them.
Keep this README with the download: the full application license appears below.
The installed third-party notices and licenses/ directories remain applicable.

Source code and release materials:
https://github.com/dietrichailabs-oss/Global-News-Pulse
https://github.com/dietrichailabs-oss/Global-News-Pulse/releases

The corresponding Qt source archives for this binary must be made available
alongside the binary distribution at no charge under maintained distributor
control, with applicable notices and replacement/build instructions. The
following are the exact required archive identities (not claims that public
mirror links are already active):

qt-everywhere-src-6.12.0.zip
  604643023 bytes
  SHA-256 a72e89c33726d742e67edf494abf7b625eaffc756673221c9823322ecd1a32d1
pyside-setup-everywhere-src-6.12.0.zip
  23393479 bytes
  SHA-256 15b25c9e06f3acb8930c318192f3c20aee162f4b8d01bf4b4c60193c924cd847
qtwebengine-everywhere-src-6.140.0-rc.tar.xz
  580351144 bytes
  SHA-256 61257967afd9803a1db6403e86ea25c4efff8fad479bda365a9d81bfd709f621

If the corresponding-source offer is unavailable, contact the distributor
through the repository above. Qt/PySide libraries are separately loaded;
compatible modified libraries can be replaced after Exit Completely. See
the packaged source/replacement guidance and original applicable licenses.

@MIT_LICENSE@
