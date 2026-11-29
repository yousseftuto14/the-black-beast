$ErrorActionPreference = 'Stop'
# Verifie la chaine complete apres chaque deploiement : manifeste -> APK -> source -> release GitHub -> site github.io.
# Usage : powershell -ExecutionPolicy Bypass -File 00_PILOTAGE\outils\verifier-chaine.ps1
$root = 'C:\Users\youssef\Desktop\dossier complet github'
$src = Join-Path $root '02_THE_GOLDEN_BEAST\source'
$site = Join-Path $root '03_SITE_GITHUB'
$manifestPath = Join-Path $root '00_PILOTAGE\VERSIONS_CENTRALES.json'
$m = [IO.File]::ReadAllText($manifestPath, [Text.Encoding]::UTF8) | ConvertFrom-Json
$b = $m.beast
$fail = 0
function Check([string]$label, [bool]$ok, [string]$detail) {
  if ($ok) { Write-Output ('OK   ' + $label + ' - ' + $detail) }
  else { Write-Output ('FAIL ' + $label + ' - ' + $detail); $script:fail++ }
}

$apk = Join-Path $src $b.apk
Check 'APK local present' (Test-Path -LiteralPath $apk) $b.apk
if (Test-Path -LiteralPath $apk) {
  $sha = (Get-FileHash -LiteralPath $apk -Algorithm SHA256).Hash.ToLowerInvariant()
  $size = (Get-Item -LiteralPath $apk).Length
  Check 'APK SHA-256' ($sha -eq $b.apk_sha256.ToLowerInvariant()) $sha
  Check 'APK taille' ($size -eq [long]$b.apk_taille) ($size.ToString() + ' octets')
}

$vj = [IO.File]::ReadAllText((Join-Path $src 'mobile\www\version.json'), [Text.Encoding]::UTF8) | ConvertFrom-Json
Check 'version.json' (($vj.version -eq $b.version) -and ([int]$vj.build -eq [int]$b.build)) ($vj.version + '/' + $vj.build)
Check 'version.json SHA' ($vj.apkSha256 -eq $b.apk_sha256) $vj.apkSha256
$notice = [IO.File]::ReadAllText((Join-Path $src 'data\notice_id.json'), [Text.Encoding]::UTF8)
Check 'notice_id' ($notice.Contains($b.tag)) $b.tag
$gradle = [IO.File]::ReadAllText((Join-Path $src 'mobile\android\app\build.gradle'), [Text.Encoding]::UTF8)
Check 'build.gradle' ($gradle.Contains('versionCode ' + $b.build)) ('versionCode ' + $b.build)
$appjs = [IO.File]::ReadAllText((Join-Path $src 'mobile\www\js\app.js'), [Text.Encoding]::UTF8)
Check 'app.js version installee' ($appjs.Contains("version: '$($b.version)', build: $($b.build)")) ($b.version + '/' + $b.build)
Check 'app.js option 2 via github.io' ($appjs.Contains('siteDownloadsUrl()')) 'siteDownloadsUrl present'
Check 'app.js aucun repli site' (-not $appjs.Contains('openExternalUrl(githubReleasesUrl())')) 'aucun repli site'
$datajs = [IO.File]::ReadAllText((Join-Path $src 'mobile\www\js\data.js'), [Text.Encoding]::UTF8)
Check 'data.js version' ($datajs.Contains('"version":"' + $b.version + '"')) $b.version

$page = [IO.File]::ReadAllText((Join-Path $site 'site-golden-beast-downloads.html'), [Text.Encoding]::UTF8)
Check 'site version' ($page.Contains($b.version) -and $page.Contains('b' + $b.build)) ($b.version + '/b' + $b.build)
Check 'site SHA-256' ($page.Contains($b.apk_sha256)) $b.apk_sha256
Check 'site lien APK direct' ($page.Contains($b.apk_url)) $b.apk_url
Check 'site conserves b107/b108' ($page.Contains('b108') -and $page.Contains('b107')) 'b108 et b107 presents'

# Controle distant : non bloquant si le reseau ou le quota API est indisponible.
try {
  $rel = Invoke-RestMethod -Uri ('https://api.github.com/repos/yousseftuto14/the-black-beast/releases/tags/' + $b.tag) -TimeoutSec 20
  $asset = @($rel.assets | Where-Object { $_.name -eq $b.apk }) | Select-Object -First 1
  Check 'Release GitHub asset' ($null -ne $asset) $b.apk
  if ($asset) {
    Check 'Release digest distant' ($asset.digest -eq ('sha256:' + $b.apk_sha256)) $asset.digest
    Check 'Release taille distante' ([long]$asset.size -eq [long]$b.apk_taille) ($asset.size.ToString() + ' octets')
  }
} catch { Write-Output ('WARN Release GitHub - verification distante indisponible : ' + $_.Exception.Message) }
try {
  $api = Invoke-RestMethod -Uri 'https://api.github.com/repos/yousseftuto14/the-black-beast/contents/mobile/www/version.json' -TimeoutSec 20
  $rawText = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($api.content))
  $raw = $rawText | ConvertFrom-Json
  Check 'version.json distant' (($raw.version -eq $b.version) -and ([int]$raw.build -eq [int]$b.build)) ($raw.version + '/' + $raw.build)
  Check 'maintenanceMessage distant vide' ([string]::IsNullOrWhiteSpace($raw.maintenanceMessage)) 'vide'
} catch { Write-Output ('WARN version.json distant - verification indisponible : ' + $_.Exception.Message) }

if ($fail -eq 0) { Write-Output 'VERIFIER_CHAINE_OK' } else { Write-Output ('VERIFIER_CHAINE_FAIL=' + $fail); exit 1 }
