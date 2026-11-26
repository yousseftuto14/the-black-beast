<#
  Prépare le paquet AAB pour le Google Play Store (sans rien publier).
  Usage : powershell -ExecutionPolicy Bypass -File scripts\build_aab.ps1
#>
$ErrorActionPreference = 'Stop'

$tools = 'C:\Users\youssef\AppData\Local\Temp\opencode\android'
$root  = Split-Path -Parent $PSScriptRoot
$sdk   = Join-Path $tools 'sdk'

function Step($msg) { Write-Host "`n>>> $msg" -ForegroundColor Cyan }

Step 'Vérification des outils Android'
foreach ($f in @('jdk17.zip','cmdline-tools.zip','gradle.zip')) {
  if (-not (Test-Path (Join-Path $tools $f))) { throw "Archive manquante : $f" }
}
$jdk = (Get-ChildItem (Join-Path $tools 'jdk_extracted') -Directory | Select-Object -First 1).FullName
$env:JAVA_HOME = $jdk
$gradle = (Get-ChildItem (Join-Path $tools 'gradle_extracted') -Directory | Select-Object -First 1).FullName
$env:ANDROID_HOME = $sdk
$env:ANDROID_SDK_ROOT = $sdk
$sdkmanager = Join-Path $sdk 'cmdline-tools\latest\bin\sdkmanager.bat'
& $sdkmanager "--sdk_root=$sdk" 'platform-tools' 'platforms;android-35' 'build-tools;35.0.0' | Out-Host

Step 'Compilation du bundle AAB signé'
& (Join-Path $gradle 'bin\gradle.bat') -p (Join-Path $root 'mobile\android') bundleRelease --no-daemon | Out-Host

$aab = Join-Path $root 'mobile\android\app\build\outputs\bundle\release\app-release.aab'
if (-not (Test-Path $aab)) { throw "AAB introuvable : $aab" }
$version = (Get-Content (Join-Path $root 'mobile\www\version.json') -Raw | ConvertFrom-Json).version
$final = Join-Path $root ("TheBlackBeast-v{0}.aab" -f $version)
Copy-Item $aab $final -Force
Step 'TERMINE — rien n est publie'
Write-Host "AAB : $final"
Write-Host "Taille : $((Get-Item $final).Length) octets"
