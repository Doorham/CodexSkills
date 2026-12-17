# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Doorham
# Original developers (in order): GPT-6.1 Sol; Doorham

param(
    [Parameter(Mandatory = $true)]
    [string]$Url
)

$ErrorActionPreference = 'Stop'

$documentUri = $null
if (-not [Uri]::TryCreate($Url, [UriKind]::Absolute, [ref]$documentUri) -or
    $documentUri.Scheme -ne 'https' -or
    $documentUri.Host -notin @('www.volcengine.com', 'docs.volcengine.com')) {
    throw 'Use an HTTPS document URL on www.volcengine.com or docs.volcengine.com.'
}

# Both URL forms identify the same official document API. Resolve the path
# directly instead of relying on a rendered page or maintaining a slug-ID map.
$numericPath = [regex]::Match($documentUri.AbsolutePath, '^/docs/(?<library>\d+)/(?<document>\d+)/?$')
$codePath = [regex]::Match($documentUri.AbsolutePath, '^/docs/(?<library>[A-Za-z][A-Za-z0-9_-]*)/(?:doc/)?(?<document>[^/]+)/?$')

if ($numericPath.Success) {
    $query = 'LibraryID={0}&DocumentID={1}' -f $numericPath.Groups['library'].Value, $numericPath.Groups['document'].Value
}
elseif ($codePath.Success) {
    $libraryCode = [Uri]::EscapeDataString([Uri]::UnescapeDataString($codePath.Groups['library'].Value))
    $documentCode = [Uri]::EscapeDataString([Uri]::UnescapeDataString($codePath.Groups['document'].Value))
    $query = "LibraryCode=$libraryCode&DocumentCode=$documentCode"
}
else {
    throw 'Expected /docs/<library-id>/<document-id>, /docs/<library-code>/<document-code>, or /docs/<library-code>/doc/<document-code>.'
}

$language = 'zh'
$languageMatch = [regex]::Match($documentUri.Query, '(?:^\?|&)lang=(?<value>zh|en)(?:&|$)')
if ($languageMatch.Success) {
    $language = $languageMatch.Groups['value'].Value
}

$apiUrl = "https://docs.volcengine.com/api/doc/getDocDetail?$query"
$apiHeaders = @{
    'User-Agent' = 'Mozilla/5.0'
    'x-language' = $language
}

try {
    $apiResponse = Invoke-RestMethod -Uri $apiUrl -Headers $apiHeaders -TimeoutSec 30
}
catch {
    throw "Official Volcengine document request failed: $($_.Exception.Message)"
}

if ($apiResponse.ResponseMetadata.Error) {
    throw "Volcengine document API error: $($apiResponse.ResponseMetadata.Error.Message)"
}

$markdown = [string]$apiResponse.Result.MDContent
if ([string]::IsNullOrWhiteSpace($markdown)) {
    throw 'The official API returned no Markdown body. Use rendered Copy Full Text or the official PDF fallback; do not treat a JavaScript shell as verified content.'
}

$markdown.Trim()
