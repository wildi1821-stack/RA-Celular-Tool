$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Check-Exit { if ($LASTEXITCODE -ne 0) { throw "Comando fallo: $LASTEXITCODE" } }
if ($env:OS -ne 'Windows_NT') { throw 'Requiere Windows' }
py -3.12 -m venv .venv
Check-Exit
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
& $python -c "import struct; assert struct.calcsize('P') == 8, 'Python x64 requerido'"
Check-Exit
& $python -m pip install -r requirements-build.txt
Check-Exit
& $python -m unittest discover -s tests
Check-Exit
& $python -m PyInstaller --clean --noconfirm RA-Celular.spec
Check-Exit
if (!(Test-Path 'dist\RA Celular\RA Celular.exe')) { throw 'Ejecutable no encontrado' }
Compress-Archive -Path 'dist\RA Celular' -DestinationPath 'RA-Celular-portable.zip' -Force
Write-Host 'Compilacion terminada. Probar el ejecutable antes de distribuir.'
