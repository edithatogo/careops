# Solution Export Process

Use this process to compare an authorised unmanaged Decisions Workspace export from the Queensland Health development environment with the checked-in source.

## Prerequisites

- Authenticated Queensland Health PAC session and a private `POWER_PLATFORM_ENVIRONMENT_URL` binding
- `pac` CLI available on PATH
- A private directory for the native export and its unpacked files

## Export Steps

### 1. Confirm the Active Environment

```powershell
pac auth list
pac env who --environment $env:POWER_PLATFORM_ENVIRONMENT_URL
```

Verify the returned account and environment against the private profile. Export only after Decisions Workspace is present in that environment.

### 2. Export the Unmanaged Solution

```powershell
$exportDir = Join-Path ([IO.Path]::GetTempPath()) ('decisions-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $exportDir | Out-Null
pac solution export `
  --environment $env:POWER_PLATFORM_ENVIRONMENT_URL `
  --name DecisionsWorkspace `
  --path (Join-Path $exportDir 'DecisionsWorkspace_raw.zip') `
  --managed false
```

The `--managed false` flag ensures the export is unmanaged. Do not use `--managed` or omit the flag for the source-controllable export.

### 3. Unpack the Exported Zip

```powershell
pac solution unpack `
  --zipfile (Join-Path $exportDir 'DecisionsWorkspace_raw.zip') `
  --folder (Join-Path $exportDir 'unpacked') `
  --packagetype Unmanaged
```

Compare the unpacked files with `powerplatform/solutions/DecisionsWorkspace/`. Preserve authored changes and carry over only the reviewed source changes.

### 4. Keep the Raw Export Private

Retain the native ZIP and comparison in the private work area. The export can include environment-specific bindings.

### 5. Validate the Unpacked Source

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\Test-SolutionBootstrap.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\Test-AlmLayout.ps1
```

### 6. Pack a Round-Trip Check

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\New-ReleaseArtifact.ps1 -Unmanaged -DryRun
```

Inspect the repacked manifest and each changed component. Confirm that the site map points to the packaged Quick Start HTML resource before committing.

### 7. Commit

```powershell
git add powerplatform/solutions/DecisionsWorkspace/
git commit -m "Reconcile Decisions Workspace solution source"
```

## When to Re-Export

Re-export and unpack whenever:

- A maker changes the app in the approved development environment
- Connection references or environment variables change in the live environment
- New tables, columns, or choices are added via the maker portal
- Before creating a managed release build

## When NOT to Re-Export

Do not re-export when:

- Only repo-local changes were made (scripts, docs, test files)
- The change is exclusively in the settings files (`powerplatform/settings/`)
- The change is exclusively in seed data (`powerplatform/src/seed/`)
- The change is exclusively in test artifacts (`tests/`)

Those items should be versioned through the repo directly and applied via settings import or seed import after solution import.

## Current Baseline

- Solution name: `DecisionsWorkspace`
- Display name: `CareOps Decisions`
- Version: `1.0.0.0` (baseline import on 2026-05-03)
- Publisher: `DecisionsWorkspacePublisher` (prefix `dft`)
- Source: `powerplatform/solutions/DecisionsWorkspace/`
- The initial source is retained in Git history. Qualify import and publication independently in the approved environment.
