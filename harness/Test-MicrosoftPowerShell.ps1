# SPDX-License-Identifier: Apache-2.0
# Candidate source qualification only. Run in an isolated, network-disabled
# process with previously integrity-reviewed exact module packages.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][version]$PowerShellVersion,
    [Parameter(Mandatory)][version]$PesterVersion,
    [Parameter(Mandatory)][version]$AnalyzerVersion,
    [Parameter(Mandatory)][version]$PnPVersion
)

$ErrorActionPreference = 'Stop'
if ($PSVersionTable.PSVersion.ToString() -ne $PowerShellVersion.ToString()) {
    throw 'The selected PowerShell runtime is not the reviewed version.'
}

function Import-ReviewedModule {
    param([string]$Name, [version]$Version)
    $available = @(Get-Module -ListAvailable -Name $Name | Where-Object Version -eq $Version)
    if ($available.Count -ne 1 -or @(Get-Module -Name $Name).Count -ne 0) {
        throw "Expected one exact installed candidate and no loaded copy: $Name"
    }
    Import-Module -Name $available[0].Path -Scope Global -ErrorAction Stop
    $loaded = @(Get-Module -Name $Name)
    if ($loaded.Count -ne 1 -or $loaded[0].Version -ne $Version -or
        $loaded[0].ModuleBase -ne $available[0].ModuleBase) {
        throw "Unexpected loaded candidate: $Name"
    }
}

Import-ReviewedModule -Name Pester -Version $PesterVersion
Import-ReviewedModule -Name PSScriptAnalyzer -Version $AnalyzerVersion
Import-ReviewedModule -Name PnP.PowerShell -Version $PnPVersion

function Invoke-LocalCandidateTests {
    param([string]$Path)
    $configuration = Pester\New-PesterConfiguration
    $configuration.Run.Path = @($Path)
    $configuration.Run.PassThru = $true
    $configuration.Run.Exit = $false
    $configuration.Run.Throw = $false
    $configuration.Output.Verbosity = 'None'
    Pester\Invoke-Pester -Configuration $configuration
}

# A deliberate synthetic failed assertion must be counted as a failure.
$temp = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $temp -ErrorAction Stop | Out-Null
$qualificationFailed = $false
try {
    $negative = Join-Path $temp 'Negative.Tests.ps1'
    Set-Content -LiteralPath $negative -Value "Describe 'negative control' { It 'fails' { 1 | Should -Be 2 } }"
    $control = Invoke-LocalCandidateTests -Path $negative
    if ($control.TotalCount -ne 1 -or $control.FailedCount -ne 1 -or $control.Result -ne 'Failed') {
        throw 'Pester failed to detect the negative control.'
    }
}
catch {
    $qualificationFailed = $true
    throw
}
finally {
    try {
        Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction Stop
    }
    catch {
        if (-not $qualificationFailed) { throw }
        Write-Warning -Message 'Could not remove the synthetic Pester control.' -WarningAction Continue
    }
}

$result = Invoke-LocalCandidateTests -Path (Join-Path $PSScriptRoot 'tests/MicrosoftPowerShell.Tests.ps1')
[pscustomobject]@{
    PowerShell = $PSVersionTable.PSVersion.ToString()
    Pester = $PesterVersion.ToString()
    PSScriptAnalyzer = $AnalyzerVersion.ToString()
    PnP = $PnPVersion.ToString()
    ExpectedTests = 6
    Total = $result.TotalCount
    Passed = $result.PassedCount
    Failed = $result.FailedCount
    Skipped = $result.SkippedCount
    FailedTests = @($result.Tests | Where-Object Result -eq 'Failed' | ForEach-Object Name)
    NativeOperationsExecuted = $false
} | ConvertTo-Json -Depth 4
if ($result.TotalCount -ne 6 -or $result.PassedCount -ne 6 -or
    $result.FailedCount -ne 0 -or $result.SkippedCount -ne 0 -or $result.Result -ne 'Passed') {
    throw 'Offline source candidate did not pass in full.'
}
exit 0
