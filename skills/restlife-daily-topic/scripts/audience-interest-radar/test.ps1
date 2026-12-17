param(
    [string]$Python = 'python'
)

$ErrorActionPreference = 'Stop'
$projectRoot = $PSScriptRoot
$previousPythonPath = $env:PYTHONPATH
$previousPath = $env:PATH
$previousPycachePrefix = $env:PYTHONPYCACHEPREFIX
$testPycacheRoot = Join-Path ([IO.Path]::GetTempPath()) ("audience-radar-pycache-" + [guid]::NewGuid().ToString('N'))
$exitCode = 1

function Invoke-Checked {
    param(
        [scriptblock]$Command,
        [string]$Label
    )
    & $Command
    if ($LASTEXITCODE -ne 0) {
        throw "$Label failed with exit code $LASTEXITCODE."
    }
}

try {
    $pythonCommand = Get-Command $Python -ErrorAction Stop
    $pythonExecutable = $pythonCommand.Source
    $pythonDirectory = Split-Path -Parent $pythonExecutable
    $env:PATH = "$pythonDirectory;$previousPath"
    $env:PYTHONPATH = Join-Path $projectRoot 'src'
    $env:PYTHONPYCACHEPREFIX = $testPycacheRoot

    Invoke-Checked -Label 'Python compileall' -Command {
        & $pythonExecutable -m compileall -q (Join-Path $projectRoot 'src') (Join-Path $projectRoot 'tests')
    }
    Invoke-Checked -Label 'Python unit tests' -Command {
        & $pythonExecutable -m unittest discover -s (Join-Path $projectRoot 'tests') -v
    }
    Invoke-Checked -Label 'PowerShell wrapper tests' -Command {
        & pwsh -NoProfile -ExecutionPolicy Bypass -File (Join-Path $projectRoot 'tests\test_run_ps1_local_key.ps1')
    }
    Invoke-Checked -Label 'Configuration validation' -Command {
        & (Join-Path $projectRoot 'run.ps1') -ValidateConfig
    }

    Write-Output 'audience-interest-radar offline acceptance: PASS'
    $exitCode = 0
}
catch {
    Write-Error $_
}
finally {
    $env:PYTHONPATH = $previousPythonPath
    $env:PATH = $previousPath
    $env:PYTHONPYCACHEPREFIX = $previousPycachePrefix
    if (Test-Path -LiteralPath $testPycacheRoot) {
        $resolvedCache = [IO.Path]::GetFullPath($testPycacheRoot)
        $resolvedTemp = [IO.Path]::GetFullPath([IO.Path]::GetTempPath())
        if (-not $resolvedCache.StartsWith($resolvedTemp, [StringComparison]::OrdinalIgnoreCase)) {
            throw "Refusing to remove test cache outside the temp directory: $resolvedCache"
        }
        Remove-Item -LiteralPath $resolvedCache -Recurse -Force
    }
}

exit $exitCode
