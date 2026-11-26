$base = 'C:\Users\youssef\AppData\Local\Temp\opencode\android'
$cibles = @(
  @{ Nom = 'jdk17.zip';          Total = 191150540 },
  @{ Nom = 'cmdline-tools.zip';  Total = 153583359 },
  @{ Nom = 'gradle.zip';         Total = 136114148 }
)
while ($true) {
  Clear-Host
  Write-Host '============================================================' -ForegroundColor Cyan
  Write-Host '  SUIVI EN DIRECT - TELECHARGEMENT DES OUTILS ANDROID' -ForegroundColor Cyan
  Write-Host '============================================================' -ForegroundColor Cyan
  $totalRecu = 0
  $totalAttendu = 0
  foreach ($c in $cibles) {
    $p = Join-Path $base $c.Nom
    $size = if (Test-Path $p) { (Get-Item $p).Length } else { 0 }
    $totalRecu += $size
    $totalAttendu += $c.Total
    $pct = [math]::Min(100, [math]::Round(100 * $size / $c.Total, 1))
    $rempli = [int][math]::Round($pct / 2)
    $barre = ('#' * $rempli) + ('.' * (50 - $rempli))
    Write-Host ("`n{0,-20} {1,7:N1} / {2,7:N1} Mo  {3,5:N1}%" -f $c.Nom, ($size / 1MB), ($c.Total / 1MB), $pct)
    Write-Host "  [$barre]"
  }
  $pctGlobal = [math]::Round(100 * $totalRecu / $totalAttendu, 1)
  Write-Host ("`nTOTAL : {0:N1} / {1:N1} Mo  ({2:N1}%)" -f ($totalRecu / 1MB), ($totalAttendu / 1MB), $pctGlobal) -ForegroundColor Yellow
  Write-Host 'Actualisation dans 2 secondes ... (Ctrl+C pour quitter)'
  Start-Sleep -Seconds 2
}
