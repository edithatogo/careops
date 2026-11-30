[CmdletBinding()]
param([string]$PolicyPath)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if (-not $PolicyPath) { $PolicyPath = Join-Path $PSScriptRoot 'policy.json' }
$policyPathResolved = (Resolve-Path -LiteralPath $PolicyPath).Path
$policy = Get-Content -Raw -LiteralPath $policyPathResolved | ConvertFrom-Json -AsHashtable

foreach ($path in $policy.required) {
    if (-not (Test-Path -LiteralPath (Join-Path $root $path) -PathType Leaf)) {
        throw "Harness required file is missing: $path"
    }
}

$files = @(git -C $root ls-files --cached --others --exclude-standard)
if ($LASTEXITCODE -ne 0) { throw 'Unable to enumerate publication-boundary files.' }
$normalized = $files | ForEach-Object { $_ -replace '\\', '/' }
foreach ($prefix in $policy.forbiddenTrackedPrefixes) {
    if ($normalized | Where-Object { $_ -like "$prefix*" }) {
        throw "Forbidden publication path detected: $prefix"
    }
}

$secretPatterns = [ordered]@{
    'github-token' = 'gh[pousr]_[A-Za-z0-9]{20,}'
    'credential-assignment' = '(?i)(client[_ -]?secret|access[_ -]?token|refresh[_ -]?token)[ \t]*[:=][ \t]*[^<$\{\s][^\r\n]*'
    'password-assignment' = '(?i)password[ \t]*[:=][ \t]*[^<$\{\s][^\r\n]*'
}
$reviewedFindings = $policy.reviewedSecretFindings ?? @{}
foreach ($file in $files) {
    $full = Join-Path $root $file
    if (-not (Test-Path -LiteralPath $full -PathType Leaf)) { continue }
    $content = Get-Content -Raw -LiteralPath $full
    if ($null -eq $content) { continue }
    $review = $reviewedFindings[$file]
    $contentHash = $null
    foreach ($rule in $secretPatterns.GetEnumerator()) {
        foreach ($hit in [regex]::Matches($content, $rule.Value, 'IgnoreCase')) {
            if ($review -and -not $contentHash) {
                $bytes = [Text.Encoding]::UTF8.GetBytes($content)
                $contentHash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes)).ToLowerInvariant()
            }
            # Match against the text actually scanned, with UTF-16 offsets from .NET.
            $span = '{0}:{1}:{2}' -f $rule.Key, $hit.Index, $hit.Length
            if ($review -isnot [Collections.IDictionary] -or
                $review.contentSha256 -isnot [string] -or
                $review.contentSha256 -cne $contentHash -or
                $review.spans -cnotcontains $span) {
                throw "Potential secret detected in publication-boundary file: $file"
            }
        }
    }
}

foreach ($workflow in $policy.workflowFiles) {
    $path = Join-Path $root $workflow
    $content = Get-Content -Raw -LiteralPath $path
    if ($content -notmatch '(?m)^permissions:') { throw "Workflow lacks explicit permissions: $workflow" }
    if (-not $policy.allowContentsWrite -and $content -match 'contents:\s*write') {
        throw "Workflow requests contents: write under fail-closed harness policy: $workflow"
    }
}

Write-Output "Harness passed: $($policy.name)"
