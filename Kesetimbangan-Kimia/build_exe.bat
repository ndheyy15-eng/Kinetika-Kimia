@echo off
setlocal
cd /d "%~dp0"

python -c "import PyInstaller" >nul 2>nul
if errorlevel 1 (
    echo Memasang PyInstaller...
    python -m pip install pyinstaller
    if errorlevel 1 exit /b 1
)

python -m PyInstaller --noconfirm --clean --onefile --windowed --name KesetimbanganKimia main.py
if errorlevel 1 exit /b 1

echo.
echo EXE berhasil dibuat: %CD%\dist\KesetimbanganKimia.exe
endlocal
