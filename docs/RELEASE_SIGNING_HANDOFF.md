# Global Pulse — local signing and final release handoff

**Held release preparation.** Version 0.1.1 / E2. The owner selected MIT for
original application code and local self-signing. Neither this document nor the
license changes the already-tested runtime or constitutes final publication
authorization. No signing has been executed by this documentation change.

## Immutable unsigned baseline

- Application/test source: `d4ff8fb70b1dc8ae41b14f23ad519ca04450679a`.
- Windows package run: https://github.com/dietrichailabs-oss/Global-News-Pulse/actions/runs/46064298575
- Exact clean installer: https://github.com/dietrichailabs-oss/Global-News-Pulse/actions/runs/46080162258/artifacts/15236352273
- Outer artifact ZIP SHA-256:
  `f5b6dc01cec57d3bf29c356a41af05ea6df2d37810c1019878cb3479e3229aaf`.
- Single unsigned clean installer EXE: 250093699 bytes, SHA-256
  `d3d07db8479b8ffcb458e3ed600499331c76259d1519578f9a9107157b3e773f`.
- Original installer, portable and receipts preserved in
  https://github.com/dietrichailabs-oss/Global-News-Pulse/actions/runs/46075810681/artifacts/15234589445
  through 2026-12-27 22:18:37 UTC.
- Independent QA: https://github.com/dietrichailabs-oss/Global-News-Pulse/pull/183#issuecomment-7228110697
  and https://github.com/dietrichailabs-oss/Global-News-Pulse/pull/183#issuecomment-7229946257.
- Never substitute the separate provider demonstration installer, a new CI
  rebuild, or a third-party executable. Do not sign the portable payload or
  bundled third-party binaries under this authorization.

## Owner-controlled signing on physical Windows

Use the owner's authorized local Windows code-signing certificate with its
private key in the current user's certificate store, and a locally installed
Microsoft Windows SDK SignTool. No remote signing service, GitHub secret, PFX
upload, private key export, or trust-store modification is authorized. If a
suitable existing certificate is unavailable, report that and obtain the
owner's local certificate selection/creation; never silently select another
identity or generate a CI key. Do not add the certificate to trusted roots
merely to obtain a passing verification result.

1. Download the exact clean artifact, verify the outer ZIP hash, and extract
   its sole EXE into a new local work directory. Preserve the original ZIP and
   original unsigned EXE read-only by procedure; make a separate signing copy.
2. List current-user code-signing certificates and have the owner select the
   intended certificate by full thumbprint. Confirm its subject, validity,
   code-signing EKU (1.3.6.1.5.5.7.3.3), and accessible private key. Keep the
   private key local.
3. Use the following PowerShell sequence in a local owner-controlled session.
   Replace the three path/thumbprint placeholders with the actual approved
   values. This signs only the copy; it does not execute the installer.

```powershell
$ErrorActionPreference = 'Stop'
$original = 'C:\OWNER-STAGING\EXACT-CLEAN-INSTALLER.exe'
$signed = 'C:\OWNER-STAGING\GlobalPulse-0.1.1-E2-selfsigned-setup.exe'
$signTool = 'C:\PATH-TO-APPROVED-WINDOWS-SDK\signtool.exe'
$thumb = 'OWNER-SELECTED-FULL-CERTIFICATE-THUMBPRINT'
$expected = 'd3d07db8479b8ffcb458e3ed600499331c76259d1519578f9a9107157b3e773f'
if ((Get-Item -LiteralPath $original).Length -ne 250093699 -or
    (Get-FileHash -LiteralPath $original -Algorithm SHA256).Hash -ne $expected) {
    throw 'Wrong unsigned input. Stop.'
}
if ((Get-AuthenticodeSignature -LiteralPath $original).Status -ne 'NotSigned') {
    throw 'Unsigned baseline signature state unexpected. Stop.'
}
if (Test-Path -LiteralPath $signed) { throw 'Output already exists. Stop.' }
if (-not (Test-Path -LiteralPath $signTool -PathType Leaf)) {
    throw 'Approved SDK SignTool not found. Stop.'
}
$thumb = ($thumb -replace '\s','').ToUpperInvariant()
if ($thumb -notmatch '^[0-9A-F]{40}$') { throw 'Invalid certificate thumbprint.' }
$cert = Get-Item -LiteralPath "Cert:\CurrentUser\My\$thumb"
$eku = @($cert.EnhancedKeyUsageList | ForEach-Object { $_.ObjectId.Value })
if (-not $cert.HasPrivateKey -or $cert.NotBefore -gt (Get-Date) -or
    $cert.NotAfter -le (Get-Date) -or $eku -notcontains '1.3.6.1.5.5.7.3.3') {
    throw 'Certificate not eligible. Stop.'
}
$cert | Select-Object Subject, Thumbprint, NotBefore, NotAfter
Copy-Item -LiteralPath $original -Destination $signed
& $signTool sign /fd SHA256 /s My /sha1 $thumb /v $signed
if ($LASTEXITCODE -ne 0) { throw 'Signing failed. Hold output.' }
$sig = Get-AuthenticodeSignature -LiteralPath $signed
if (-not $sig.SignerCertificate -or $sig.SignerCertificate.Thumbprint -ne $thumb) {
    throw 'Unexpected signer. Hold output.'
}
# A self-signed certificate may be untrusted by the default Windows policy.
# Record the actual status; never convert an untrusted result into a trust PASS.
$sig | Format-List Status, StatusMessage, SignatureType, SignerCertificate
& $signTool verify /pa /v $signed
$verifyExit = $LASTEXITCODE
Write-Host "SIGNTOOL_VERIFY_EXIT=$verifyExit"
Get-Item -LiteralPath $signed | Select-Object Name, Length
Get-FileHash -LiteralPath $signed -Algorithm SHA256
if ((Get-FileHash -LiteralPath $original -Algorithm SHA256).Hash -ne $expected) {
    throw 'Unsigned baseline changed. Stop.'
}
```

No third-party timestamp service is contacted by this sequence. Any later
authorized timestamping changes the signed file identity and must be recorded
and independently verified. The certificate's public portion may be retained
as evidence; do not disclose/export its private key or an unneeded PFX. A
signature result such as NotTrusted is not proof of corrupted content, but it
also is not proof of successful default trust. A failed signing command, wrong
signer, HashMismatch, or unexamined verification failure is a HOLD, not a
reason to bypass Windows security.

## Independent verification of the exact signed installer

Return the unsigned and signed lengths/SHA-256, public certificate subject,
thumbprint, validity, EKU, signature and chain-verification output, and actual
verification exit code. Preserve the unsigned baseline. QA must verify the
signature's cryptographic integrity independently of trust-chain acceptance,
compare the PE files and demonstrate that differences are confined to
Authenticode certificate-table insertion, permitted alignment, certificate
directory and PE checksum updates. Do not infer payload equality merely from
the signer identity. Verify installed runtime contents against the original
3360-file manifest and run affected standard-user offline lifecycle smoke
on the exact signed copy on the physical Windows test machine. Record actual
installation/launch/exit and signature trust result without bypassing OS
protections. Any unexpected content change is a STOP. No full product rebuild
or speculative optimization is requested.

## Publication materials — still held

- Include the full MIT copyright and permission notice in distribution copies
  of the original application code and associated documentation. The frozen
  unsigned binary was built before application-license selection. Supply the
  actual license with the distribution and review how it is delivered to
  installed/portable users. If embedding the notice requires changed installer
  payload, stage that change separately and independently validate it before
  signing/publication; do not claim the old package already includes it.
- Keep all applicable third-party notices and separate library replacement
  instructions. MIT does not grant rights to publisher material, Qt, the
  Microsoft SDK, or other dependencies.
- Prepare maintained, equivalent no-charge access under distributor control
  alongside binary downloads to the three exact corresponding-source
  archives. The staged artifacts below are held verification evidence, not a
  permanent public source offer:

| Archive | Bytes | SHA-256 | Held staging ID |
|---|---:|---|---:|
| Qt 6.12.0 core | 604643023 | a72e89c33726d742e67edf494abf7b625eaffc756673221c9823322ecd1a32d1 | 15236645168 |
| PySide 6.12.0 | 23393479 | 15b25c9e06f3acb8930c318192f3c20aee162f4b8d01bf4b4c60193c924cd847 | 15235714736 |
| WebEngine/PDF 6.140.0-rc | 580351144 | 61257967afd9803a1db6403e86ea25c4efff8fad479bda365a9d81bfd709f621 | 15235594840 |

Source staging/readback: https://github.com/dietrichailabs-oss/Global-News-Pulse/actions/runs/46079156004.
Use the exact archive identities in
[the Qt compliance record](../packaging/licenses/QT-6.12.0-OPEN-SOURCE-COMPLIANCE.json)
and [source/replacement guidance](../packaging/licenses/qt-webengine-pdf/SOURCE-AND-REPLACEMENT.md);
include applicable source, modifications, notices and build/replacement
instructions as required. Verify actual published access and hashes at
authorized release; record maintenance/retention ownership.
- Record provider approvals at their actual scope/evidence tier without
  marketing claims of endorsement or personal conversation details.
- Complete Security runtime/SBOM/SDK and applicable publisher/media scope
  disposition, physical test identity/scope, independent signing/installer
  QA, and owner final public release decision.
- Use a draft-only integration path; do not merge experimental PR #183.
  Keep exact tested PR #184 frozen until an explicitly reviewed release plan
  reconciles the documentation descendant, binary provenance, and licensing.
  No tag, public download, release, signing or website publication is effected
  by this guide.
