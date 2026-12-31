# Genera los ejecutables con PyInstaller y el instalador con Inno Setup.
# Requisitos:
#   - Python 3.12 con PyInstaller instalado:  python -m pip install pyinstaller
#   - Inno Setup 6 instalado (ISCC.exe)
# Uso (desde la carpeta del proyecto):
#   powershell -ExecutionPolicy Bypass -File .\instalador\construir_instalador.ps1
param(
    [string]$Iscc = ""
)

$ErrorActionPreference = "Stop"
$proyecto = Split-Path -Parent $PSScriptRoot
$instalador = Join-Path $proyecto "instalador"
$recursos = Join-Path $proyecto "recursos"

if (-not $Iscc) {
    $candidatos = @(
        "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe",
        "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
        "$env:ProgramFiles\Inno Setup 6\ISCC.exe"
    )
    $Iscc = $candidatos | Where-Object { Test-Path $_ } | Select-Object -First 1
}
if (-not $Iscc -or -not (Test-Path $Iscc)) {
    throw "No se encontró ISCC.exe de Inno Setup 6. Instale Inno Setup o indique -Iscc ""ruta\ISCC.exe""."
}

python -c "import PyInstaller" 2>$null
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller no está instalado. Ejecute: python -m pip install pyinstaller"
}

Set-Location $proyecto
$dist = Join-Path $instalador "dist"
$build = Join-Path $instalador "build"
$version = Join-Path $instalador "version_info.txt"
$icono = Join-Path $recursos "barberia.ico"

$comun = @(
    "--noconfirm", "--clean", "--onefile",
    "--icon", $icono,
    "--version-file", $version,
    "--distpath", $dist,
    "--specpath", $instalador
)

function Invoke-PyInstaller([string[]]$argumentos) {
    & python -m PyInstaller @argumentos
    if ($LASTEXITCODE -ne 0) {
        throw "PyInstaller terminó con error ($LASTEXITCODE)."
    }
}

New-Item -ItemType Directory -Path $dist -Force | Out-Null

Invoke-PyInstaller ($comun + @(
    "--windowed", "--name", "BarberiaJoel",
    "--add-data", "$icono;recursos",
    "--add-data", "$(Join-Path $recursos 'barberia.png');recursos",
    "--workpath", (Join-Path $build "app"),
    "app.py"
))

Invoke-PyInstaller ($comun + @(
    "--windowed", "--name", "ConfigurarBarberia",
    "--add-data", "$icono;recursos",
    "--add-data", "$(Join-Path $recursos 'barberia.png');recursos",
    "--workpath", (Join-Path $build "configurador"),
    "configurador.py"
))

Invoke-PyInstaller ($comun + @(
    "--console", "--name", "PrepararBase",
    "--workpath", (Join-Path $build "setupdb"),
    "setup_db.py"
))

& $Iscc (Join-Path $instalador "instalador.iss")
if ($LASTEXITCODE -ne 0) {
    throw "Inno Setup terminó con error ($LASTEXITCODE)."
}

$salida = Join-Path $instalador "salida"
Get-ChildItem $salida -Filter "Instalador_BarberiaJoel_*.exe" |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1 |
    ForEach-Object { Write-Host "Instalador generado: $($_.FullName) ($([math]::Round($_.Length / 1MB, 1)) MB)" }
