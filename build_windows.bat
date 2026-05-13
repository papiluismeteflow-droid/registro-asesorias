@echo off
REM ─────────────────────────────────────────────────────────────────────────────
REM Build script para Windows  →  produce RegistroAsesorias.exe
REM Requisito único: Python 3.11+ con pip (agregar Python al PATH al instalar)
REM ─────────────────────────────────────────────────────────────────────────────

echo Instalando dependencias...
pip install -r requirements.txt --quiet

echo Compilando aplicacion...
pyinstaller ^
  --noconfirm ^
  --clean ^
  --windowed ^
  --onefile ^
  --name "RegistroAsesorias" ^
  app.py

echo.
echo Listo. El ejecutable esta en:  dist\RegistroAsesorias.exe
echo Puedes enviarlo directamente. No requiere instalacion.
pause
