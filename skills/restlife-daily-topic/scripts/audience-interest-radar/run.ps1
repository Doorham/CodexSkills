param(
    [string]$Config = (Join-Path $PSScriptRoot 'config.example.json'),
    [string]$StateFile,
    [string]$Output,
    [switch]$PromptKey,
    [switch]$ValidateConfig,
    [switch]$ShowStatePath
)

$ErrorActionPreference = 'Stop'
$localAppDataRoot = if ([string]::IsNullOrWhiteSpace($env:LOCALAPPDATA)) {
    [Environment]::GetFolderPath([Environment+SpecialFolder]::LocalApplicationData)
} else {
    $env:LOCALAPPDATA
}
$localRuntimeRoot = Join-Path $localAppDataRoot 'RestLife\audience-interest-radar'
if ([string]::IsNullOrWhiteSpace($StateFile)) {
    $StateFile = Join-Path $localRuntimeRoot 'current.json'
}
if ($ShowStatePath) {
    Write-Output ([IO.Path]::GetFullPath($StateFile))
    exit 0
}

$previousPythonPath = $env:PYTHONPATH
$previousApiKeyExists = Test-Path Env:YOUTUBE_API_KEY
$previousApiKey = $env:YOUTUBE_API_KEY
$localApiKeyInjected = $false
$exitCode = 1
try {
    $env:PYTHONPATH = Join-Path $PSScriptRoot 'src'

    if (-not $PromptKey -and -not $ValidateConfig -and [string]::IsNullOrWhiteSpace($env:YOUTUBE_API_KEY)) {
        $localApiKeyPath = Join-Path $localRuntimeRoot 'api-key.local.txt'
        if (Test-Path -LiteralPath $localApiKeyPath -PathType Leaf) {
            $localApiKey = (Get-Content -LiteralPath $localApiKeyPath -Raw).Trim()
            if (-not [string]::IsNullOrWhiteSpace($localApiKey)) {
                $env:YOUTUBE_API_KEY = $localApiKey
                $localApiKeyInjected = $true
            }
        }
    }

    $arguments = @('-m', 'audience_radar', '--config', $Config, '--state-file', $StateFile)
    if (-not [string]::IsNullOrWhiteSpace($Output)) { $arguments += @('--output', $Output) }
    if ($PromptKey) { $arguments += '--prompt-key' }
    if ($ValidateConfig) { $arguments += '--validate-config' }
    & python @arguments
    $exitCode = $LASTEXITCODE
}
finally {
    $env:PYTHONPATH = $previousPythonPath
    if ($localApiKeyInjected) {
        if ($previousApiKeyExists) {
            $env:YOUTUBE_API_KEY = $previousApiKey
        }
        else {
            Remove-Item Env:YOUTUBE_API_KEY -ErrorAction SilentlyContinue
        }
    }
}

exit $exitCode
