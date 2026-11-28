# Global Pulse Linux 0.1.1 — engineering candidate

Baseline: published Windows source tag v0.1.1 (2a83254e5543e19e38c9dd5429b40ee96ae5cfad; runtime d4ff8fb70b1dc8ae41b14f23ad519ca04450679a). The Linux packaging branch does not change the Windows binary, source tag, or public installer.

## First supported test target

Ubuntu 24.04 x86_64, ordinary unprivileged graphical desktop session. Build a frozen onedir executable, a single Debian package, and a portable tar archive from the exact same payload. These are HELD engineering artifacts, not a public Linux release. Debian derivatives and Nyx OS require their own clean installation and desktop verification. AppImage is a later packaging target, not claimed here.

The application already uses XDG_DATA_HOME/global-pulse (default ~/.local/share/global-pulse) outside its installed files. The Debian package provides /usr/bin/global-pulse and an application-menu entry; no services, login tasks, maintainer scripts, privileged application execution, system trust changes, or removal of user data.

## Linux desktop notifications — next candidate

The Linux adapter uses the existing Qt tray and desktop notification service, with explicit opt-in, monitoring/quiet/mute checks, bounded duplicate suppression, and a five-second submission interval. The desktop may not support tray notifications: in that case alerts stay in local history. Qt notification requests do not prove visible delivery. A notification click only reopens the dashboard; per-notification event activation and cold activation are not available through this backend. No new network connection, subprocess or Microsoft component terms are used. Already submitted notifications can remain in desktop history after opt-out. Native visual notification delivery remains to be tested on an ordinary Linux desktop. The first frozen Linux package remains a separate candidate with no Linux notification adapter.

## Platform boundaries

- Core monitor, source-linked news, saved situations, archive, economic observations, briefs, radio, WebSDR, snapshots and optional local translation use the existing source and pinned cross-platform Python/Qt dependencies. Actual live provider, audio and translation-model acceptance is separate from offline tests.
- Native Windows notifications and the Windows WebView2 live camera helper are not bundled. The separate Linux notification-adapter candidate provides tray-backed requests where supported; internal alert history remains available. For manual live cameras use the existing original Source link in an external browser. Linux desktop notification and native live camera integration need separate, reviewed implementation and testing; do not advertise feature parity.
- Do not set Chromium no-sandbox, disable the Qt WebEngine sandbox, or run the GUI as root.
- Linux-native Qt library versions, LGPL replacement/install paths, notices, source correspondence and actual SBOM must receive platform-specific independent review; Windows PE comparisons are not Linux evidence. The existing source archives are useful inputs, not proof of the Linux binary's exact correspondence. Keep candidate files held until QA/security/compliance and Linux owner acceptance.

## Engineering checks

The Ubuntu workflow installs the existing hash-locked dependency sets, runs current-contract and platform adapter tests, builds a separate Linux PyInstaller spec, inventories the frozen payload and license notices, creates a Debian package and portable tar archive, and verifies exact installed and extracted payloads. Hosted Xvfb/XCB captures are actual Linux GUI rendering but not a physical desktop/Wayland/audio/live-media test. The smoke uses isolated paused and synthetic profiles, never production archives or live providers. No public release or automatic merge is authorized by CI.

To test a QA-approved engineering package locally on a disposable compatible Ubuntu desktop, install using the normal package manager after verifying the exact artifact checksums; launch Global Pulse from Applications or `global-pulse` as the ordinary user. Back up any existing XDG data before upgrading. Removal leaves the separate user data directory alone. Do not run an unreviewed package on a production system.

Report actual package identity, failures and untested features. No skipped test is a pass.
