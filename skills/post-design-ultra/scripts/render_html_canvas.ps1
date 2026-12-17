param(
    [Parameter(Mandatory = $true)][string]$InputHtml,
    [Parameter(Mandatory = $true)][string]$OutputPng,
    [string]$OutputPdf,
    [ValidateRange(0, 999)][int]$Slide = 0,
    [ValidateRange(320, 8192)][int]$Width = 1920,
    [ValidateRange(240, 8192)][int]$Height = 1080,
    [ValidateRange(5, 180)][int]$TimeoutSeconds = 60,
    [ValidateSet('required', 'optional', 'off')][string]$PreflightMode = 'required'
)

$ErrorActionPreference = 'Stop'
$html = (Resolve-Path -LiteralPath $InputHtml).Path
$png = [System.IO.Path]::GetFullPath($OutputPng)
New-Item -ItemType Directory -Force -Path ([System.IO.Path]::GetDirectoryName($png)) | Out-Null
$candidates = @(
    'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
    'C:\Program Files\Google\Chrome\Application\chrome.exe',
    'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe'
)
$browser = $candidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $browser) { throw 'A supported Chromium browser executable was not found.' }
$url = ([System.Uri]$html).AbsoluteUri
if ($Slide -gt 0) { $url = "$url`?slide=$Slide" }

function ConvertTo-BrowserArgument {
    param(
        [Parameter(Mandatory = $true)][AllowEmptyString()][string]$Argument
    )
    if ($Argument.Contains('"')) {
        throw 'Browser arguments containing a double quote are not supported.'
    }
    if ($Argument.Length -eq 0 -or $Argument -match '\s') {
        return '"' + $Argument + '"'
    }
    return $Argument
}

function Invoke-BrowserProcess {
    param(
        [Parameter(Mandatory = $true)][string]$FilePath,
        [Parameter(Mandatory = $true)][string[]]$ArgumentList,
        [Parameter(Mandatory = $true)][string]$Operation
    )

    $startInfo = New-Object System.Diagnostics.ProcessStartInfo
    $startInfo.FileName = $FilePath
    $startInfo.Arguments = (($ArgumentList | ForEach-Object { ConvertTo-BrowserArgument $_ }) -join ' ')
    $startInfo.UseShellExecute = $false
    $startInfo.CreateNoWindow = $true
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true

    $browserProcess = New-Object System.Diagnostics.Process
    $browserProcess.StartInfo = $startInfo
    if (-not $browserProcess.Start()) {
        throw "$Operation could not start the browser process."
    }

    $stdoutTask = $browserProcess.StandardOutput.ReadToEndAsync()
    $stderrTask = $browserProcess.StandardError.ReadToEndAsync()
    if (-not $browserProcess.WaitForExit($TimeoutSeconds * 1000)) {
        Stop-Process -Id $browserProcess.Id -Force -ErrorAction SilentlyContinue
        throw "$Operation timed out after $TimeoutSeconds seconds."
    }
    $browserProcess.WaitForExit()
    $stdout = $stdoutTask.GetAwaiter().GetResult()
    $stderr = $stderrTask.GetAwaiter().GetResult()
    $exitCode = $browserProcess.ExitCode
    if ($exitCode -ne 0) {
        $details = $stderr.Trim()
        if ($details.Length -gt 2000) { $details = $details.Substring($details.Length - 2000) }
        if ($details) {
            throw "$Operation failed with exit code ${exitCode}: $details"
        }
        throw "$Operation failed with exit code $exitCode."
    }

    return [pscustomobject]@{stdout = $stdout; stderr = $stderr; exitCode = $exitCode}
}

$preflight = [pscustomobject]@{status = 'OFF'; slide = $Slide; outside = @()}
if ($PreflightMode -ne 'off') {
    $dumpArgs = @(
        '--headless=new', '--disable-gpu', '--hide-scrollbars',
        '--allow-file-access-from-files', '--virtual-time-budget=5000',
        "--window-size=$Width,$Height", '--dump-dom', $url
    )
    $dumpResult = Invoke-BrowserProcess -FilePath $browser -ArgumentList $dumpArgs -Operation 'HTML preflight'
    $match = [regex]::Match($dumpResult.stdout, 'PREFLIGHT:(\{[^<]*\})')
    if (-not $match.Success) {
        $preflight = [pscustomobject]@{status = 'MISSING'; slide = $Slide; outside = @()}
        if ($PreflightMode -eq 'required') {
            throw 'Required PDU preflight marker was not found. Include #preflight-result and rerun.'
        }
    } else {
        $jsonText = [System.Net.WebUtility]::HtmlDecode($match.Groups[1].Value)
        $preflight = $jsonText | ConvertFrom-Json
        if ($preflight.status -ne 'PASS') {
            $details = @($preflight.outside) -join ', '
            throw "HTML overflow preflight failed for slide $($preflight.slide): $details"
        }
    }
}

$args = @('--headless=new', '--disable-gpu', '--hide-scrollbars', "--window-size=$Width,$Height", "--screenshot=$png", $url)
Invoke-BrowserProcess -FilePath $browser -ArgumentList $args -Operation 'HTML screenshot' | Out-Null
if (-not (Test-Path -LiteralPath $png)) { throw 'HTML screenshot did not create the requested PNG.' }

if ($OutputPdf) {
    $pdf = [System.IO.Path]::GetFullPath($OutputPdf)
    New-Item -ItemType Directory -Force -Path ([System.IO.Path]::GetDirectoryName($pdf)) | Out-Null
    $pdfUrl = ([System.Uri]$html).AbsoluteUri
    $pdfArgs = @('--headless=new', '--disable-gpu', '--no-pdf-header-footer', "--print-to-pdf=$pdf", $pdfUrl)
    Invoke-BrowserProcess -FilePath $browser -ArgumentList $pdfArgs -Operation 'HTML PDF export' | Out-Null
    if (-not (Test-Path -LiteralPath $pdf)) { throw 'HTML PDF export did not create the requested PDF.' }
}

[pscustomobject]@{
    status = 'PASS'
    html = $html
    slide = $Slide
    png = $png
    pdf = $OutputPdf
    width = $Width
    height = $Height
    renderer = $browser
    preflight = $preflight
} | ConvertTo-Json -Depth 5
