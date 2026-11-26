@echo off
setlocal
cd /d "%~dp0"
set "QA_PYTHON=%~dp0..\.venv\Scripts\python.exe"
if not exist "%QA_PYTHON%" (
  echo QA venv not found: %QA_PYTHON%
  exit /b 2
)
"%QA_PYTHON%" -m PyInstaller --noconfirm --clean --onefile --windowed --name SocialClip-TikTok-QA --collect-all curl_cffi --add-data "extension;extension" --add-data "assets\icon.ico;assets" --icon "assets\icon.ico" socialclip_downloader.py
if errorlevel 1 exit /b 1
"%QA_PYTHON%" -m PyInstaller --noconfirm --onefile --console --name SocialClip-TikTok-QA-CLI --collect-all curl_cffi cli.py
exit /b %errorlevel%
