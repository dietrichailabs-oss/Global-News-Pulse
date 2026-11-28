# Final launch staging — 0.1.1 / E2 (HELD)

Owner direction: continue final acceptance, not another development cycle.
This is an operator-only staging runbook; it does not publish, sign, rebuild,
change trust policy, or supersede the independent QA verdict.

## Fixed release identity

- Runtime source: `d4ff8fb70b1dc8ae41b14f23ad519ca04450679a`.
- Signed EXE: 250095968 bytes, SHA256
  `93f04537f570e95af1d265e21165ca018844178deba4070352aec3e4393730ed`.
- Corrected held two-file ZIP: 249427400 bytes, SHA256
  `7934833da53c8772162612b76b79c6be676a726e1360f2b708f3db8f10f6f273`.
- [Signed-byte/payload QA](https://github.com/dietrichailabs-oss/Global-News-Pulse/pull/183#issuecomment-7241332815).
- [Acceptance procedure QA](https://github.com/dietrichailabs-oss/Global-News-Pulse/pull/183#issuecomment-7241489590).
- Frozen integration PR #184; NEVER merge experimental PR #183.
- Physical operator: [FINAL_SIGNED_ACCEPTANCE.md](FINAL_SIGNED_ACCEPTANCE.md).
  Use the QA-delivered corrected ZIP already supplied to the owner. Do not
  request a fresh signature or substitute the unsigned/demo package.

## A. Preserve actual source archives now, independent of the installer test

All three artifacts in Ubuntu source-offer staging run 46079156004 were checked as available on
2026-11-28; the original Actions staging links expire December 27, 2026.
Download these exact, already verified source archives to a durable
owner-controlled release custody directory. The following is a local
PowerShell operator sequence, requiring an already authenticated GitHub CLI
with access to the repository, not a CI rebuild. A new staging directory
is mandatory. Approximately 2.5 GB free space is needed for the source
artifact extractions and separate final copies alone.

```powershell
$ErrorActionPreference = 'Stop'
$repo = 'dietrichailabs-oss/Global-News-Pulse'
$run = '46079156004'
$source = 'd4ff8fb70b1dc8ae41b14f23ad519ca04450679a'
$root = Join-Path $HOME 'GlobalPulse-0.1.1-source-custody'
if (Test-Path -LiteralPath $root) { throw 'Choose a new custody path; do not overwrite.' }
gh auth status
if ($LASTEXITCODE -ne 0) { throw 'GitHub CLI authentication required.' }
$null = New-Item -ItemType Directory -Path $root
$raw = Join-Path $root 'exact-source-assets'
$null = New-Item -ItemType Directory -Path $raw
$items = @(
  @{ Key='qt-core'; Id=15236645168; Name='qt-everywhere-src-6.12.0.zip'; Bytes=604643023; SHA='a72e89c33726d742e67edf494abf7b625eaffc756673221c9823322ecd1a32d1' },
  @{ Key='pyside'; Id=15235714736; Name='pyside-setup-everywhere-src-6.12.0.zip'; Bytes=23393479; SHA='15b25c9e06f3acb8930c318192f3c20aee162f4b8d01bf4b4c60193c924cd847' },
  @{ Key='webengine-pdf'; Id=15235594840; Name='qtwebengine-everywhere-src-6.140.0-rc.tar.xz'; Bytes=580351144; SHA='61257967afd9803a1db6403e86ea25c4efff8fad479bda365a9d81bfd709f621' }
)
$verified = @()
foreach ($item in $items) {
    $dir = Join-Path $root $item.Key
    $artifact = "GlobalPulse-R20-HELD-SOURCE-$($item.Key)-$source"
    gh run download $run --repo $repo --name $artifact --dir $dir
    if ($LASTEXITCODE -ne 0) { throw "Source download failed: $artifact" }
    $matches = @(Get-ChildItem -LiteralPath $dir -File -Recurse -Filter $item.Name)
    if ($matches.Count -ne 1) { throw "Expected one exact archive: $($item.Name)" }
    $file = $matches[0]
    if ($file.Name -cne $item.Name -or $file.Length -ne $item.Bytes -or
        (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash -ne $item.SHA) {
        throw "Source archive identity mismatch: $($item.Name)"
    }
    $target = Join-Path $raw $item.Name
    if (Test-Path -LiteralPath $target) { throw 'Refusing overwrite.' }
    Copy-Item -LiteralPath $file.FullName -Destination $target
    if ((Get-Item -LiteralPath $target).Length -ne $item.Bytes -or
        (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $item.SHA) {
        throw "Custody copy mismatch: $($item.Name)"
    }
    $verified += [pscustomobject]@{
        ArtifactId=$item.Id; Filename=$item.Name; Bytes=$item.Bytes; SHA256=$item.SHA
    }
}
$receipt = Join-Path $root 'SOURCE-CUSTODY-RECEIPT.json'
[pscustomobject]@{
    SourceCommit=$source; WorkflowRun=$run; VerifiedAtUtc=[DateTime]::UtcNow.ToString('o')
    PublicAvailabilityVerified=$false; Archives=$verified
} | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $receipt -Encoding UTF8
$verified | Format-Table -AutoSize
Write-Host "Verified local source custody: $receipt"
```

Keep the actual three raw archives, the receipt and the relevant component
notices/source and replacement guidance with the release archive. A local
copy is custody only, not public corresponding-source availability. Do
not put these 1.2 GB of archives inside the installer ZIP or in Git history.
Keep the exact original Windows receipts in durable custody as well; the
November 30 originals are also preserved in custody artifact 15234589445
until December 27. Use the exact receipt hash and installed manifest
documented in FINAL_SIGNED_ACCEPTANCE.md.

## B. Final gate outputs, in parallel

- Physical operator/local Codex: exact signed ZIP preflight, standard-user
  setup and actual trust status, original 3360-file installed manifest,
  launch/brief/collection/tray/exit results and actual consented media scope.
  If Windows blocks execution, record the block; no protection bypass.
- Pulse QA: review actual physical result and the final README/ZIP if
  changed. Prior signature, payload, regression and offline lifecycle
  passes stand; do not reopen them without changed relevant evidence.
- Security: give an exact candidate runtime/SBOM/SDK and self-signed
  distribution disposition with any concrete unresolved findings.
- Compliance: record the six owner-reported publisher permissions only
  at their actual demonstrated-use scope; resolve any remaining concrete
  use/media/cache/export or notices/source-offer blockers. MIT is already
  selected. Do not repeat outreach or treat owner-reported approvals as
  broader independent verification.

Record each role's response as a new top-level comment on PR #183.
Do not turn local or historical evidence into a public-distribution PASS.

## C. Authorized publication sequence (not yet authorized by this document)

After explicit final gate clearance and owner authorization, stage the
three source assets separately on a durable distributor-controlled public
download route, with applicable notices and source/build/replacement
instructions. Do not rely on Actions artifact links for long-term access.
Verify each actual public URL from an unauthenticated session and compare
full download size and SHA256 to the pins in section A. Record real URLs,
date, verification results, and maintenance/retention ownership.

If the held README still describes source hosting as pending, prepare a
README-only successor using the actual public source URLs and accurate
publication state; preserve full MIT text, notices, installation/usage,
self-signed/untrusted-root limitation, no trusted timestamp, and unchanged
EXE SHA. Independently verify the EXE is unchanged; obtain a new ZIP and
README hash and scoped QA for the final two-root-file archive. Do not
re-sign, recompile or claim the old held ZIP hash applies to modified bytes.
Reconcile the license documentation descendant and frozen binary
provenance without merging PR #183.

Release notes (draft): Global Pulse 0.1.1 / E2 is a free Windows x64
workstation for source-linked public news/event monitoring, map and feed
views, saved situations, alerts and Daily/Weekly intelligence briefs,
including navigable report previews and exports. Radio and curated WebSDR,
still imagery and optional live cameras are subject to provider availability;
YouTube and KiwiSDR are not included. The installer is self-signed and not
trusted by default Windows policy; no claim of commercial certificate,
trusted timestamp, universal responsiveness or provider endorsement.
The application is informational, not an emergency warning service.
Original authorized application code is MIT; third-party terms apply.

The binary release contains exactly one installer ZIP with setup EXE and
README.txt only. Publish its actual final SHA256 and source provenance.
Separate source archive assets are not part of the installer download.
After final approval and release, independently confirm public asset
download hashes before adding or updating the Dietrich AI Labs website link.

No public binary, release tag, merge, source upload, physical execution or
new test result is claimed by this runbook. It adds only release-operation
instructions; no application changes.
