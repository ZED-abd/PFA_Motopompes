@echo off
setlocal
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
    echo Environnement absent. Voir README.md pour creer .venv et installer les dependances.
    pause
    exit /b 1
)
"%PY%" -m streamlit run app.py
if errorlevel 1 (
    echo Echec du lancement. Verifier requirements.txt et README.md.
    pause
    exit /b 1
)
