<#
  Compile l'APK Clash Intelligence depuis les outils Android téléchargés.
  Usage : powershell -ExecutionPolicy Bypass -File scripts\build_apk.ps1
  Verif sans compilation : ... -File scripts\build_apk.ps1 -DryRun
  Le build de mobile/www/version.json est propage dans versionCode avant Gradle.
#>
param(
  [switch]$DryRun
)

$ErrorActionPreference = 'Stop'

$tools = 'C:\Users\youssef\AppData\Local\Temp\opencode\android'
$root  = Split-Path -Parent $PSScriptRoot
$sdk   = Join-Path $tools 'sdk'

function Step($msg) { Write-Host "`n>>> $msg" -ForegroundColor Cyan }

Step 'Synchronisation de la version native (source : version.json)'
$manifestPath = Join-Path $root 'mobile\www\version.json'
$manifest = Get-Content $manifestPath -Raw | ConvertFrom-Json
$version = [string]$manifest.version
$build = [int]$manifest.build
$metaPath = Join-Path $root 'data\last_apk_build.json'
if (-not $DryRun -and (Test-Path $metaPath)) {
    $prev = Get-Content $metaPath -Raw | ConvertFrom-Json
    if ($build -le [int]$prev.build) { throw "Build non superieur : $build <= $($prev.build). Incrementez version/build avant compilation." }
    try {
        if ([version]$version -le [version]$prev.version) { throw "Version non superieure : $version <= $($prev.version)." }
    } catch { }
}
if ($DryRun) {
  Write-Host "Version APK : $version / build $build (progression non controlee en dry-run)"
} else {
  Write-Host "Version APK : $version / build $build (superieur au precedent)"
}

$gradlePath = Join-Path $root 'mobile\android\app\build.gradle'
if (-not (Test-Path $gradlePath)) { throw "Gradle introuvable : $gradlePath" }
$gradleContent = [System.IO.File]::ReadAllText($gradlePath)
if ($gradleContent -notmatch '(?m)^[ \t]*versionCode[ \t]+\d+') {
  throw "versionCode introuvable dans $gradlePath"
}
$replacement = '${1}' + $build
$updatedContent = [regex]::Replace($gradleContent, '(?m)^([ \t]*versionCode[ \t]+)\d+', $replacement)
if ($updatedContent -ne $gradleContent) {
  [System.IO.File]::WriteAllText($gradlePath, $updatedContent, (New-Object System.Text.UTF8Encoding $false))
}
Write-Host "  versionCode Gradle = $build (synchronise depuis version.json)"

if ($DryRun) {
  Step 'DRY-RUN TERMINE - aucun outil telecharge, aucun APK compile ou signe'
  return
}

Step 'Vérification des archives'
foreach ($f in @('jdk17.zip','cmdline-tools.zip','gradle.zip')) {
  $p = Join-Path $tools $f
  if (-not (Test-Path $p)) { throw "Archive manquante : $p" }
  Write-Host "  $f : $((Get-Item $p).Length) octets"
}

Step 'Extraction du JDK'
if (-not (Test-Path (Join-Path $tools 'jdk_extracted'))) {
  Expand-Archive -Path (Join-Path $tools 'jdk17.zip') -DestinationPath (Join-Path $tools 'jdk_extracted') -Force
}
$jdk = (Get-ChildItem (Join-Path $tools 'jdk_extracted') -Directory | Select-Object -First 1).FullName
$env:JAVA_HOME = $jdk
Write-Host "  JAVA_HOME = $jdk"

Step 'Extraction de Gradle'
if (-not (Test-Path (Join-Path $tools 'gradle_extracted'))) {
  Expand-Archive -Path (Join-Path $tools 'gradle.zip') -DestinationPath (Join-Path $tools 'gradle_extracted') -Force
}
$gradle = (Get-ChildItem (Join-Path $tools 'gradle_extracted') -Directory | Select-Object -First 1).FullName
Write-Host "  Gradle = $gradle"

Step 'Installation du SDK Android'
if (-not (Test-Path (Join-Path $sdk 'cmdline-tools\latest\bin\sdkmanager.bat'))) {
  $tmp = Join-Path $tools 'sdk_tmp'
  Expand-Archive -Path (Join-Path $tools 'cmdline-tools.zip') -DestinationPath $tmp -Force
  $cli = Get-ChildItem $tmp -Directory -Recurse -Filter 'cmdline-tools' | Select-Object -First 1
  New-Item -ItemType Directory -Force -Path (Join-Path $sdk 'cmdline-tools') | Out-Null
  $dest = Join-Path $sdk 'cmdline-tools\latest'
  if (Test-Path $dest) { Remove-Item $dest -Recurse -Force }
  Move-Item $cli.FullName $dest
}
$env:ANDROID_HOME = $sdk
$env:ANDROID_SDK_ROOT = $sdk

$licenses = Join-Path $sdk 'licenses'
New-Item -ItemType Directory -Force -Path $licenses | Out-Null
@('8933bad161af4178b1185d1a37fbf41ea5269c55',
  'd56f5187479451eabf01fb78af6dfcb131a6481e',
  '24333f8a63b6825ea9c5514f83c2829b004d1fee') | Set-Content (Join-Path $licenses 'android-sdk-license') -Encoding ASCII
Set-Content (Join-Path $licenses 'android-sdk-preview-license') '84831b9409646a918e30573bab4c9c91346d8abd' -Encoding ASCII

$sdkmanager = Join-Path $sdk 'cmdline-tools\latest\bin\sdkmanager.bat'
& $sdkmanager "--sdk_root=$sdk" 'platform-tools' 'platforms;android-35' 'build-tools;35.0.0' | Out-Host

Step 'Compilation de l APK (release signe avec la cle officielle)'
& (Join-Path $gradle 'bin\gradle.bat') -p (Join-Path $root 'mobile\android') assembleRelease --no-daemon | Out-Host
if ($LASTEXITCODE -ne 0) { throw "Compilation Gradle a echoue (code $LASTEXITCODE) - aucun APK copie." }

$apk = Join-Path $root 'mobile\android\app\build\outputs\apk\release\app-release.apk'
if (-not (Test-Path $apk)) { throw "APK introuvable : $apk" }

$final = Join-Path $root ("ClashIntelligence-v{0}-b{1}.apk" -f $version, $build)
Copy-Item $apk $final -Force
$sha = (Get-FileHash $final -Algorithm SHA256).Hash.ToLower()
$meta = @{
    version = $version
    build = $build
    file = [System.IO.Path]::GetFileName($final)
    sha256 = $sha
    size = (Get-Item $final).Length
    builtAt = (Get-Date).ToString('s')
}
[System.IO.File]::WriteAllText($metaPath, ($meta | ConvertTo-Json), (New-Object System.Text.UTF8Encoding $false))
Step 'TERMINE'
Write-Host "APK : $final"
Write-Host "Taille : $($meta.size) octets"
Write-Host "SHA256 : $sha"
