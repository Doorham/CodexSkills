$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
$sourceRunScript = Join-Path $projectRoot 'run.ps1'
$testRoot = Join-Path ([IO.Path]::GetTempPath()) ("audience-radar-run-test-" + [guid]::NewGuid().ToString('N'))
$previousPath = $env:PATH
$previousApiKeyExists = Test-Path Env:YOUTUBE_API_KEY
$previousApiKey = $env:YOUTUBE_API_KEY
$previousLocalAppDataExists = Test-Path Env:LOCALAPPDATA
$previousLocalAppData = $env:LOCALAPPDATA

function Assert-Contains {
    param(
        [string]$Actual,
        [string]$Expected,
        [string]$CaseName
    )
    if (-not $Actual.Contains($Expected)) {
        throw "$CaseName failed: expected marker '$Expected'."
    }
}

function Assert-NotContains {
    param(
        [string]$Actual,
        [string]$Unexpected,
        [string]$CaseName
    )
    if ($Actual.Contains($Unexpected)) {
        throw "$CaseName failed: unexpected marker '$Unexpected'."
    }
}

function Invoke-TestRun {
    param([string[]]$Arguments = @())
    $output = & pwsh -NoProfile -ExecutionPolicy Bypass -File (Join-Path $testRoot 'run.ps1') @Arguments 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "run.ps1 exited with $LASTEXITCODE during offline wrapper test."
    }
    return ($output -join "`n")
}

try {
    New-Item -ItemType Directory -Path $testRoot | Out-Null
    Copy-Item -LiteralPath $sourceRunScript -Destination (Join-Path $testRoot 'run.ps1')
    New-Item -ItemType Directory -Path (Join-Path $testRoot 'src') | Out-Null
    Set-Content -LiteralPath (Join-Path $testRoot 'config.example.json') -Value '{}' -Encoding utf8NoBOM
    $env:LOCALAPPDATA = Join-Path $testRoot 'localappdata'
    $localRuntimeRoot = Join-Path $env:LOCALAPPDATA 'RestLife\audience-interest-radar'
    New-Item -ItemType Directory -Path $localRuntimeRoot -Force | Out-Null
    $localKeyPath = Join-Path $localRuntimeRoot 'api-key.local.txt'
    Set-Content -LiteralPath $localKeyPath -Value 'local-file-sentinel' -Encoding utf8NoBOM

    $fakePython = @'
@echo off
if "%YOUTUBE_API_KEY%"=="environment-sentinel" (
  echo KEY_SOURCE=environment
) else if "%YOUTUBE_API_KEY%"=="local-file-sentinel" (
  echo KEY_SOURCE=local-file
) else if "%YOUTUBE_API_KEY%"=="" (
  echo KEY_SOURCE=missing
) else (
  echo KEY_SOURCE=unexpected
)
echo ARGS=%*
exit /b 0
'@
    Set-Content -LiteralPath (Join-Path $testRoot 'python.cmd') -Value $fakePython -Encoding ascii
    $env:PATH = "$testRoot;$previousPath"

    $env:YOUTUBE_API_KEY = 'environment-sentinel'
    $defaultOutput = Invoke-TestRun
    Assert-Contains $defaultOutput 'KEY_SOURCE=environment' 'environment precedence'
    Assert-Contains $defaultOutput '--state-file' 'current state forwarding'
    Assert-Contains $defaultOutput 'RestLife\audience-interest-radar\current.json' 'machine-local current path'
    Assert-NotContains $defaultOutput '--output-dir' 'legacy output-dir removed'
    Assert-NotContains $defaultOutput '--overwrite' 'legacy overwrite removed'

    $shownStatePath = Invoke-TestRun -Arguments @('-ShowStatePath')
    Assert-Contains $shownStatePath (Join-Path $localRuntimeRoot 'current.json') 'state path discovery'
    Assert-NotContains $shownStatePath 'KEY_SOURCE=' 'state path discovery bypasses Python'

    Remove-Item Env:YOUTUBE_API_KEY -ErrorAction SilentlyContinue
    Assert-Contains (Invoke-TestRun) 'KEY_SOURCE=local-file' 'local file fallback'

    $promptOutput = Invoke-TestRun -Arguments @('-PromptKey')
    Assert-Contains $promptOutput 'KEY_SOURCE=missing' 'PromptKey bypass'
    Assert-Contains $promptOutput '--prompt-key' 'PromptKey forwarding'

    $validateOutput = Invoke-TestRun -Arguments @('-ValidateConfig')
    Assert-Contains $validateOutput 'KEY_SOURCE=missing' 'ValidateConfig bypass'
    Assert-Contains $validateOutput '--validate-config' 'ValidateConfig forwarding'

    Remove-Item -LiteralPath $localKeyPath
    Assert-Contains (Invoke-TestRun) 'KEY_SOURCE=missing' 'missing local file'

    Set-Content -LiteralPath $localKeyPath -Value '' -Encoding utf8NoBOM
    Assert-Contains (Invoke-TestRun) 'KEY_SOURCE=missing' 'empty local file'

    Write-Output 'run.ps1 portable local-state/key offline tests: PASS'
}
finally {
    $env:PATH = $previousPath
    if ($previousApiKeyExists) {
        $env:YOUTUBE_API_KEY = $previousApiKey
    }
    else {
        Remove-Item Env:YOUTUBE_API_KEY -ErrorAction SilentlyContinue
    }
    if ($previousLocalAppDataExists) {
        $env:LOCALAPPDATA = $previousLocalAppData
    }
    else {
        Remove-Item Env:LOCALAPPDATA -ErrorAction SilentlyContinue
    }
    if (Test-Path -LiteralPath $testRoot) {
        Remove-Item -LiteralPath $testRoot -Recurse -Force
    }
}
