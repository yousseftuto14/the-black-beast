$ErrorActionPreference = 'Stop'
# Weekly control: local checks + full deployment chain + live GitHub release and github.io pages.
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File 00_PILOTAGE\outils\controle_hebdo.ps1
$root = 'C:\Users\youssef\Desktop\dossier complet github'
$src = Join-Path $root '02_THE_GOLDEN_BEAST\source'
$pilot = Join-Path $root '00_PILOTAGE'
$m = [IO.File]::ReadAllText((Join-Path $pilot 'VERSIONS_CENTRALES.json'), [Text.Encoding]::UTF8) | ConvertFrom-Json
$b = $m.beast
$tag = $b.tag
$sha = $b.apk_sha256
$ver = $b.version
$build = $b.build
$apkName = $b.apk
$report = Join-Path $pilot 'RAPPORT_CONTROLE_HEBDO.md'
$lines = New-Object System.Collections.Generic.List[string]
$fail = 0
function Note([string]$level, [string]$label, [string]$detail) {
  $line = ('{0} {1} | {2} | {3}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $level, $label, $detail)
  Write-Output $line
  $script:lines.Add($line)
  if ($level -eq 'FAIL') { $script:fail++ }
}

# 1. Local validation
Set-Location $src
& npm run check | Out-Null
Note $(if ($LASTEXITCODE -eq 0) { 'OK' } else { 'FAIL' }) 'npm run check' ("code=" + $LASTEXITCODE)

# 2. Full chain (manifest, APK SHA/size, sources, local generated site, release API, remote version.json)
$chainOut = & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $pilot 'outils\verifier-chaine.ps1') 2>&1 | Out-String
$chainOk = $chainOut.Contains('VERIFIER_CHAINE_OK')
Note $(if ($chainOk) { 'OK' } else { 'FAIL' }) 'verifier-chaine' $(if ($chainOk) { 'OK' } else { $chainOut.Trim() })

# 3. Live github.io pages
$pages = @{
  'golden-beast-downloads.html' = @($ver, ('b' + $build), $sha)
  'cv.html' = @($ver, ('build ' + $build))
  'the-golden-beast.html' = @($ver, ('b' + $build))
}
foreach ($name in $pages.Keys) {
  try {
    $resp = Invoke-WebRequest -UseBasicParsing -Uri ('https://yousseftuto14.github.io/' + $name) -TimeoutSec 30
    $body = $resp.Content
    $missing = @($pages[$name] | Where-Object { -not $body.Contains($_) })
    Note $(if ($resp.StatusCode -eq 200 -and $missing.Count -eq 0) { 'OK' } else { 'FAIL' }) ('live site ' + $name) ('status=' + $resp.StatusCode + ' missing=' + ($missing -join ','))
  } catch {
    Note 'FAIL' ('live site ' + $name) $_.Exception.Message
  }
}

# 4. Live GitHub release and direct APK asset
try {
  $rel = Invoke-WebRequest -UseBasicParsing -Uri ('https://github.com/yousseftuto14/the-black-beast/releases/tag/' + $tag) -TimeoutSec 30
  $body = $rel.Content
  $missing = @((@($tag, $ver, $sha, $apkName)) | Where-Object { -not $body.Contains($_) })
  Note $(if ($rel.StatusCode -eq 200 -and $missing.Count -eq 0) { 'OK' } else { 'FAIL' }) 'live release page' ('status=' + $rel.StatusCode + ' missing=' + ($missing -join ','))
} catch {
  Note 'FAIL' 'live release page' $_.Exception.Message
}
try {
  $assetUrl = $b.apk_url
  $req = [System.Net.HttpWebRequest]::Create($assetUrl)
  $req.Method = 'HEAD'
  $req.AllowAutoRedirect = $true
  $req.Timeout = 30000
  $resp = [System.Net.HttpWebResponse]$req.GetResponse()
  Note $(if ([int]$resp.StatusCode -eq 200) { 'OK' } else { 'FAIL' }) 'live APK asset' ('status=' + [int]$resp.StatusCode)
  $resp.Close()
} catch {
  Note 'FAIL' 'live APK asset' $_.Exception.Message
}

$result = if ($fail -eq 0) { 'CONTROLE_HEBDO_OK' } else { 'CONTROLE_HEBDO_FAIL=' + $fail }
Note $(if ($fail -eq 0) { 'OK' } else { 'FAIL' }) 'result' $result
$header = '# Controle hebdomadaire - chaine The Golden Beast' + [Environment]::NewLine + [Environment]::NewLine
if (-not (Test-Path -LiteralPath $report)) { [IO.File]::WriteAllText($report, $header, [Text.UTF8Encoding]::new($false)) }
[IO.File]::AppendAllText($report, ($lines -join [Environment]::NewLine) + [Environment]::NewLine + '---' + [Environment]::NewLine, [Text.UTF8Encoding]::new($false))
if ($fail -ne 0) { exit 1 }
