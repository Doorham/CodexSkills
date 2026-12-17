# Deliberately not an advanced script: core options such as --out must not bind
# to PowerShell common parameters (OutVariable / OutBuffer).
$ReviewArgs = @($args)

$ErrorActionPreference = 'Stop'
try {
    [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
    $skillRoot = Split-Path -Parent $PSScriptRoot
    $configPath = Join-Path $skillRoot '.runtime\config.json'
    $installer = Join-Path $skillRoot 'install.ps1'
    if (Test-Path -LiteralPath $installer -PathType Leaf) {
        $hasher = [Security.Cryptography.SHA256]::Create()
        try { $id = [BitConverter]::ToString($hasher.ComputeHash([IO.File]::ReadAllBytes((Join-Path $skillRoot 'SKILL.md')))).Replace('-','').Substring(0,16) } finally { $hasher.Dispose() }
        $runtime = Join-Path $env:LOCALAPPDATA ('SkillRuntime\video-review\' + $id)
        $configPath = Join-Path $runtime '.runtime\config.json'
        if (!(Test-Path -LiteralPath $configPath -PathType Leaf)) {
            & "$PSHOME\powershell.exe" -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File $installer -Destination $runtime | Out-Null
            if ($LASTEXITCODE) { throw 'Video Review runtime setup failed. Check install.ps1 diagnostics and available disk space.' }
        }
    }
    if (-not (Test-Path -LiteralPath $configPath -PathType Leaf)) {
        throw 'Runtime is not configured. The installing conversation should run install.ps1 from the full distribution.'
    }
    $config = Get-Content -LiteralPath $configPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($config.schema_version -ne 1 -or -not (Test-Path -LiteralPath $config.python -PathType Leaf)) {
        throw 'Configured Python is unavailable. The conversation should rerun the distribution install.ps1 to repair the local runtime.'
    }
    $bootstrap = Join-Path $PSScriptRoot 'bootstrap.py'
    & $config.python -E -B $bootstrap --config $configPath -- @ReviewArgs
    exit $LASTEXITCODE
}
catch {
    @{ version = 2; error = $_.Exception.Message; warnings = @() } | ConvertTo-Json -Compress
    exit 1
}
