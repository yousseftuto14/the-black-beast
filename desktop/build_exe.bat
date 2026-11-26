@echo off
chcp 65001 >nul
title Youssef The Black Beast - Build EXE
cd /d "%~dp0.."
python -m pip install pyinstaller --quiet
python -m PyInstaller --noconfirm --onefile --windowed --name "ClashRoyaleAPI" --add-data "src;src" --add-data "mobile\www\assets\cards;assets\cards" --add-data "mobile\www\assets\social;assets\social" desktop\clash_intelligence.py
echo.
echo EXE generated in dist\ClashRoyaleAPI.exe
pause
