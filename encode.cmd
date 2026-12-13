@echo off
setlocal EnableExtensions DisableDelayedExpansion
call "%~dp0render.cmd" encode %*
exit /b %ERRORLEVEL%
