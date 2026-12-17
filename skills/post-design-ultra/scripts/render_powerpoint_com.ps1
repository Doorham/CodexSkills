param(
    [Parameter(Mandatory = $true)][string]$InputPptx,
    [Parameter(Mandatory = $true)][string]$OutputDirectory,
    [string]$PdfPath,
    [ValidateRange(10, 600)][int]$TimeoutSeconds = 120
)

$ErrorActionPreference = 'Stop'
$inputResolved = (Resolve-Path -LiteralPath $InputPptx).Path
$outputResolved = [System.IO.Path]::GetFullPath($OutputDirectory)
New-Item -ItemType Directory -Force -Path $outputResolved | Out-Null
if ($PdfPath) {
    $pdfResolved = [System.IO.Path]::GetFullPath($PdfPath)
    New-Item -ItemType Directory -Force -Path ([System.IO.Path]::GetDirectoryName($pdfResolved)) | Out-Null
} else {
    $pdfResolved = $null
}

$baseline = @(Get-Process -Name POWERPNT -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Id)
if ($baseline.Count -gt 0) {
    [pscustomobject]@{
        status = 'SKIPPED'
        reason = 'A PowerPoint process was already open; COM rendering was not started to avoid interfering with the user session.'
        existingPowerPointPids = $baseline
    } | ConvertTo-Json -Depth 4
    exit 3
}

$job = Start-Job -ArgumentList $inputResolved, $outputResolved, $pdfResolved -ScriptBlock {
    param($inputPath, $outputPath, $pdfOutput)
    $ErrorActionPreference = 'Stop'
    $app = $null
    $presentation = $null
    try {
        $app = New-Object -ComObject PowerPoint.Application
        # Current PowerPoint builds reject Visible=0. The presentation itself is
        # still opened with WithWindow=0, and the outer guard refuses to run
        # when any user PowerPoint process already exists.
        $app.Visible = -1
        $app.DisplayAlerts = 1
        $presentation = $app.Presentations.Open($inputPath, -1, 0, 0)
        $presentation.Export($outputPath, 'PNG', 1920, 1080)
        if ($pdfOutput) {
            $presentation.SaveAs($pdfOutput, 32)
        }
        [pscustomobject]@{
            status = 'PASS'
            input = $inputPath
            outputDirectory = $outputPath
            pdf = $pdfOutput
            slideCount = $presentation.Slides.Count
        }
    } finally {
        if ($presentation) {
            try { $presentation.Close() } catch {}
            [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($presentation)
        }
        if ($app) {
            try { $app.Quit() } catch {}
            [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($app)
        }
        [GC]::Collect()
        [GC]::WaitForPendingFinalizers()
    }
}

$completed = Wait-Job -Job $job -Timeout $TimeoutSeconds
try {
    if (-not $completed) {
        Stop-Job -Job $job -ErrorAction SilentlyContinue
        $newPids = @(Get-Process -Name POWERPNT -ErrorAction SilentlyContinue | Where-Object { $baseline -notcontains $_.Id } | Select-Object -ExpandProperty Id)
        foreach ($pidToStop in $newPids) {
            Stop-Process -Id $pidToStop -Force -ErrorAction SilentlyContinue
        }
        [pscustomobject]@{
            status = 'TIMEOUT'
            timeoutSeconds = $TimeoutSeconds
            terminatedAutomationPids = $newPids
        } | ConvertTo-Json -Depth 4
        exit 2
    }
    $result = Receive-Job -Job $job -ErrorAction Stop
    $result | ConvertTo-Json -Depth 5
} finally {
    Remove-Job -Job $job -Force -ErrorAction SilentlyContinue
    Start-Sleep -Milliseconds 250
    $leftovers = @(Get-Process -Name POWERPNT -ErrorAction SilentlyContinue | Where-Object { $baseline -notcontains $_.Id })
    foreach ($process in $leftovers) {
        Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
    }
}
