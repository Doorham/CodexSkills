param(
    [Parameter(Mandatory = $true)]
    [ValidateSet(1, 2)]
    [int]$Stage,
    [ValidateRange(0, 3)]
    [int]$Part = 0,
    [string]$RuntimeFile,
    [string]$ReceiptFile,
    [switch]$ShowRuntimePath,
    [switch]$ShowReceiptPath
)

$ErrorActionPreference = 'Stop'
$localAppDataRoot = if ([string]::IsNullOrWhiteSpace($env:LOCALAPPDATA)) {
    [Environment]::GetFolderPath([Environment+SpecialFolder]::LocalApplicationData)
} else {
    $env:LOCALAPPDATA
}
$runtimeRoot = Join-Path $localAppDataRoot 'RestLife\restlife-daily-topic'
if ([string]::IsNullOrWhiteSpace($RuntimeFile)) {
    $RuntimeFile = Join-Path $runtimeRoot 'runtime.json'
}
if ([string]::IsNullOrWhiteSpace($ReceiptFile)) {
    $ReceiptFile = Join-Path $runtimeRoot 'knowledge-load.json'
}
if ($ShowRuntimePath) {
    Write-Output ([IO.Path]::GetFullPath($RuntimeFile))
    exit 0
}
if ($ShowReceiptPath) {
    Write-Output ([IO.Path]::GetFullPath($ReceiptFile))
    exit 0
}

$arguments = @(
    (Join-Path $PSScriptRoot 'restlife_knowledge.py'),
    '--stage', [string]$Stage,
    '--runtime', $RuntimeFile,
    '--receipt', $ReceiptFile
)
if ($Part -gt 0) {
    $arguments += @('--part', [string]$Part)
}
& python @arguments
exit $LASTEXITCODE
