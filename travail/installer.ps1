# Installe livrables/YW4-FR-traduction-en-cours.zip dans le dossier mods du jeu.
# Sauvegarde d'abord chaque fichier de l'équipe remplacé (une seule fois, jamais écrasé).
Add-Type -AssemblyName System.IO.Compression.FileSystem
$proj = Split-Path -Parent $PSScriptRoot
$mods = "C:\Games\YW4 Recomp\mods\contents"
$bk = "$proj\livrables\sauvegarde-mods-avant-installation"
$z = [IO.Compression.ZipFile]::OpenRead("$proj\livrables\YW4-FR-traduction-en-cours.zip")
$saved = 0; $installed = 0; $ok = 0
$sha = [Security.Cryptography.SHA256]::Create()
foreach ($e in $z.Entries) {
  if (-not $e.FullName.StartsWith('romfs/')) { continue }
  $rel = $e.FullName -replace '/', '\'
  $t = Join-Path $mods $rel; $b = Join-Path $bk $rel
  if ((Test-Path $t) -and -not (Test-Path $b)) { New-Item -ItemType Directory -Force (Split-Path $b) | Out-Null; Copy-Item $t $b; $saved++ }
  New-Item -ItemType Directory -Force (Split-Path $t) | Out-Null
  [IO.Compression.ZipFileExtensions]::ExtractToFile($e, $t, $true); $installed++
  $ms = New-Object IO.MemoryStream; $s = $e.Open(); $s.CopyTo($ms); $s.Close()
  if ([Convert]::ToBase64String($sha.ComputeHash($ms.ToArray())) -eq [Convert]::ToBase64String($sha.ComputeHash([IO.File]::ReadAllBytes($t)))) { $ok++ }
}
$z.Dispose()
"installés : $installed / vérifiés : $ok / fichiers de l'équipe sauvegardés : $saved"
# Images modifiées par nous (crédit sur l'écran « Attention ») : livrables/images_mod/romfs
$img = "$proj\livrables\images_mod\romfs"
if (Test-Path $img) { Get-ChildItem $img -Recurse -File | ForEach-Object { $rel = $_.FullName.Substring($img.Length + 1); $t = Join-Path "$mods\romfs" $rel; $b = Join-Path "$bk\romfs" $rel; if ((Test-Path $t) -and -not (Test-Path $b)) { New-Item -ItemType Directory -Force (Split-Path $b) | Out-Null; Copy-Item $t $b }; Copy-Item $_.FullName $t -Force; "image installée : $rel" } }
# Sans ça, le jeu lit le japonais de ses archives pour les fichiers que la liste de l'équipe ne libère pas
python -X utf8 "$proj\travail\cpk_liste.py" "$mods\romfs" --corriger
