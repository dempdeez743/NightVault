@echo off
setlocal
title NightVault - Windows EXE Builder
cd /d "%~dp0"

echo ==========================================
echo       NIGHTVAULT - Windows EXE Builder
echo ==========================================
echo.

if not exist "%~dp0password_manager.py" (
    echo ERROR: password_manager.py is missing.
    echo Keep it beside this BAT file and extract the ZIP fully.
    pause
    exit /b 1
)

where py >nul 2>nul
if errorlevel 1 (
    echo Python launcher was not found.
    echo Install Python 3 from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Installing build dependencies...
py -m pip install cryptography pyinstaller
if errorlevel 1 goto failed

echo.
echo Building NightVault.exe...
py -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name NightVault ^
  --collect-all cryptography ^
  "%~dp0password_manager.py"
if errorlevel 1 goto failed

echo.
echo Build complete: %~dp0dist\NightVault.exe
echo Vault data is stored in %%APPDATA%%\NightVault\nightvault.dat
pause

:failed
echo.
echo Build failed. Please send a screenshot of the error above.
pause
exit /b 1
py -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name NightVault ^
  --collect-all cryptography ^
  --collect-all customtkinter ^
  "%~dp0password_manager.py"
exit /b 0