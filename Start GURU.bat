@echo off
setlocal
cd /d "%~dp0"

if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo First, add your Gemini API key to the .env file that will open.
    echo Keep the key private. If you do not add a Gemini key, GURU uses local Ollama mode.
    start /wait "" notepad.exe ".env"
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating GURU's Python environment...
    py -m venv "%~dp0.venv"
    if errorlevel 1 python -m venv "%~dp0.venv"
    if errorlevel 1 goto python_error
)

if not exist ".venv\Scripts\python.exe" goto python_error

set "GURU_PYTHON=%~dp0.venv\Scripts\python.exe"
"%GURU_PYTHON%" -c "import streamlit, dotenv, ddgs, google.genai, openai" >nul 2>&1
if errorlevel 1 (
    echo Installing GURU's packages. This can take a few minutes the first time...
    "%GURU_PYTHON%" -m pip install -r requirements.txt
    if errorlevel 1 goto install_error
)

echo Starting GURU. Keep this window open while you use the app.
"%GURU_PYTHON%" -m streamlit run app.py
goto end

:python_error
echo Windows could not create GURU's Python environment.
echo Install Python 3.10 or newer from python.org and select Add Python to PATH.
echo Then reopen this folder and double-click Start GURU.bat again.
pause
goto end

:install_error
echo Package installation did not finish. Check your internet connection and try again.
pause
goto end

:end
endlocal
