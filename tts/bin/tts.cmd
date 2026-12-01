@echo off
setlocal
set "TTS_RUNTIME_PYTHON=%USERPROFILE%\.tts\venv\Scripts\python.exe"
if not exist "%TTS_RUNTIME_PYTHON%" (
    >&2 echo Shared TTS runtime missing. See "%~dp0..\README.md" for setup.
    exit /b 1
)
"%TTS_RUNTIME_PYTHON%" "%~dp0..\scripts\tts.py" %*
exit /b %errorlevel%
