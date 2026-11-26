@echo off
chcp 65001 >nul
title Clash Intelligence - Build APK
cd /d "%~dp0"
echo Compilation de l'APK Clash Intelligence v1.0.0...
powershell -ExecutionPolicy Bypass -File "scripts\build_apk.ps1"
echo.
pause
