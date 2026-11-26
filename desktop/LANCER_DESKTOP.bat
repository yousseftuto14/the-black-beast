@echo off
chcp 65001 >nul
title Clash Intelligence - Windows
cd /d "%~dp0.."
python desktop\clash_intelligence.py
pause
