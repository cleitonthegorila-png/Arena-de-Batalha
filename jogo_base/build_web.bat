@echo off
setlocal
set "PYTHONUTF8=1"
pygbag --build "%~dp0."
exit /b %ERRORLEVEL%
