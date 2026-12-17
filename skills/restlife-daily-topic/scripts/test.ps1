param([string]$Python = 'python')

$ErrorActionPreference = 'Stop'
$skillRoot = Split-Path -Parent $PSScriptRoot
$previousPythonPath = $env:PYTHONPATH
$previousPycachePrefix = $env:PYTHONPYCACHEPREFIX
$temporaryRoot = Join-Path ([IO.Path]::GetTempPath()) ("restlife-skill-test-" + [guid]::NewGuid().ToString('N'))
$pycacheRoot = Join-Path $temporaryRoot 'pycache'
$exitCode = 1

function Invoke-Checked {
    param([scriptblock]$Command, [string]$Label)
    & $Command
    if ($LASTEXITCODE -ne 0) {
        throw "$Label failed with exit code $LASTEXITCODE."
    }
}

try {
    New-Item -ItemType Directory -Path $temporaryRoot | Out-Null
    $env:PYTHONPYCACHEPREFIX = $pycacheRoot
    $loaderRoot = Join-Path $PSScriptRoot 'knowledge-loader'
    $env:PYTHONPATH = $loaderRoot

    Invoke-Checked -Label 'Knowledge loader compileall' -Command {
        & $Python -m compileall -q $loaderRoot
    }
    Invoke-Checked -Label 'Knowledge loader tests' -Command {
        & $Python -m unittest discover -s (Join-Path $loaderRoot 'tests') -v
    }
    Invoke-Checked -Label 'Bundled radar offline acceptance' -Command {
        & (Join-Path $PSScriptRoot 'audience-interest-radar\test.ps1') -Python $Python
    }

    $installTarget = Join-Path $temporaryRoot 'active\restlife-daily-topic'
    Invoke-Checked -Label 'Complete Skill install and tree verification' -Command {
        & (Join-Path $PSScriptRoot 'install.ps1') -SourceRoot $skillRoot -TargetRoot $installTarget
    }
    if (-not (Test-Path -LiteralPath (Join-Path $installTarget 'scripts\knowledge-loader\run.ps1'))) {
        throw 'Installed test Skill is incomplete.'
    }

    Write-Output 'restlife-daily-topic unified offline acceptance: PASS'
    $exitCode = 0
}
catch {
    Write-Error $_
}
finally {
    $env:PYTHONPATH = $previousPythonPath
    $env:PYTHONPYCACHEPREFIX = $previousPycachePrefix
    if (Test-Path -LiteralPath $temporaryRoot) {
        $resolved = [IO.Path]::GetFullPath($temporaryRoot)
        $temp = [IO.Path]::GetFullPath([IO.Path]::GetTempPath())
        if (-not $resolved.StartsWith($temp, [StringComparison]::OrdinalIgnoreCase)) {
            throw "Refusing to remove test directory outside temp: $resolved"
        }
        Remove-Item -LiteralPath $resolved -Recurse -Force
    }
}

exit $exitCode
