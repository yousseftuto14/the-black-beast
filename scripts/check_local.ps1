Write-Host '--- Vérification rapide du projet ---' -ForegroundColor Cyan
if (Get-Command node -ErrorAction SilentlyContinue) {
    Get-ChildItem -Filter '*.js' -ErrorAction SilentlyContinue | Select-Object -First 10 | ForEach-Object { node --check $_.FullName }
}
if (Get-Command python -ErrorAction SilentlyContinue) {
    python -m py_compile (Get-ChildItem -Filter '*.py' -ErrorAction SilentlyContinue | Select-Object -First 10).FullName 2>$null
}
Write-Host 'Vérification terminée.' -ForegroundColor Green
