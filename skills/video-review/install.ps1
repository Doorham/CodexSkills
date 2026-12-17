[CmdletBinding()]
param(
    [string]$Destination = (Join-Path $env:USERPROFILE '.agents\skills\video-review'),
    [switch]$NoSystemDiscovery,
    [string]$PythonPath,
    [string]$FFmpegPath,
    [string]$FFprobePath
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2.0
$script:dependencyManifest = $null
$script:expanded = New-Object 'System.Collections.Generic.List[string]'
$script:utf8 = New-Object System.Text.UTF8Encoding($false)

function Get-PropertyValue {
    param($Object, [string]$Name, $Default = $null)
    if ($null -ne $Object -and $null -ne $Object.PSObject.Properties[$Name]) {
        return $Object.$Name
    }
    return $Default
}

function Quote-NativeArgument {
    param([AllowEmptyString()][string]$Value)
    $escaped = [regex]::Replace($Value, '(\\*)"', '$1$1\"')
    $escaped = [regex]::Replace($escaped, '(\\+)$', '$1$1')
    return '"' + $escaped + '"'
}

function Invoke-NativeProbe {
    param([string]$Executable, [string[]]$Arguments, [int]$TimeoutSeconds = 15)
    $process = New-Object System.Diagnostics.Process
    try {
        $start = New-Object System.Diagnostics.ProcessStartInfo
        $start.FileName = $Executable
        $start.Arguments = (($Arguments | ForEach-Object { Quote-NativeArgument $_ }) -join ' ')
        $start.UseShellExecute = $false
        $start.CreateNoWindow = $true
        $start.RedirectStandardOutput = $true
        $start.RedirectStandardError = $true
        $start.StandardOutputEncoding = $script:utf8
        $start.StandardErrorEncoding = $script:utf8
        [void]$start.EnvironmentVariables.Remove('PYLAUNCHER_ALLOW_INSTALL')
        $process.StartInfo = $start
        [void]$process.Start()
        $outTask = $process.StandardOutput.ReadToEndAsync()
        $errTask = $process.StandardError.ReadToEndAsync()
        if (-not $process.WaitForExit($TimeoutSeconds * 1000)) {
            try { $process.Kill() } catch { }
            [void]$process.WaitForExit(3000)
            return [pscustomobject]@{ exit_code = -1; stdout = ''; stderr = 'Probe timed out.' }
        }
        $process.WaitForExit()
        return [pscustomobject]@{ exit_code = $process.ExitCode; stdout = $outTask.Result; stderr = $errTask.Result }
    }
    catch {
        return [pscustomobject]@{ exit_code = -1; stdout = ''; stderr = $_.Exception.Message }
    }
    finally { $process.Dispose() }
}

function Get-AbsoluteFile {
    param([string]$Path)
    if ([string]::IsNullOrWhiteSpace($Path)) { return $null }
    try {
        $resolved = [IO.Path]::GetFullPath([Environment]::ExpandEnvironmentVariables($Path))
        if (Test-Path -LiteralPath $resolved -PathType Leaf) { return $resolved }
    } catch { }
    return $null
}

function Get-Manifest {
    if ($null -eq $script:dependencyManifest) {
        $manifestPath = Join-Path $PSScriptRoot 'dependencies\manifest.json'
        if (-not (Test-Path -LiteralPath $manifestPath -PathType Leaf)) {
            throw 'A missing dependency needs the distribution dependencies\manifest.json and its offline archive.'
        }
        $script:dependencyManifest = Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
    }
    return $script:dependencyManifest
}

function Get-VerifiedArchive {
    param($Entry)
    $dependencyRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot 'dependencies'))
    $archive = [IO.Path]::GetFullPath((Join-Path $dependencyRoot ([string]$Entry.archive)))
    if (-not $archive.StartsWith($dependencyRoot.TrimEnd('\') + '\', [StringComparison]::OrdinalIgnoreCase)) {
        throw 'Dependency archive escapes its distribution directory.'
    }
    if (-not (Test-Path -LiteralPath $archive -PathType Leaf)) { throw "Offline archive is missing: $archive" }
    $stream = [IO.File]::OpenRead($archive)
    $hasher = [Security.Cryptography.SHA256]::Create()
    try { $actual = ([BitConverter]::ToString($hasher.ComputeHash($stream))).Replace('-', '') }
    finally { $hasher.Dispose(); $stream.Dispose() }
    if ($actual -ne [string]$Entry.sha256) { throw "SHA256 mismatch: $archive" }
    return $archive
}

function Expand-LocalZip {
    param([string]$Archive, [string]$Target)
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [void][IO.Directory]::CreateDirectory($Target)
    $prefix = [IO.Path]::GetFullPath($Target).TrimEnd('\') + '\'
    $zip = [IO.Compression.ZipFile]::OpenRead($Archive)
    try {
        foreach ($entry in $zip.Entries) {
            $outPath = [IO.Path]::GetFullPath((Join-Path $Target $entry.FullName.Replace('/', '\')))
            if (-not $outPath.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) { throw 'Unsafe archive member path.' }
            if ([string]::IsNullOrEmpty($entry.Name)) {
                [void][IO.Directory]::CreateDirectory($outPath)
                continue
            }
            [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($outPath))
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $outPath, $true)
        }
    }
    finally { $zip.Dispose() }
    $script:expanded.Add([IO.Path]::GetFileName($Archive))
}

function Test-Python {
    param([string]$Executable, [string]$SiteTarget = '')
    $argsList = @('-E', '-B', $script:bootstrap, '--probe')
    if ($SiteTarget) { $argsList += @('--site-target', $SiteTarget) }
    $result = Invoke-NativeProbe $Executable $argsList
    try {
        $data = $result.stdout.Trim() | ConvertFrom-Json
        if ($null -ne $data -and $null -ne $data.PSObject.Properties['python_ok']) { return $data }
    } catch { }
    return [pscustomobject]@{ python_ok = $false; pillow_ok = $false; error = $result.stderr }
}

function Get-PythonCandidates {
    param($OldConfig)
    $paths = New-Object 'System.Collections.Generic.List[string]'
    if ($PythonPath) { $paths.Add($PythonPath) }
    $previous = Get-PropertyValue $OldConfig 'python'
    if ($previous) { $paths.Add([string]$previous) }
    if (-not $NoSystemDiscovery) {
        foreach ($name in @('python.exe', 'python3.exe')) {
            foreach ($command in @(Get-Command $name -All -CommandType Application -ErrorAction SilentlyContinue)) {
                $paths.Add($command.Source)
            }
        }
        foreach ($registryRoot in @('HKCU:\Software\Python\PythonCore', 'HKLM:\Software\Python\PythonCore', 'HKLM:\Software\WOW6432Node\Python\PythonCore')) {
            foreach ($versionKey in @(Get-ChildItem -LiteralPath $registryRoot -ErrorAction SilentlyContinue)) {
                try {
                    $installKey = Get-Item -LiteralPath (Join-Path $versionKey.PSPath 'InstallPath') -ErrorAction Stop
                    $registeredExe = $installKey.GetValue('ExecutablePath')
                    if ($registeredExe) { $paths.Add([string]$registeredExe) }
                    $registeredDir = $installKey.GetValue('')
                    if ($registeredDir) { $paths.Add((Join-Path $registeredDir 'python.exe')) }
                } catch { }
            }
        }
        $launcher = Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($launcher -and $launcher.Source -notmatch '\\Microsoft\\WindowsApps\\') {
            $listing = Invoke-NativeProbe $launcher.Source @('-0p') 10
            foreach ($line in (($listing.stdout + "`n" + $listing.stderr) -split "`r?`n")) {
                if ($line -match '([A-Za-z]:\\.+?python(?:\d+(?:\.\d+)?)?\.exe)\s*$') { $paths.Add($matches[1]) }
            }
        }
    }
    $seen = @{}
    foreach ($path in $paths) {
        $absolute = Get-AbsoluteFile $path
        if ($absolute -and $absolute -match '\\Microsoft\\WindowsApps\\') { continue }
        if ($absolute -and -not $seen.ContainsKey($absolute.ToLowerInvariant())) {
            $seen[$absolute.ToLowerInvariant()] = $true
            $siteTarget = ''
            if ($previous -and $absolute -eq [string]$previous) { $siteTarget = [string](Get-PropertyValue $OldConfig 'site_packages' '') }
            [pscustomobject]@{ path = $absolute; site_target = $siteTarget }
        }
    }
}

function Install-PillowTarget {
    param($Wheel)
    $folder = 'pillow-{0}-{1}-{2}' -f $Wheel.version, $Wheel.abi, ([string]$Wheel.sha256).Substring(0, 12)
    $target = Join-Path $script:runtimeRoot $folder
    $archive = Get-VerifiedArchive $Wheel
    Expand-LocalZip $archive $target
    return $target
}

function Select-PythonRuntime {
    param($OldConfig)
    $missingPillow = New-Object 'System.Collections.Generic.List[object]'
    foreach ($candidate in @(Get-PythonCandidates $OldConfig)) {
        $probe = Test-Python $candidate.path $candidate.site_target
        if ($probe.python_ok -and $probe.pillow_ok) {
            Write-Host ('Reusing Python and Pillow: ' + $candidate.path)
            return [pscustomobject]@{ path = $candidate.path; site_target = $candidate.site_target; probe = $probe }
        }
        if ($probe.python_ok) {
            $missingPillow.Add([pscustomobject]@{ path = $candidate.path; probe = $probe })
        }
        else { Write-Host ('Skipping unusable Python: ' + $candidate.path) }
    }
    $manifest = Get-Manifest
    foreach ($candidate in $missingPillow) {
        $wheel = @($manifest.pillow | Where-Object { $_.abi -eq $candidate.probe.abi }) | Select-Object -First 1
        if ($null -eq $wheel) { continue }
        $target = Install-PillowTarget $wheel
        $probe = Test-Python $candidate.path $target
        if ($probe.python_ok -and $probe.pillow_ok) {
            Write-Host ('Reusing Python with Skill-local Pillow: ' + $candidate.path)
            return [pscustomobject]@{ path = $candidate.path; site_target = $target; probe = $probe }
        }
    }
    $pythonEntry = $manifest.python
    $pythonFolder = 'python-{0}-{1}' -f $pythonEntry.version, ([string]$pythonEntry.sha256).Substring(0, 12)
    $pythonRoot = Join-Path $script:runtimeRoot $pythonFolder
    $pythonExe = Join-Path $pythonRoot 'python.exe'
    $pythonAbi = [string](Get-PropertyValue $pythonEntry 'abi' 'cp314')
    $wheel = @($manifest.pillow | Where-Object { $_.abi -eq $pythonAbi }) | Select-Object -First 1
    if ($null -eq $wheel) { throw 'No matching Pillow wheel is bundled for the embedded Python.' }
    $archive = Get-VerifiedArchive $pythonEntry
    Expand-LocalZip $archive $pythonRoot
    $target = Install-PillowTarget $wheel
    # Keep the embedded interpreter isolated; bootstrap adds the chosen package target.
    $compactVersion = $pythonAbi.Substring(2)
    $pthPath = Join-Path $pythonRoot ('python' + $compactVersion + '._pth')
    $pthText = 'python' + $compactVersion + ".zip`r`n.`r`n"
    [IO.File]::WriteAllText($pthPath, $pthText, $script:utf8)
    $probe = Test-Python $pythonExe $target
    if (-not ($probe.python_ok -and $probe.pillow_ok)) {
        throw ('Embedded Python/Pillow failed its functional probe: ' + [string]$probe.error)
    }
    Write-Host ('Using private embedded Python: ' + $pythonExe)
    return [pscustomobject]@{ path = $pythonExe; site_target = $target; probe = $probe }
}

function Test-MediaTool {
    param([string]$Executable, [ValidateSet('ffmpeg','ffprobe')][string]$Kind)
    if ($Kind -eq 'ffmpeg' -and !(Test-Path -LiteralPath $script:fixture)) {
        $make = Invoke-NativeProbe $Executable @('-nostdin','-v','error','-f','lavfi','-i','color=c=blue:s=160x96:r=10:d=1','-c:v','mpeg4','-y',$script:fixture)
        if ($make.exit_code -ne 0) { return $false }
    }
    if ($Kind -eq 'ffprobe') {
        $result = Invoke-NativeProbe $Executable @('-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', $script:fixture)
        if ($result.exit_code -ne 0) { return $false }
        try {
            $metadata = $result.stdout | ConvertFrom-Json
            $videoStreams = @($metadata.streams | Where-Object { $_.codec_type -eq 'video' -and $_.width -gt 0 -and $_.height -gt 0 })
            $duration = [double]::Parse([string]$metadata.format.duration, [Globalization.CultureInfo]::InvariantCulture)
            return ($videoStreams.Count -gt 0 -and $duration -gt 0)
        } catch { return $false }
    }
    $probeImage = Join-Path $script:checkRoot ('ffmpeg-' + [guid]::NewGuid().ToString('N') + '.png')
    $result = Invoke-NativeProbe $Executable @('-hide_banner', '-loglevel', 'info', '-copyts', '-ss', '0', '-i', $script:fixture, '-map', '0:v:0', '-an', '-vf', "scale=16:16,select='gte(scene,0)',showinfo", '-fps_mode', 'vfr', '-frames:v', '1', '-y', $probeImage)
    if ($result.exit_code -ne 0 -or $result.stderr -notmatch 'pts_time:') { return $false }
    if (-not (Test-Path -LiteralPath $probeImage -PathType Leaf)) { return $false }
    return ((Get-Item -LiteralPath $probeImage).Length -gt 32)
}

function Get-MediaCandidates {
    param([string]$ExplicitPath, [string]$PreviousPath, [string]$Kind)
    $paths = @($ExplicitPath, $PreviousPath)
    if (-not $NoSystemDiscovery) {
        $paths += @(Get-Command ($Kind + '.exe') -All -CommandType Application -ErrorAction SilentlyContinue | ForEach-Object { $_.Source })
    }
    $seen = @{}
    foreach ($path in $paths) {
        $absolute = Get-AbsoluteFile $path
        if ($absolute -and -not $seen.ContainsKey($absolute.ToLowerInvariant())) {
            $seen[$absolute.ToLowerInvariant()] = $true
            $absolute
        }
    }
}

function Install-MediaTool {
    param([ValidateSet('ffmpeg','ffprobe')][string]$Kind)
    $entry = (Get-Manifest).ffmpeg
    $archive = Get-VerifiedArchive $entry
    $folder = 'ffmpeg-{0}-{1}' -f $entry.version, ([string]$entry.sha256).Substring(0, 12)
    $target = Join-Path $script:runtimeRoot $folder
    $binDir = Join-Path $target 'bin'
    [void][IO.Directory]::CreateDirectory($binDir)
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $zip = [IO.Compression.ZipFile]::OpenRead($archive)
    try {
        $matches = @($zip.Entries | Where-Object { $_.FullName -match ('(^|/)' + $Kind + '\.exe$') })
        if ($matches.Count -ne 1) { throw ('Archive must contain exactly one ' + $Kind + '.exe') }
        $binary = $matches[0]
        $binaryFolder = $binary.FullName.Substring(0, $binary.FullName.Length - $binary.Name.Length)
        $outExe = Join-Path $binDir ($Kind + '.exe')
        [IO.Compression.ZipFileExtensions]::ExtractToFile($binary, $outExe, $true)
        foreach ($member in $zip.Entries) {
            if ([string]::IsNullOrEmpty($member.Name)) { continue }
            if ($member.FullName.StartsWith($binaryFolder, [StringComparison]::OrdinalIgnoreCase) -and $member.Name -match '\.dll$') {
                [IO.Compression.ZipFileExtensions]::ExtractToFile($member, (Join-Path $binDir $member.Name), $true)
            }
            elseif ($member.Name -match '^(LICENSE|COPYING|README)(\.|$)') {
                $relative = $member.FullName.Replace('/', '\')
                $licenseRoot = [IO.Path]::GetFullPath((Join-Path $target 'licenses'))
                $licensePath = [IO.Path]::GetFullPath((Join-Path $licenseRoot $relative))
                if (-not $licensePath.StartsWith($licenseRoot.TrimEnd('\') + '\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Unsafe license path in archive.' }
                [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($licensePath))
                [IO.Compression.ZipFileExtensions]::ExtractToFile($member, $licensePath, $true)
            }
        }
    }
    finally { $zip.Dispose() }
    $script:expanded.Add([string]$entry.archive + ':' + $Kind)
    if (-not (Test-MediaTool $outExe $Kind)) { throw ('Bundled ' + $Kind + ' failed its functional probe.') }
    return $outExe
}

function Select-MediaTool {
    param([string]$ExplicitPath, [string]$PreviousPath, [ValidateSet('ffmpeg','ffprobe')][string]$Kind)
    foreach ($candidate in @(Get-MediaCandidates $ExplicitPath $PreviousPath $Kind)) {
        if (Test-MediaTool $candidate $Kind) {
            Write-Host ('Reusing ' + $Kind + ': ' + $candidate)
            return $candidate
        }
        Write-Host ('Skipping unusable ' + $Kind + ': ' + $candidate)
    }
    $local = Install-MediaTool $Kind
    Write-Host ('Using private ' + $Kind + ': ' + $local)
    return $local
}

function Get-InstallationLayout {
    param([string]$DistributionRoot, [string]$DestinationPath)
    $distribution = [IO.Path]::GetFullPath($DistributionRoot).TrimEnd('\')
    $destination = [IO.Path]::GetFullPath([Environment]::ExpandEnvironmentVariables($DestinationPath))
    if ($DestinationPath -match '[^\x00-\x7F]' -or $destination -match '[^\x00-\x7F]') {
        throw 'Installation directory (-Destination) must contain only ASCII characters. Input filenames are unrestricted.'
    }
    if ($destination.TrimEnd('\').Equals($distribution, [StringComparison]::OrdinalIgnoreCase) -or
        $destination.StartsWith($distribution + '\', [StringComparison]::OrdinalIgnoreCase)) {
        throw 'Destination must not be the distribution directory or any directory inside it.'
    }
    $legacy = Join-Path $distribution 'payload'
    foreach ($candidate in @([pscustomobject]@{ root = $legacy; kind = 'payload' },
                              [pscustomobject]@{ root = $distribution; kind = 'flat' })) {
        if ((Test-Path -LiteralPath (Join-Path $candidate.root 'SKILL.md') -PathType Leaf) -and
            (Test-Path -LiteralPath (Join-Path $candidate.root 'scripts\review_video.py') -PathType Leaf)) {
            return [pscustomobject]@{ destination = $destination; payload = $candidate.root; kind = $candidate.kind }
        }
    }
    throw 'Distribution is incomplete: expected SKILL.md and scripts\review_video.py at its root or inside payload.'
}

function Get-InstallationPayload {
    param([string]$PayloadRoot, [ValidateSet('payload', 'flat')][string]$Layout)
    $required = @('SKILL.md', 'references\install.md',
                  'references\usage.md', 'references\third-party.md',
                  'scripts\video-review.cmd', 'scripts\launch.ps1', 'scripts\bootstrap.py',
                  'scripts\review_video.py', 'scripts\audio_review.py', 'scripts\audio_io.py',
                  'scripts\install_audio.py', 'scripts\speech_whisper.py', 'scripts\vc_runtime.py')
    foreach ($relative in $required) {
        if (-not (Test-Path -LiteralPath (Join-Path $PayloadRoot $relative) -PathType Leaf)) {
            throw ('Distribution is incomplete: missing ' + $relative)
        }
    }
    if ($Layout -eq 'flat') {
        # Public Skill folders also hold installation archives and release records.
        # Only these Skill-owned entries belong in the installed destination.
        $payloadFiles = @(Get-Item -LiteralPath (Join-Path $PayloadRoot 'SKILL.md'))
        foreach ($name in @('scripts', 'references', 'assets', 'agents')) {
            $directory = Join-Path $PayloadRoot $name
            if (Test-Path -LiteralPath $directory -PathType Container) {
                $payloadFiles += @(Get-ChildItem -LiteralPath $directory -Recurse -File)
            }
        }
    }
    else {
        $payloadFiles = @(Get-ChildItem -LiteralPath $PayloadRoot -Recurse -File)
    }
    foreach ($file in $payloadFiles) {
        $relative = $file.FullName.Substring($PayloadRoot.TrimEnd('\').Length).TrimStart('\')
        if ($relative -eq '.runtime' -or $relative.StartsWith('.runtime\', [StringComparison]::OrdinalIgnoreCase)) {
            throw 'Payload must not contain a runtime directory.'
        }
        [pscustomobject]@{ path = $file.FullName; relative = $relative }
    }
}

function Publish-Installation {
    param([object[]]$Updates, [string]$BackupRoot)
    [void][IO.Directory]::CreateDirectory($BackupRoot)
    $applied = New-Object 'System.Collections.Generic.List[object]'
    try {
        foreach ($update in $Updates) {
            [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($update.target))
            $backup = Join-Path $BackupRoot ([string]$applied.Count)
            $existed = [IO.File]::Exists($update.target)
            $step = [pscustomobject]@{ target = $update.target; backup = $backup; existed = $existed; installed = $false }
            $applied.Add($step)
            if ($existed) { [IO.File]::Replace($update.source, $update.target, $backup) }
            else { [IO.File]::Move($update.source, $update.target) }
            $step.installed = $true
        }
    }
    catch {
        $failure = $_
        $restoreErrors = @()
        for ($index = $applied.Count - 1; $index -ge 0; $index--) {
            $step = $applied[$index]
            try {
                if ($step.existed -and [IO.File]::Exists($step.backup)) {
                    if ([IO.File]::Exists($step.target)) {
                        [IO.File]::Replace($step.backup, $step.target, ($step.backup + '.failed'))
                    }
                    else { [IO.File]::Move($step.backup, $step.target) }
                }
                elseif (-not $step.existed -and $step.installed) { [IO.File]::Delete($step.target) }
            }
            catch { $restoreErrors += ($step.target + ': ' + $_.Exception.Message) }
        }
        if ($restoreErrors.Count) {
            $script:keepInstallWork = $true
            throw ('Publish failed: ' + $failure.Exception.Message + '. Rollback needs attention. Backups: ' +
                $BackupRoot + '. ' + ($restoreErrors -join ' | '))
        }
        throw $failure
    }
}

function Remove-InstallWork {
    param([string]$Path, [string]$RuntimeRoot)
    if (-not $Path -or -not [IO.Directory]::Exists($Path)) { return }
    $directory = Get-Item -LiteralPath $Path -Force
    $runtime = Get-Item -LiteralPath $RuntimeRoot -Force
    if ($directory.Parent.FullName -ne $runtime.FullName -or $directory.Name -notmatch '^(install|deps)-[a-f0-9]{32}$' -or
        ($directory.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
        ($runtime.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw ('Unexpected installation work directory: ' + $Path)
    }
    [IO.Directory]::Delete($directory.FullName, $true)
}

$installLock = $null
$workRoot = $null
$runtimeDirectory = $null
$script:runtimeRoot = $null
$script:keepInstallWork = $false
$published = $false
try {
    if ($PSVersionTable.PSVersion -lt [version]'5.1') { throw 'Windows PowerShell 5.1 or newer is required.' }
    if (-not $env:SystemRoot) { throw 'This distribution supports Windows only.' }
    if (-not [Environment]::Is64BitOperatingSystem -or ($env:PROCESSOR_ARCHITECTURE -ne 'AMD64' -and $env:PROCESSOR_ARCHITEW6432 -ne 'AMD64')) {
        throw 'This distribution requires Windows x64.'
    }
    $layout = Get-InstallationLayout $PSScriptRoot $Destination
    $destinationRoot = $layout.destination
    $payloadRoot = $layout.payload
    $payload = @(Get-InstallationPayload $payloadRoot $layout.kind)
    $audioManifest = Join-Path $PSScriptRoot 'dependencies\audio\manifest.json'
    if (-not (Test-Path -LiteralPath $audioManifest -PathType Leaf)) {
        throw 'Distribution is incomplete: missing dependencies\audio\manifest.json'
    }
    $runtimeDirectory = Join-Path $destinationRoot '.runtime'
    [void][IO.Directory]::CreateDirectory($runtimeDirectory)
    try {
        $installLock = [IO.File]::Open((Join-Path $runtimeDirectory 'install.lock'),
            [IO.FileMode]::OpenOrCreate, [IO.FileAccess]::Write, [IO.FileShare]::None)
    }
    catch { throw ('Cannot lock the installation directory: ' + $_.Exception.Message) }
    $runId = [guid]::NewGuid().ToString('N')
    $workRoot = Join-Path $runtimeDirectory ('install-' + $runId)
    # Dependencies are reused by reference or prepared in a new generation.
    $script:runtimeRoot = Join-Path $runtimeDirectory ('deps-' + $runId)
    $configPath = Join-Path $runtimeDirectory 'config.json'
    $audioConfigPath = Join-Path $runtimeDirectory 'audio-config.json'
    $oldConfig = $null
    if (Test-Path -LiteralPath $configPath -PathType Leaf) {
        try { $oldConfig = Get-Content -LiteralPath $configPath -Raw -Encoding UTF8 | ConvertFrom-Json } catch { Write-Host 'Existing runtime configuration is unreadable; detecting a replacement.' }
    }
    $stagedPayload = Join-Path $workRoot 'payload'
    $updates = New-Object 'System.Collections.Generic.List[object]'
    foreach ($file in $payload) {
        $stagedFile = Join-Path $stagedPayload $file.relative
        [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($stagedFile))
        [IO.File]::Copy($file.path, $stagedFile)
        $updates.Add([pscustomobject]@{ source = $stagedFile; target = (Join-Path $destinationRoot $file.relative) })
    }
    $script:bootstrap = Join-Path $stagedPayload 'scripts\bootstrap.py'
    $script:fixture = Join-Path $workRoot 'install-smoke.mp4'
    $script:checkRoot = Join-Path $workRoot 'install-check'
    [void][IO.Directory]::CreateDirectory($script:checkRoot)

    $python = Select-PythonRuntime $oldConfig
    $ffmpeg = Select-MediaTool $FFmpegPath ([string](Get-PropertyValue $oldConfig 'ffmpeg' '')) 'ffmpeg'
    $ffprobe = Select-MediaTool $FFprobePath ([string](Get-PropertyValue $oldConfig 'ffprobe' '')) 'ffprobe'
    $config = [ordered]@{
        schema_version = 1
        python = $python.path
        python_version = $python.probe.version
        python_abi = $python.probe.abi
        pillow_version = $python.probe.pillow_version
        site_packages = $python.site_target
        ffmpeg = $ffmpeg
        ffprobe = $ffprobe
        installed_at_utc = [DateTime]::UtcNow.ToString('o')
    }
    $pendingPath = Join-Path $workRoot 'config.json'
    [IO.File]::WriteAllText($pendingPath, ($config | ConvertTo-Json -Depth 8), $script:utf8)
    $audioInstaller = Join-Path $stagedPayload 'scripts\install_audio.py'
    $oldAudioConfig = [string](Get-PropertyValue $oldConfig 'audio_config' $audioConfigPath)
    $audioInstall = Invoke-NativeProbe $python.path @('-E', '-B', $audioInstaller, '--distribution', $PSScriptRoot,
        '--base-config', $pendingPath, '--runtime-root', $script:runtimeRoot, '--previous-audio-config', $oldAudioConfig) 180
    if ($audioInstall.exit_code -ne 0) { throw ('Audio dependency preparation failed: ' + $audioInstall.stdout + $audioInstall.stderr) }
    $audioResult = $audioInstall.stdout.Trim() | ConvertFrom-Json
    if ($audioResult.status -ne 'ok') { throw 'Audio installer did not report a valid result.' }
    Write-Host ('Speech runtime prepared; VC++ runtime reused: ' + $audioResult.vc_runtime.reused_system)
    $smokeDir = Join-Path $script:checkRoot 'result'
    $smoke = Invoke-NativeProbe $python.path @('-E', '-B', $script:bootstrap, '--config', $pendingPath, '--', $script:fixture, '--mode', 'uniform', '--samples', '1', '--width', '160', '--out', $smokeDir) 45
    if ($smoke.exit_code -notin @(0, 2)) { throw ('Final video-review smoke test failed: ' + $smoke.stdout + $smoke.stderr) }
    $result = $smoke.stdout.Trim() | ConvertFrom-Json
    if ((Get-PropertyValue $result 'version') -ne 2 -or $null -eq $result.PSObject.Properties['error'] -or $null -ne (Get-PropertyValue $result 'error') -or @((Get-PropertyValue $result 'frames' @())).Count -lt 1 -or @((Get-PropertyValue $result 'contact_sheets' @())).Count -lt 1) { throw 'Final smoke test returned an invalid result contract.' }
    foreach ($artifact in @($result.contact_sheets) + @($result.frames | ForEach-Object { $_.path })) {
        if (-not (Test-Path -LiteralPath $artifact -PathType Leaf) -or (Get-Item -LiteralPath $artifact).Length -eq 0) { throw ('Final smoke-test artifact is missing: ' + $artifact) }
    }
    $stagedAudio = Join-Path $workRoot 'audio-config.json'
    if (-not [IO.File]::Exists($stagedAudio)) { throw 'The verified audio configuration is missing.' }
    $config['audio_config'] = $audioConfigPath
    [IO.File]::WriteAllText($pendingPath, ($config | ConvertTo-Json -Depth 8), $script:utf8)
    $updates.Add([pscustomobject]@{ source = $stagedAudio; target = $audioConfigPath })
    if ([IO.File]::Exists($configPath)) {
        $previous = Join-Path $workRoot 'config.previous.json'
        [IO.File]::Copy($configPath, $previous)
        $updates.Add([pscustomobject]@{ source = $previous; target = (Join-Path $runtimeDirectory 'config.previous.json') })
    }
    $updates.Add([pscustomobject]@{ source = $pendingPath; target = $configPath })
    Publish-Installation ($updates.ToArray()) (Join-Path $workRoot 'rollback')
    $published = $true
    Write-Host ('Installed and verified: ' + $destinationRoot)
    Write-Host ('Skill instructions for the installing conversation: ' + (Join-Path $destinationRoot 'SKILL.md'))
    Write-Host ('Internal review entry: ' + (Join-Path $destinationRoot 'scripts\video-review.cmd'))
    Write-Host 'The installing conversation must read this SKILL.md and call its installed entry before reporting conversational readiness. No standalone application window is created.'
    foreach ($audioAsset in @($audioResult.expanded_assets)) { $script:expanded.Add(('audio/' + $audioAsset)) }
    if ($script:expanded.Count -eq 0) { Write-Host 'All dependencies reused; no dependency archive was expanded.' }
    else { Write-Host ('Expanded only required dependencies: ' + ($script:expanded -join ', ')) }
    exit 0
}
catch {
    Write-Error ('Video Review installation failed: ' + $_.Exception.Message) -ErrorAction Continue
    exit 1
}
finally {
    try {
        if (-not $script:keepInstallWork) {
            Remove-InstallWork $workRoot $runtimeDirectory
            if (-not $published) { Remove-InstallWork $script:runtimeRoot $runtimeDirectory }
        }
    }
    catch { Write-Warning ('Unable to clean up installation work: ' + $_.Exception.Message) }
    finally { if ($null -ne $installLock) { $installLock.Dispose() } }
}
