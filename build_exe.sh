#!/bin/bash
# ============================================================
#  CodePath - Linux/macOS build script
# ============================================================
#  Builds CodePath as a single executable.
#  Run: bash build_exe.sh
# ============================================================

set -e

echo ""
echo "[1/3] Installing PyInstaller (if needed)..."
pip install pyinstaller

echo ""
echo "[2/3] Cleaning previous builds..."
rm -rf build dist CodePath.spec

echo ""
echo "[3/3] Building CodePath..."
pyinstaller \
    --onefile \
    --windowed \
    --name CodePath \
    --icon "assets/icon.png" \
    --add-data "syllabus.json:." \
    --add-data "assets:assets" \
    main.py

echo ""
echo "============================================================"
echo "  Done. Your executable is at:  dist/CodePath"
echo "  Run it from terminal:  ./dist/CodePath"
echo "============================================================"
