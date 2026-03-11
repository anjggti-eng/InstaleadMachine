@echo off
cd /d "%~dp0"

if not exist venv (
    echo Venv nao encontrada. Rode primeiro: instalar_e_rodar.bat e escolha opcao 1.
    pause
    exit /b 1
)

call venv\Scripts\activate
if errorlevel 1 (
    echo Erro ao ativar venv.
    pause
    exit /b 1
)

python app.py
pause
