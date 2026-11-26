@echo off
chcp 65001 >nul
title Suivi du telechargement - Clash Intelligence
cd /d "%~dp0"
powershell -ExecutionPolicy Bypass -NoProfile -File "scripts\voir_telechargement.ps1"
