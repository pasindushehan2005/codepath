@echo off
REM ============================================================
REM  CodePath - Windows .exe build script
REM ============================================================
REM  This script builds CodePath into a single .exe file.
REM  Run it by double-clicking, or from cmd: build_exe.bat
REM ============================================================

echo.
echo [1/3] Installing PyInstaller (if not already installed)...
pip install pyinstaller

echo.
echo [2/3] Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist CodePath.spec del /q CodePath.spec

echo.
echo [3/3] Building CodePath.exe...
pyinstaller ^
    --onefile ^
    --windowed ^
    --name CodePath ^
    --icon "assets\icon.ico" ^
    --add-data "syllabus.json;." ^
    --add-data "assets;assets" ^
    main.py

echo.
echo ============================================================
echo  Done. Your .exe is at:  dist\CodePath.exe
echo  Double-click it to run CodePath.
echo ============================================================
pause
