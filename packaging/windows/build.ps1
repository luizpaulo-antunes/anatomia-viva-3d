param(
    [string]$Version = "",
    [switch]$SkipDependencyInstall,
    [switch]$SkipDataPreparation,
    [switch]$SkipTests
)

$ErrorActionPreference = "Stop"
$PSNativeCommandUseErrorActionPreference = $true
$ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $ProjectRoot

if (-not $Version) {
    $Version = python -c "import tomllib; print(tomllib.load(open('pyproject.toml','rb'))['project']['version'])"
}

if (-not $SkipDependencyInstall) {
    python -m pip install --upgrade pip
    python -m pip install -e ".[dev,windows]"
}

if (-not $SkipTests) {
    python -m pytest
}

if (-not $SkipDataPreparation) {
    python -m anatomia_app.zanatomy instalar --destino "data\zanatomy"
    python -m anatomia_app.zanatomy verificar --destino "data\zanatomy"
    python -m anatomia_app.zanatomy otimizar --destino "data\zanatomy"
    @'
from pathlib import Path
from anatomia_app.hra_female import HRA_STRUCTURE_COUNT, load_atlas, lod_cache_path
from anatomia_app.zanatomy import LIGHTWEIGHT_CELL_LIMIT

data = Path("data/zanatomy")
assert lod_cache_path(data, LIGHTWEIGHT_CELL_LIMIT).is_file()
atlas = load_atlas(data, LIGHTWEIGHT_CELL_LIMIT)
assert atlas.structure_count == HRA_STRUCTURE_COUNT
skin, = [atlas.meshes[item.id] for item in atlas.structures if item.is_body_surface]
assert skin.n_cells > 90_000 and skin.n_open_edges == 0
'@ | python -
}

python "tools\build_content_pack.py" --version $Version --output "release"
python -m PyInstaller --noconfirm --clean "packaging\windows\anatomia-viva-3d.spec"

$IsccCandidates = @(
    (Join-Path ${env:ProgramFiles(x86)} "Inno Setup 6\ISCC.exe"),
    (Join-Path $env:ProgramFiles "Inno Setup 6\ISCC.exe"),
    (Join-Path $env:ProgramFiles "Inno Setup 7\ISCC.exe")
)
$Iscc = $IsccCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $Iscc) {
    throw "Inno Setup não encontrado. Instale-o antes de executar este script."
}

& $Iscc "/DAppVersion=$Version" "packaging\windows\installer.iss"

$Setup = Join-Path $ProjectRoot "release\AnatomiaViva3D-Setup-$Version.exe"
$Zip = Join-Path $ProjectRoot "release\AnatomiaViva3D-Windows-$Version.zip"
$StableZip = Join-Path $ProjectRoot "release\AnatomiaViva3D-Windows.zip"
if (-not (Test-Path $Setup)) {
    throw "O instalador esperado não foi criado: $Setup"
}
Compress-Archive -LiteralPath $Setup -DestinationPath $Zip -CompressionLevel Optimal -Force
Copy-Item -LiteralPath $Zip -Destination $StableZip -Force

Write-Host ""
Write-Host "Pacote Windows criado: $Zip"
Write-Host "Link estável criado: $StableZip"
