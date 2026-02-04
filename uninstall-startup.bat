@echo off
set "SHORTCUT=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\n8n-notifier.lnk"
if exist "%SHORTCUT%" (del "%SHORTCUT%" & echo Removed.) else (echo Not installed.)
pause
