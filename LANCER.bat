@echo off
chcp 65001 >nul
title Clash Royale - AI Deck Builder
cd /d "%~dp0"

:MENU
cls
echo ========================================================
echo   CLASH ROYALE - ANALYSEUR ET GENERATEUR DE DECKS
echo ========================================================
echo.
echo   1. Analyser un compte
echo   2. Generer des decks
echo   3. Lancer l'interface web
echo   4. Regenerer les rapports de demonstration
echo   5. Lancer les tests
echo   6. Voir la configuration
echo   7. Vider le cache
echo   8. Serveur communaute (amis, chat, medias)
echo.
echo   0. Quitter
echo.
set /p CHOIX="Votre choix : "

if "%CHOIX%"=="1" goto ANALYSE
if "%CHOIX%"=="2" goto DECKS
if "%CHOIX%"=="3" goto WEB
if "%CHOIX%"=="4" goto RAPPORTS
if "%CHOIX%"=="5" goto TESTS
if "%CHOIX%"=="6" goto CONFIG
if "%CHOIX%"=="7" goto CACHE
if "%CHOIX%"=="8" goto COMMUNAUTE
if "%CHOIX%"=="0" exit /b
goto MENU

:ASKMODE
set /p MODE="Mode hors ligne (o/n, Entree = o) : "
if /i "%MODE%"=="n" (set OPT=) else (set OPT=--offline)
goto :eof

:ANALYSE
set /p TAG="Tag joueur (Entree = #QGRJ0CY) : "
if "%TAG%"=="" set TAG=#QGRJ0CY
call :ASKMODE
python main.py %OPT% analyze "%TAG%"
echo.
pause
goto MENU

:DECKS
set /p TAG="Tag joueur (Entree = #QGRJ0CY) : "
if "%TAG%"=="" set TAG=#QGRJ0CY
set /p LOCK="Cartes a verrouiller (ex: hog_rider musketeer) : "
set /p EXCL="Cartes a exclure (ex: sparky golem) : "
set /p STRAT="Strategie (cycle/beatdown/control/siege, Entree = auto) : "
set /p NB="Nombre de decks (Entree = 3) : "
if "%NB%"=="" set NB=3
call :ASKMODE
if "%STRAT%"=="" (set STRATARG=) else (set STRATARG=--strategy %STRAT%)
python main.py %OPT% decks "%TAG%" --lock %LOCK% --exclude %EXCL% --count %NB% %STRATARG%
echo.
pause
goto MENU

:WEB
echo Demarrage du serveur sur http://127.0.0.1:5000
start "" http://127.0.0.1:5000
python -m flask --app src.web.app run --host 127.0.0.1 --port 5000
pause
goto MENU

:RAPPORTS
python generer_rapports.py
echo.
pause
goto MENU

:TESTS
python -m pytest
echo.
pause
goto MENU

:CONFIG
python main.py config
echo.
pause
goto MENU

:CACHE
python main.py cache --clear
echo.
pause
goto MENU

:COMMUNAUTE
echo Serveur communaute : http://127.0.0.1:5001
start "" http://127.0.0.1:5001/mobile/
python server_communaute.py
pause
goto MENU
