param(
    [string]$SourceRoot = (Split-Path -Parent $PSScriptRoot),
    [string]$TargetRoot = (Join-Path $env:USERPROFILE '.agents\skills\restlife-daily-topic'),
    [string]$QuickValidatePath = (Join-Path $env:USERPROFILE '.codex\skills\.system\skill-creator\scripts\quick_validate.py')
)

$ErrorActionPreference = 'Stop'

function Get-Manifest {
    param([string]$Root)
    $resolvedRoot = [IO.Path]::GetFullPath($Root).TrimEnd('\')
    $rows = Get-ChildItem -LiteralPath $resolvedRoot -Recurse -File | ForEach-Object {
        $relative = $_.FullName.Substring($resolvedRoot.Length).TrimStart('\').Replace('\', '/')
        [pscustomobject]@{
            Path = $relative
            Bytes = $_.Length
            SHA256 = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash
        }
    }
    return @($rows | Sort-Object Path)
}

function Assert-CleanSkillTree {
    param([string]$Root)
    $forbidden = @(Get-ChildItem -LiteralPath $Root -Recurse -Force | Where-Object {
        $_.FullName -match '[\\/]__pycache__([\\/]|$)' -or
        $_.FullName -match '[\\/]snapshots([\\/]|$)' -or
        (-not $_.PSIsContainer -and (
            $_.Extension -eq '.pyc' -or
            $_.Name -eq 'api-key.local.txt' -or
            $_.Name -eq 'current.json' -or
            $_.Name -like '*.tmp'
        ))
    })
    if ($forbidden.Count -gt 0) {
        $paths = ($forbidden | ForEach-Object FullName) -join "`n"
        throw "Source Skill contains forbidden runtime artifacts:`n$paths"
    }
}

function Assert-ManifestsEqual {
    param([string]$Left, [string]$Right)
    $leftManifest = @(Get-Manifest $Left)
    $rightManifest = @(Get-Manifest $Right)
    $difference = Compare-Object -ReferenceObject $leftManifest -DifferenceObject $rightManifest -Property Path, Bytes, SHA256
    if ($difference) {
        throw "Skill trees differ:`n$($difference | Format-Table -AutoSize | Out-String)"
    }
    return $leftManifest
}

function Invoke-QuickValidate {
    param([string]$SkillPath)
    & python $QuickValidatePath $SkillPath
    if ($LASTEXITCODE -ne 0) {
        throw "quick_validate failed for $SkillPath with exit code $LASTEXITCODE"
    }
}

$source = [IO.Path]::GetFullPath($SourceRoot).TrimEnd('\')
$target = [IO.Path]::GetFullPath($TargetRoot).TrimEnd('\')
if (-not (Test-Path -LiteralPath (Join-Path $source 'SKILL.md') -PathType Leaf)) {
    throw "Source is not a complete Skill: $source"
}
if ($source.Equals($target, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'SourceRoot and TargetRoot must be different.'
}
if ((Split-Path -Leaf $source) -ne 'restlife-daily-topic' -or (Split-Path -Leaf $target) -ne 'restlife-daily-topic') {
    throw 'SourceRoot and TargetRoot must both end in restlife-daily-topic.'
}
if (-not (Test-Path -LiteralPath $QuickValidatePath -PathType Leaf)) {
    throw "quick_validate.py not found: $QuickValidatePath"
}

Assert-CleanSkillTree $source
Invoke-QuickValidate $source

$targetParent = Split-Path -Parent $target
New-Item -ItemType Directory -Path $targetParent -Force | Out-Null
$leafName = Split-Path -Leaf $target
$token = [guid]::NewGuid().ToString('N')
$stage = Join-Path $targetParent (".$leafName.install-$token")
$backup = Join-Path $targetParent (".$leafName.backup-$token")
$installed = $false

try {
    New-Item -ItemType Directory -Path $stage | Out-Null
    Get-ChildItem -LiteralPath $source -Force | Copy-Item -Destination $stage -Recurse -Force
    Assert-CleanSkillTree $stage
    Invoke-QuickValidate $stage
    $null = Assert-ManifestsEqual $source $stage

    if (Test-Path -LiteralPath $target) {
        Move-Item -LiteralPath $target -Destination $backup
    }
    Move-Item -LiteralPath $stage -Destination $target
    $installed = $true

    Invoke-QuickValidate $source
    Invoke-QuickValidate $target
    $manifest = @(Assert-ManifestsEqual $source $target)
    Write-Output "Installed complete Skill: $target"
    Write-Output "Verified files: $($manifest.Count)"
}
catch {
    if ($installed -and (Test-Path -LiteralPath $target)) {
        Remove-Item -LiteralPath $target -Recurse -Force
    }
    if (Test-Path -LiteralPath $backup) {
        Move-Item -LiteralPath $backup -Destination $target
    }
    throw
}
finally {
    if (Test-Path -LiteralPath $stage) {
        Remove-Item -LiteralPath $stage -Recurse -Force
    }
}

if (Test-Path -LiteralPath $backup) {
    Remove-Item -LiteralPath $backup -Recurse -Force
}
