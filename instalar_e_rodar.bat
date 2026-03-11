@echo off
setlocal
title INSTAGRAM SCRAPER - MENU
cd /d "%~dp0"

:menu
cls
echo ================================
echo INSTAGRAM SCRAPER - MENU
echo ================================
echo 1. Instalar/Atualizar dependencias
echo 2. Rodar app
echo 3. Sair
echo.
set /p opt=Escolha uma opcao (1-3): 

if "%opt%"=="1" goto instalar
if "%opt%"=="2" goto rodar
if "%opt%"=="3" goto fim
echo Opcao invalida.
timeout /t 2 >nul
goto menu

:instalar
echo.
echo Criando venv (se nao existir)...
if not exist venv (
    python -m venv venv
)

call venv\Scripts\activate
if errorlevel 1 (
    echo Erro ao ativar venv.
    pause
    goto menu
)

echo Atualizando pip/setuptools/wheel...
python -m ensurepip --upgrade
python -m pip install --upgrade pip setuptools wheel

echo Instalando dependencias...
python -m pip install ^
    instaloader ^
    selenium ^
    webdriver-manager ^
    pandas ^
    openpyxl ^
    requests ^
    beautifulsoup4 ^
    customtkinter ^
    pillow ^
    fake-useragent ^
    apify-client ^
    flet ^
    browser-cookie3

echo.
echo Dependencias instaladas/atualizadas com sucesso.
pause
goto menu

:rodar
if not exist venv (
    echo Venv nao encontrada. Execute a opcao 1 primeiro.
    pause
    goto menu
)

call venv\Scripts\activate
if errorlevel 1 (
    echo Erro ao ativar venv.
    pause
    goto menu
)

python app.py
echo.
echo App finalizado.
pause
goto menu

:fim
endlocal
exit /b 0
