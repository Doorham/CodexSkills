# Existing-session handoff. Timeouts never cancel queued work.
[CmdletBinding()]
param(
    [int]$AeProcessId,
    [Parameter(Mandatory=$true)][string]$JobDirectory,
    [string]$BridgeDirectory,
    [ValidateRange(1,60)][int]$TimeoutSeconds = 30,
    [ValidateRange(1,30)][int]$StartTimeoutSeconds = 8,
    [ValidateRange(1,3600)][int]$StaleSeconds = 20,
    [switch]$CheckOnly,
    [switch]$StatusOnly
)
$ErrorActionPreference = 'Stop'
$dispatchAttempted = $false
function Emit($value) { $value | ConvertTo-Json -Depth 30 -Compress | Write-Output }
function Read-Event($root, $id) {
    $files = @(Get-ChildItem -LiteralPath (Join-Path $root 'events') -Filter '*.json' -File | Sort-Object Name -Descending)
    foreach ($f in $files) {
        if ($f.Name -notmatch '^\d{8}\.json$') { continue }
        try { $e = Get-Content -LiteralPath $f.FullName -Raw -Encoding UTF8 | ConvertFrom-Json } catch { continue }
        if ($e.job_id -eq $id -and $e.sequence -eq [int]$f.BaseName -and $e.state -in @('started','running','completed','error')) { return $e }
    }
    return $null
}
function Release-Lock($path, $id) {
    if ($path -and (Test-Path -LiteralPath $path)) {
        $owner = Get-Content -LiteralPath $path -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($owner.job_id -eq $id) { Remove-Item -LiteralPath $path }
    }
}
try {
    if ($CheckOnly -and $StatusOnly) { throw 'Choose CheckOnly or StatusOnly.' }
    $jobRoot = (Resolve-Path -LiteralPath $JobDirectory).Path
    $manifest = Get-Content -LiteralPath (Join-Path $jobRoot 'manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($manifest.schema_version -ne 2 -or $manifest.job_id -ne (Split-Path $jobRoot -Leaf)) { throw 'Use a v2 job made by prepare_job.py.' }
    foreach ($field in @('wrapper','payload','events_dir','status_file')) {
        $value = [IO.Path]::GetFullPath($manifest.$field)
        if ([IO.Path]::GetDirectoryName($value) -ne $jobRoot) { throw "Manifest path outside job: $field" }
    }
    $wrapperPath = [IO.Path]::GetFullPath($manifest.wrapper)
    if ($wrapperPath -match '[^\x00-\x7F]') { throw 'Dispatch path must be ASCII.' }
    foreach ($field in @('wrapper','payload')) {
        if ((Get-FileHash -LiteralPath $manifest.$field -Algorithm SHA256).Hash.ToLowerInvariant() -ne $manifest.sha256.$field) { throw "Job integrity mismatch: $field" }
    }
    $event = Read-Event $jobRoot $manifest.job_id
    $dispatchPath = Join-Path $jobRoot 'dispatch.json'
    if ($StatusOnly) {
        $dispatch = if (Test-Path -LiteralPath $dispatchPath) { Get-Content -LiteralPath $dispatchPath -Raw -Encoding UTF8 | ConvertFrom-Json } else { $null }
        $state = if ($event) { $event.state } elseif ($dispatch) { 'awaiting_start' } else { 'prepared' }
        $age = if ($event) { [Math]::Max(0,([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()-$event.at_ms)/1000) } else { $null }
        Emit @{type='snapshot';state=$state;job_id=$manifest.job_id;event=$event;dispatch=$dispatch;event_age_seconds=$age;progress_stale=($state -in @('started','running') -and $age -ge $StaleSeconds);resubmit_safe=$false}
        return
    }
    $sessions = @(Get-Process -Name AfterFX -ErrorAction SilentlyContinue)
    if ($sessions.Count -ne 1 -or $AeProcessId -le 0 -or $sessions[0].Id -ne $AeProcessId) { throw 'Expected exactly one existing AE with supplied PID; nothing dispatched.' }
    $ae = $sessions[0]; $aeExecutable=$ae.Path; $startTicks=$ae.StartTime.ToUniversalTime().Ticks
    if (-not $aeExecutable -or [IO.Path]::GetFileName($aeExecutable) -ne 'AfterFX.exe') { throw 'Cannot confirm AE executable.' }
    if ($BridgeDirectory) {
        $bridgeRoot=(Resolve-Path -LiteralPath $BridgeDirectory).Path
        $bridge=Get-Content -LiteralPath (Join-Path $bridgeRoot 'bridge.json') -Raw -Encoding UTF8 | ConvertFrom-Json
        if ([IO.Path]::GetFullPath($bridge.jobs_root) -ne (Split-Path $jobRoot -Parent)) { throw 'Bridge belongs to a different jobs root.' }
        $heartbeat=@(Get-Content -LiteralPath (Join-Path $bridgeRoot 'heartbeat.txt') -Encoding UTF8)
        if ($heartbeat.Count -lt 2 -or $heartbeat[0] -ne 'ready' -or ([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()-[long]$heartbeat[1]) -gt 10000 -or (Test-Path -LiteralPath (Join-Path $bridgeRoot 'stop.request'))) { throw 'Bridge is stopped, busy or heartbeat is stale; nothing queued.' }
    }
    if ($event -or (Test-Path -LiteralPath $dispatchPath) -or (Test-Path -LiteralPath (Join-Path $jobRoot 'execution.claim'))) { throw 'Job already claimed or executed; use -StatusOnly. Do not redispatch.' }
    $lockPath=Join-Path ([IO.Path]::GetTempPath()) "ae-puppet-$AeProcessId-$startTicks.lock"
    if (Test-Path -LiteralPath $lockPath) {
        $owner=Get-Content -LiteralPath $lockPath -Raw -Encoding UTF8 | ConvertFrom-Json
        $old=Read-Event $owner.job_dir $owner.job_id
        if ($old -and $old.state -in @('completed','error')) { if (-not $CheckOnly) { Release-Lock $lockPath $owner.job_id } }
        else { throw "AE has an unresolved job: $($owner.job_dir). Inspect it; no second job dispatched." }
    }
    if ($CheckOnly) { Emit @{type='result';state='checked_only';process_id=$AeProcessId;job_id=$manifest.job_id;dispatched=$false}; return }
    $claim=[IO.File]::Open($lockPath,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    try {
        $bytes=[Text.Encoding]::UTF8.GetBytes((@{job_id=$manifest.job_id;job_dir=$jobRoot} | ConvertTo-Json -Compress))
        $claim.Write($bytes,0,$bytes.Length)
    } finally { $claim.Dispose() }
    $dispatch=@{job_id=$manifest.job_id;process_id=$AeProcessId;process_start_ticks=$startTicks;at=[DateTime]::UtcNow.ToString('o');lock_path=$lockPath;state='dispatched'}
    try {
        $dispatchAttempted = $true
        $f=[IO.File]::Open($dispatchPath,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
        try { $bytes=[Text.Encoding]::UTF8.GetBytes(($dispatch | ConvertTo-Json -Compress));$f.Write($bytes,0,$bytes.Length) } finally { $f.Dispose() }
        $check=Get-Process -Id $AeProcessId -ErrorAction Stop
        if ($check.StartTime.ToUniversalTime().Ticks -ne $startTicks) { throw 'AE session changed before dispatch.' }
        if ($BridgeDirectory) {
            $request=Join-Path $bridgeRoot ($manifest.job_id+'.request')
            [IO.File]::WriteAllText(($request+'.tmp'),$manifest.job_id)
            [IO.File]::Move(($request+'.tmp'),$request)
        } else {
            Start-Process -FilePath $aeExecutable -ArgumentList @('-r', ('"'+$wrapperPath+'"')) -WindowStyle Hidden | Out-Null
        }
    } catch {
        Emit @{type='result';state='dispatch_uncertain';job_id=$manifest.job_id;message=$_.Exception.Message;resubmit_safe=$false};exit 2
    }
    Emit @{type='event';state='dispatched';job_id=$manifest.job_id;process_id=$AeProcessId}
    $watch=[Diagnostics.Stopwatch]::StartNew();$lastSequence=0
    do {
        $event=Read-Event $jobRoot $manifest.job_id
        if ($event -and $event.sequence -ne $lastSequence) { Emit @{type='event';event=$event};$lastSequence=$event.sequence }
        if ($event -and $event.state -in @('completed','error')) {
            Release-Lock $lockPath $manifest.job_id
            Emit @{type='result';state=$event.state;job_id=$manifest.job_id;event=$event;visual_acceptance=$false}
            if ($event.state -eq 'error') { exit 2 };return
        }
        $alive=Get-Process -Id $AeProcessId -ErrorAction SilentlyContinue
        if (-not $alive -or $alive.StartTime.ToUniversalTime().Ticks -ne $startTicks) { Emit @{type='result';state='session_exited';job_id=$manifest.job_id;event=$event;resubmit_safe=$false};exit 5 }
        if (-not $event -and $watch.Elapsed.TotalSeconds -ge $StartTimeoutSeconds) {
            Emit @{type='result';state='not_started';job_id=$manifest.job_id;message='No wrapper entry receipt. Check modal dialogs or busy AE. Job may still be queued; do not resubmit.';resubmit_safe=$false};exit 3
        }
        Start-Sleep -Milliseconds 200
    } while ($watch.Elapsed.TotalSeconds -lt $TimeoutSeconds)
    $age=if ($event) { ([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()-$event.at_ms)/1000 } else { $null }
    Emit @{type='result';state= $(if ($event) {'running'} else {'not_started'});job_id=$manifest.job_id;event=$event;event_age_seconds=$age;progress_stale=($event -and $age -ge $StaleSeconds);message='Observation limit reached; AE continues. Use -StatusOnly; no automatic retry.';resubmit_safe=$false}
    exit 4
} catch {
    if ($dispatchAttempted) { Emit @{type='result';state='observer_error';message=$_.Exception.Message;resubmit_safe=$false} }
    else { Emit @{type='result';state='rejected';message=$_.Exception.Message;dispatched=$false} }
    exit 2
}
