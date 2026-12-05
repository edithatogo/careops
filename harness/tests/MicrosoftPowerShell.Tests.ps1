# SPDX-License-Identifier: Apache-2.0
# Never dot-source or invoke the inspected application scripts.
Describe 'Microsoft ALM offline PowerShell qualification' {
    BeforeAll {
        $root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
        $paths = @(
            'careops-approve/scripts/Invoke-Pac.ps1',
            'careops-approve/scripts/Test-SharePointContracts.ps1',
            'modules/careops-rims/scripts/Deploy-SharePointList.ps1',
            'modules/careops-rims/scripts/Import-SharePointSeed.ps1',
            'modules/careops-workforce-app/sharepoint/provision-lists.ps1',
            'modules/careops-finance/scripts/Invoke-Validation.ps1',
            'modules/careops-costing/powerplatform/scripts/Test-PacPackagingCommand.ps1'
        )
    }

    It 'parses all seven maintained source scripts' {
        $root | Should -Not -BeNullOrEmpty
        @($paths).Count | Should -Be 7
        foreach ($relative in $paths) {
            $file = Join-Path $root $relative
            Test-Path -LiteralPath $file -PathType Leaf | Should -BeTrue
            $tokens = $null
            $parseErrors = $null
            [void][System.Management.Automation.Language.Parser]::ParseFile($file, [ref]$tokens, [ref]$parseErrors)
            @($parseErrors).Count | Should -Be 0 -Because $relative
        }
    }

    It 'rejects malformed PowerShell' {
        $tokens = $null
        $parseErrors = $null
        [void][System.Management.Automation.Language.Parser]::ParseInput('function Broken {', [ref]$tokens, [ref]$parseErrors)
        @($parseErrors).Count | Should -BeGreaterThan 0
    }

    It 'detects an analyzer violation in synthetic source' {
        $findings = @(PSScriptAnalyzer\Invoke-ScriptAnalyzer -ScriptDefinition "Write-Host 'fictional'" -IncludeRule PSAvoidUsingWriteHost -ErrorAction Stop)
        @($findings | Where-Object RuleName -eq 'PSAvoidUsingWriteHost').Count | Should -BeGreaterThan 0
    }

    It 'accepts the matching analyzer positive control' {
        @(PSScriptAnalyzer\Invoke-ScriptAnalyzer -ScriptDefinition "Write-Output 'fictional'" -IncludeRule PSAvoidUsingWriteHost -ErrorAction Stop).Count | Should -Be 0
    }

    It 'requires every statically named PnP cmdlet used in the selected source' {
        $root | Should -Not -BeNullOrEmpty
        @($paths).Count | Should -Be 7
        $available = @(Get-Command -Module PnP.PowerShell -CommandType Cmdlet,Function,Alias | ForEach-Object Name)
        $required = @(foreach ($relative in $paths) {
            $tokens = $null
            $parseErrors = $null
            $ast = [System.Management.Automation.Language.Parser]::ParseFile((Join-Path $root $relative), [ref]$tokens, [ref]$parseErrors)
            @($parseErrors).Count | Should -Be 0
            $ast.FindAll({
                param($node)
                $node -is [System.Management.Automation.Language.CommandAst]
            }, $true) | ForEach-Object {
                $name = $_.GetCommandName()
                if ($name -match '^[A-Za-z]+-PnP[A-Za-z0-9]+$') { $name }
            }
        }) | Sort-Object -Unique
        @($required).Count | Should -BeGreaterThan 0
        $missing = @($required | Where-Object { $_ -notin $available })
        $missing.Count | Should -Be 0 -Because ('missing module commands: ' + ($missing -join ', '))
    }

    It 'reports unsuppressed and suppressed analyzer findings in maintained source' {
        $root | Should -Not -BeNullOrEmpty
        @($paths).Count | Should -Be 7
        $findings = @(foreach ($relative in $paths) {
            PSScriptAnalyzer\Invoke-ScriptAnalyzer -ScriptDefinition (Get-Content -Raw -LiteralPath (Join-Path $root $relative)) -IncludeSuppressed -ErrorAction Stop
        })
        $findings.Count | Should -Be 0 -Because ('review rule results: ' + (($findings.RuleName | Sort-Object -Unique) -join ', '))
    }
}
