# Windows PowerShell 5.1 / PowerShell 7, current desktop user only.
[CmdletBinding()]
param(
 [string]$Clients='Auto', [string]$Kit=$env:SUREHAND_KIT,
 [string]$Library=(Split-Path (Split-Path $PSScriptRoot -Parent) -Parent), [string]$AfterFX, [string]$ClaudeDesktopConfig,
 [switch]$McpOnly, [switch]$SetupOnly, [switch]$NoLaunch, [switch]$SkillsOnly
)
$ErrorActionPreference='Stop'
if(!$SkillsOnly -and !$Kit){throw 'Specify the local tool kit with -Kit.'}
if($McpOnly -and $SkillsOnly){throw 'Choose either McpOnly or SkillsOnly.'}
if(!$env:USERPROFILE -or !$env:APPDATA -or !$env:LOCALAPPDATA){throw 'Run as the Windows desktop user.'}
$profileDir=$env:USERPROFILE
if($env:CLAUDE_CONFIG_DIR -and ![IO.Path]::IsPathRooted($env:CLAUDE_CONFIG_DIR)){throw 'Use an absolute CLAUDE_CONFIG_DIR'}
$claudeHome=if($env:CLAUDE_CONFIG_DIR){$env:CLAUDE_CONFIG_DIR}else{Join-Path $profileDir '.claude'}
$codeFile=if($env:CLAUDE_CONFIG_DIR){Join-Path $claudeHome '.claude.json'}else{Join-Path $profileDir '.claude.json'}
$codexHome=if($env:CODEX_HOME){$env:CODEX_HOME}else{Join-Path $profileDir '.codex'}
$cli=(Get-Command codex.exe -ErrorAction SilentlyContinue | Select-Object -First 1).Source
if(!$cli -and (Get-Command Get-AppxPackage -ErrorAction SilentlyContinue)){
 $app=Get-AppxPackage -Name OpenAI.Codex | Select-Object -First 1
 if($app){$cli=Join-Path $app.InstallLocation 'app/resources/codex.exe'}
}
$want=@($Clients -split ',' | ForEach-Object {$_.Trim()} | Select-Object -Unique)
foreach($c in $want){if($c -notin 'Auto','Codex','ClaudeCode','ClaudeDesktop'){throw "Unknown client: $c"}}
if($want -contains 'Auto' -and $want.Count -ne 1){throw 'Do not combine Auto with client names.'}
$auto=$want -contains 'Auto'
$useCodex=($want -contains 'Codex') -or ($auto -and ($cli -or (Test-Path "$codexHome/config.toml")))
$useCode=($want -contains 'ClaudeCode') -or ($auto -and ((Test-Path -LiteralPath $codeFile) -or (Get-Command claude -ErrorAction SilentlyContinue) -or (Test-Path "$claudeHome/projects")))
$problems=[Collections.Generic.List[string]]::new()
function Add-SetupIssue([string]$Message){$problems.Add($Message); Write-Warning $Message}
$desktopDetected=$false
if(($auto -or $want -contains 'ClaudeDesktop') -and !$SkillsOnly){
 if(!$ClaudeDesktopConfig){
  $dirs=@("$env:APPDATA/Claude") + @(Get-ChildItem "$env:LOCALAPPDATA/Claude-Data/claude_*" -Directory -ErrorAction SilentlyContinue | ForEach-Object {$_.FullName}) + @(Get-ChildItem "$env:LOCALAPPDATA/Packages/Claude_*/LocalCache/Roaming/Claude" -Directory -ErrorAction SilentlyContinue | ForEach-Object {$_.FullName})
  $existing=@()
  $active=@()
  foreach($d in $dirs){
   if(!(Test-Path -LiteralPath $d -PathType Container)){continue}
   $desktopDetected=$true
   if(Get-ChildItem -LiteralPath $d -Force -Filter '.user-data-left*'){continue}
   $f=Join-Path $d 'claude_desktop_config.json'
   if(Test-Path -LiteralPath $f){$existing+=$f}
   elseif((Test-Path "$d/Preferences") -or (Test-Path "$d/config.json") -or (Test-Path "$d/logs")){$active+=$f}
  }
  if($existing.Count -eq 1 -and !$active.Count){$ClaudeDesktopConfig=$existing[0]}
  elseif(!$existing.Count -and $active.Count -eq 1){$ClaudeDesktopConfig=$active[0]}
 }
 if(!$ClaudeDesktopConfig -and ($desktopDetected -or !$auto) -and !$SkillsOnly){Add-SetupIssue 'Claude Desktop: active profile unresolved. Locate via Settings > Developer > Edit Config, then pass -ClaudeDesktopConfig. No profile guessed.'}
}
$useDesktop=($auto -or $want -contains 'ClaudeDesktop') -and !!$ClaudeDesktopConfig
if($useDesktop -and ((Split-Path $ClaudeDesktopConfig -Leaf) -ne 'claude_desktop_config.json' -or !(Test-Path -LiteralPath (Split-Path $ClaudeDesktopConfig) -PathType Container))){throw 'Invalid Claude Desktop configuration location.'}
if(!$useCodex -and !$useCode -and !$useDesktop){throw 'No supported client detected. Check client installation and profile.'}

function Copy-MissingSkills([string]$Root){
 foreach($name in 'surehand-ae','surehand-ae-delivery','surehand-ae-safe-restructure','surehand-ae-timing-layout','ae-character-lighting','ae-puppet-animation'){
  $src=Get-Item -LiteralPath (Join-Path $Library $name)
  $dest=Join-Path $Root $name
  if(!(Test-Path "$($src.FullName)/SKILL.md")){throw "Missing source entry: $name"}
  $added=0; $kept=0
  $files=Get-ChildItem -LiteralPath $src.FullName -Recurse -File | Sort-Object @{Expression={$_.Name -eq 'SKILL.md'}}
  foreach($file in $files){
   $relative=$file.FullName.Substring($src.FullName.Length+1)
   $to=Join-Path $dest $relative
   if(Test-Path -LiteralPath $to){
    if((Get-FileHash -LiteralPath $to).Hash -ne (Get-FileHash -LiteralPath $file.FullName).Hash){
     $kept++; Write-Output "PRESERVED $to"
    }
    continue
   }
   [IO.Directory]::CreateDirectory((Split-Path $to)) | Out-Null
   [IO.File]::Copy($file.FullName,$to,$false)
   if((Get-FileHash -LiteralPath $to).Hash -ne (Get-FileHash -LiteralPath $file.FullName).Hash){throw "Copy mismatch: $to"}
   $added++
  }
  Write-Output "SKILL $dest added=$added localDifferences=$kept"
 }
}
if(!$McpOnly){
 if($useCodex){Copy-MissingSkills (Join-Path $profileDir '.agents/skills')}
 if($useCode){Copy-MissingSkills (Join-Path $claudeHome 'skills')}
}
if($SkillsOnly){return}

$services=@{}
$registerCodex=$false
if($useCodex){
 try {
  if(!$cli -or !(Test-Path -LiteralPath $cli)){throw 'Codex CLI unavailable'}
  $list=& $cli mcp list --json
  if($LASTEXITCODE -or !(($list -join '').Trim().StartsWith('['))){throw 'Cannot read Codex MCP registry'}
  $rows=ConvertFrom-Json -InputObject ($list -join [Environment]::NewLine)
  $items=@($rows | Where-Object {$_.name -eq 'surehand-ae'})
  if($items.Count){
   $s=$items[0]
   if(!$s.enabled -or $s.transport.type -ne 'stdio'){throw 'Disabled or custom registration preserved'}
   $services['Codex']=$s.transport
  }else{$registerCodex=$true}
 }catch{Add-SetupIssue "Codex: $($_.Exception.Message)"}
}
$claudeFiles=@{}
if($useCode){$claudeFiles['ClaudeCode']=$codeFile}
if($useDesktop){$claudeFiles['ClaudeDesktop']=$ClaudeDesktopConfig}
foreach($id in @($claudeFiles.Keys)){
 $f=$claudeFiles[$id]
 if(Test-Path -LiteralPath $f){
  try{
   $j=Get-Content -LiteralPath $f -Raw -Encoding UTF8 | ConvertFrom-Json
   if($null -ne $j.mcpServers -and $null -ne $j.mcpServers.PSObject.Properties['surehand-ae']){
    $services[$id]=$j.mcpServers.'surehand-ae'
    if(!$services[$id]){throw 'Invalid registration'}
   }
  }catch{Add-SetupIssue "$id config unreadable or invalid. Preserved $f";$claudeFiles.Remove($id)}
 }
}
function Test-FilePair($NodePath,$ScriptPath){
 return ($NodePath -and $ScriptPath -and [IO.Path]::IsPathRooted($NodePath) -and [IO.Path]::IsPathRooted($ScriptPath) -and
  (Split-Path $NodePath -Leaf) -eq 'node.exe' -and (Split-Path $ScriptPath -Leaf) -eq 'surehand-ae.mjs' -and
  (Test-Path -LiteralPath $NodePath -PathType Leaf) -and (Test-Path -LiteralPath $ScriptPath -PathType Leaf))
}
$matched=0
$node=$null; $server=$null
foreach($id in @('Codex','ClaudeCode','ClaudeDesktop')){
 if(!$services.ContainsKey($id)){continue}
 $s=$services[$id]
 if(($id -ne 'Codex' -and $s.type -and $s.type -ne 'stdio') -or $s.disabled -or $s.args.Count -ne 1 -or !(Test-FilePair $s.command $s.args[0]) -or $s.cwd -or $s.env_vars -or ($s.env -and @($s.env.PSObject.Properties).Count)){
  Add-SetupIssue "$id has a custom, disabled or broken entry. Preserved it. Inspect that client separately."
  continue
 }
 if(!$node){$node=$s.command;$server=$s.args[0]}
 if($node -ne $s.command -or $server -ne $s.args[0]){Add-SetupIssue "$id points to another runtime. Preserved it; verify separately."}
 else{$matched++;Write-Output "EXISTING $id"}
}
$module=Join-Path $env:LOCALAPPDATA 'video-upscale-remix/mcp/ae'
if(!$node -and (Test-FilePair "$profileDir/.surehand/node/node.exe" "$profileDir/.surehand/ae/server/surehand-ae.mjs")){
 $node="$profileDir\.surehand\node\node.exe"; $server="$profileDir\.surehand\ae\server\surehand-ae.mjs"
}
if(!$node -and (Test-Path "$module/current.txt")){
 $rt=[IO.File]::ReadAllText("$module/current.txt").Trim()
 if(Test-FilePair "$rt/node.exe" "$rt/ae/surehand-ae.mjs"){$node="$rt\node.exe";$server="$rt\ae\surehand-ae.mjs"}
}
$panel=Join-Path $env:APPDATA 'Adobe/CEP/extensions/com.aemcp'
$panelOK=(Test-Path "$panel/CSXS/manifest.xml") -and (Test-Path "$panel/bridge.html") -and (Test-Path "$panel/js/bridge-core.js")
if(!$matched -and !$registerCodex -and !@($claudeFiles.Keys | Where-Object {!$services.ContainsKey($_)}).Count){throw 'No available client. No deployment attempted.'}
if((Test-Path "$profileDir/.aemcp") -and !(Test-Path "$profileDir/.surehand/ae/config.json")){throw 'Legacy AE MCP found. Check migration and preserve its configuration first.'}
if($panelOK -and !(Test-Path "$profileDir/.surehand/ae/config.json")){
 # The first service start can regenerate the extension. Only permit this for a matching, complete kit panel.
 if(!(Test-Path "$Kit/Install-MCP.ps1")){throw 'Verify the existing CEP panel before first use.'}
 $panelOK=$false
}
if(!$node -or !$panelOK){
 if(!(Test-Path "$Kit/Install-MCP.ps1")){throw 'Missing offline kit. Pass -Kit with the AE offline package directory.'}
 & "$Kit/Install-MCP.ps1" -Component AE -DeployOnly
 if(!$node){
  $rt=[IO.File]::ReadAllText("$module/current.txt").Trim()
  $node="$rt\node.exe";$server="$rt\ae\surehand-ae.mjs"
 }
}
if(!(Test-FilePair $node $server)){throw 'Runtime verification failed'}
$protectPanel=$false
if($panelOK -and (Test-Path "$profileDir/.surehand/ae/config.json")){
 # Inspection must not let the service silently refresh an existing panel.
 $protectPanel=$true
}
Write-Output "RUNTIME $node | $server"

$helper=Join-Path $PSScriptRoot 'setup-ae.mjs'
& $node $helper tools $server $protectPanel
if($LASTEXITCODE){throw 'Tools check failed. No client entries added.'}
$verified=0
if($registerCodex){
 try{
  $cfg=Join-Path $codexHome 'config.toml'
  if(Test-Path -LiteralPath $cfg){
   $bak=$cfg+'.before-surehand-'+[guid]::NewGuid().ToString('N')+'.bak'
   [IO.File]::Copy($cfg,$bak,$false)
   Write-Output "BACKUP $bak"
  }
  $latest=& $cli mcp list --json
  if($LASTEXITCODE -or !(($latest -join '').Trim().StartsWith('['))){throw 'Cannot confirm current registry'}
  $lastList=ConvertFrom-Json -InputObject ($latest -join [Environment]::NewLine)
  if($lastList | Where-Object {$_.name -eq 'surehand-ae'}){throw 'Entry appeared while registering. Rerun to inspect.'}
  & $cli mcp add surehand-ae -- $node $server
  if($LASTEXITCODE){throw 'Registration failed'}
  $check=& $cli mcp get surehand-ae --json
  if($LASTEXITCODE){throw 'Readback failed'}
  $item=$check -join [Environment]::NewLine | ConvertFrom-Json
  if(!$item.enabled -or $item.transport.command -ne $node -or $item.transport.args[0] -ne $server){throw 'Unexpected registration'}
  Write-Output 'REGISTERED Codex'
  $verified++
 }catch{Add-SetupIssue "Codex: $($_.Exception.Message)"}
}
foreach($id in $claudeFiles.Keys){
 if($services.ContainsKey($id)){continue}
 $f=$claudeFiles[$id]
 try{
  [IO.Directory]::CreateDirectory((Split-Path $f)) | Out-Null
  & $node $helper $id $server $f
  if($LASTEXITCODE){throw 'Registration failed. Recheck profile before retry.'}
  $verified++
 }catch{Add-SetupIssue "$id registration incomplete: $($_.Exception.Message)"}
}
$verified+=$matched
function Confirm-AEDesktop {
 $session=(Get-Process -Id $PID).SessionId
 $gate=[Threading.Mutex]::new($false,"Local\SurehandAESetup-$session")
 $locked=$false
 try{
  if($env:SUREHAND_AE_BRIDGE_PORT -or $env:SUREHAND_AE_INSTANCE -or $env:AEMCP_BRIDGE_PORT -or $env:AEMCP_INSTANCE){throw 'An instance override is active. Check the intended desktop before testing the default route.'}
  $locked=$gate.WaitOne(0)
  if(!$locked){throw 'Another setup is checking AE. Do not launch twice.'}
  $desktop=$false
  $uncertain=$false
  foreach($proc in @(Get-CimInstance Win32_Process -Filter "Name='AfterFX.exe' AND SessionId=$session")){
   $parent=Get-Process -Id $proc.ParentProcessId -ErrorAction SilentlyContinue
   $window=Get-Process -Id $proc.ProcessId -ErrorAction SilentlyContinue
   if($window.MainWindowHandle -and $window.MainWindowTitle){$desktop=$true;continue}
   if($parent.ProcessName -eq 'dynamiclinkmanager' -and $parent.StartTime -le $proc.CreationDate){continue}
   if($proc.CommandLine -match '(?i)(?:^|\s)-(?:re|renderengine)(?:\s|$)'){continue}
   $uncertain=$true
  }
  if(!$desktop -and !$uncertain -and !$NoLaunch){
   if(!$AfterFX){
    $paths=@(Get-ChildItem "$env:ProgramFiles/Adobe/Adobe After Effects */Support Files/AfterFX.exe" -File -ErrorAction SilentlyContinue | ForEach-Object {$_.FullName})
    foreach($key in @('HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\AfterFX.exe','HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\AfterFX.exe')){
     if(Test-Path $key){$v=(Get-Item $key).GetValue(''); if($v -and (Test-Path -LiteralPath $v)){$paths+=$v}}
    }
    $paths=@($paths | Sort-Object -Unique)
    if($paths.Count -ne 1){throw 'No unique desktop executable. Resolve installed shortcut/version and pass -AfterFX.'}
    $AfterFX=$paths[0]
   }
   if((Split-Path $AfterFX -Leaf) -ne 'AfterFX.exe' -or !(Test-Path -LiteralPath $AfterFX -PathType Leaf)){throw 'Invalid AfterFX path'}
   Write-Output "START desktop $AfterFX"
   Start-Process -FilePath $AfterFX -WorkingDirectory (Split-Path $AfterFX) -WindowStyle Normal
  }elseif(!$desktop -and !$uncertain -and $NoLaunch){throw 'Desktop absent. Launch suppressed.'}
  else{Write-Output 'REUSE existing or starting desktop. No launch.'}
  $until=[datetime]::UtcNow.AddSeconds(100)
  do{
   $fresh=Get-ChildItem "$profileDir/.surehand/ae/instances/*.json" -ErrorAction SilentlyContinue | Where-Object {$_.LastWriteTimeUtc -gt [datetime]::UtcNow.AddSeconds(-20)}
   if($fresh){break}
   Start-Sleep -Seconds 2
  }while([datetime]::UtcNow -lt $until)
  & $node $helper status $server $protectPanel
  if($LASTEXITCODE){throw 'ae_status failed. Inspect desktop, extensions, permissions and any pending dialog. Do not force restart.'}
 }finally{if($locked){$gate.ReleaseMutex()};$gate.Dispose()}
}
if(!$verified){throw 'No verified client registration. Inspect preserved entries.'}
if($SetupOnly){Write-Output 'SETUP ONLY. No desktop check requested.'}
else{Confirm-AEDesktop}
if($problems.Count){throw "Partial setup: $($problems -join ' | ')"}
Write-Output 'Registry checks complete. Check the tools in each loaded client separately.'
