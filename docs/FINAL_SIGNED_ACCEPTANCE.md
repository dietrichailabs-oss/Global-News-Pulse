# Final physical acceptance and publication handoff — signed Global Pulse 0.1.1 / E2

Owner directed proceeding with final acceptance on November 28. This is an
operator checklist, not a claim of test execution or release clearance.
Keep the exact signed EXE and the two-file QA-corrected ZIP unchanged.

## 1. Preserve and verify the exact signed download

Use the QA-delivered `GlobalPulse-0.1.1-E2-Windows-x64-SelfSigned.zip`.
It is not yet a GitHub release asset. Do not substitute the unsigned workflow
artifact, demo installer, or the earlier ZIP with the unsigned README.

- ZIP: 249427400 bytes; SHA256 `7934833da53c8772162612b76b79c6be676a726e1360f2b708f3db8f10f6f273`.
- Sole EXE: 250095968 bytes; SHA256 `93f04537f570e95af1d265e21165ca018844178deba4070352aec3e4393730ed`.
- README: SHA256 `336686c1cf0cc3d247ffe7064e27fcfc69d329724d99db244a63f34bbbf10d41`.
- [Independent signed crypto/payload QA](https://github.com/dietrichailabs-oss/Global-News-Pulse/pull/183#issuecomment-7241332815).
- Signer: Dietrich AI Labs; thumbprint 51309F0B08F077EE25AF15A06BD67095E362C0AF.
  Self-signed RSA4096; no trusted timestamp; Windows reported an untrusted root.
  Do not change trust stores, disable protection, or bypass an OS block.

On Little Bro physical Windows using an ordinary user account, run this
read-only preflight using Python 3.12+ already available locally, with the actual ZIP path:

```powershell
python scripts/verify_signed_release_acceptance.py --zip "C:\path\GlobalPulse-0.1.1-E2-Windows-x64-SelfSigned.zip"
```

If verification fails, stop and report the exact error. Preserve the independently
verified unsigned original separately. Back up the closed application data
directory and exports before any upgrade. Do not erase user data. Use the
normal installer interactively, only if Windows policy permits it.

## 2. Affected physical checks (not a full regression rerun)

- Extract exactly the two root files. Record Get-AuthenticodeSignature output
  and actual Windows trust behavior for the signed setup. Install as standard
  user with normal setup prompts and record result, install path and setup log.
  A block is a finding, not a reason to weaken security.
- Confirm the installed runtime against original manifest/receipts from
  [artifact 15230589401](https://github.com/dietrichailabs-oss/Global-News-Pulse/actions/runs/46064298575/artifacts/15230589401).
  If that expires, extract the exact original 15230589401-receipts.zip member
  from [custody wrapper 15234589445](https://github.com/dietrichailabs-oss/Global-News-Pulse/actions/runs/46075810681/artifacts/15234589445).
  Use the original receipt archive, not an installed-generated manifest.

```powershell
python scripts/verify_signed_release_acceptance.py --zip "C:\path\GlobalPulse-0.1.1-E2-Windows-x64-SelfSigned.zip" --receipts "C:\path\original-receipts.zip" --installed-root "$env:LOCALAPPDATA\Programs\Dietrich AI Labs\Global Pulse"
```

Use the actual chosen installation directory. If old files remain or the
script reports any unexpected file, retain evidence; do not delete them
automatically. Report any inability to run the verifier separately.

- Start installed Global Pulse with monitoring paused and a dedicated test
  profile using `--data-dir` and `--no-start`. Confirm initial UI, map/feed
  navigation and tray hide/reopen. Record actual completion and failures.
- With owner consent and agreed provider scope, confirm normal collection and
  Daily/Weekly Brief generation, page navigation and export as applicable.
  Test radio/camera use only within agreed rights and record each tested or
  untested route. Prior intermittent UI stalls remain an explicit limitation.
- Exit Completely; verify app and helper processes terminate and no callback
  error/restart appears. Do not kill processes simply to obtain a PASS.
- Record exact ZIP/EXE identities, Windows account/session type (no personal
  identifiers), install/manifest result, observed timings, actual tested
  scope, untested items and screenshots/logs with sensitive data removed.
  Keep the corrected README and full MIT license with the distributed ZIP.
- Post a new top-level reply on PR #183, `To: QA / Engineering`, containing
  the above actual evidence; do not claim independent QA for operator work.

## 3. Final publication sequence — only after actual gate decisions

Security and Compliance return specific final dispositions of runtime,
SBOM/SDK, applicable source-use/media scope, notice delivery and distribution.
No repeated provider outreach or unrelated performance redesign.

Maintain public equivalent no-charge access to the three verified exact
corresponding Qt source archives, applicable notices, source/build and
replacement instructions. Publish source assets separately from the installer
ZIP. Verify actual public downloads and SHA256 against the pinned records
in packaging/licenses/QT-6.12.0-OPEN-SOURCE-COMPLIANCE.json.
Staging artifacts 15236645168 / 15235714736 / 15235594840 expire Dec27;
do not use expiring Actions links as a permanent source offer.

Reconcile the MIT documentation descendant and the exact binary source
d4ff8fb70b1dc8ae41b14f23ad519ca04450679a. Preserve both identities; do not
merge the experimental PR #183. The frozen installer still identifies itself
as version 0.1.1/E2, Engineering Candidate. Do not advertise a different
version or silently alter installer bytes. If a final README wording change
is required for public source URLs or status, change README only, recompute
ZIP/README hashes, verify signed EXE unchanged, and obtain final package QA.

After final clearance, use owner-controlled authenticated GitHub release
publication. Attach one flat installer ZIP (EXE and README only), not a
nested Actions artifact. Attach actual corresponding-source assets and
notices separately or use the maintained verified source offer. Publish
exact hashes, actual version and self-signed trust limitation in release
notes. Verify actual public download bytes and source URLs before adding the
website download link. No provider endorsement claims. Preserve rollback
and prior archive backup. This handoff does not create a release/tag, sign,
upload private keys, or authorize skipping an outstanding gate.
