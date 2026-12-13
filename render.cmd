@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || exit /b 2
if not exist "JLU.blend" goto :missing
set "B="
if not defined BLENDER_EXE goto :find
set "B=%BLENDER_EXE:"=%"
if not exist "%B%" goto :badpath
goto :run
:find
if exist "blender\blender.exe" set "B=%CD%\blender\blender.exe"
if not defined B if exist "blender.exe" set "B=%CD%\blender.exe"
if not defined B if exist "%ProgramFiles%\Blender Foundation\Blender 5.3\blender.exe" set "B=%ProgramFiles%\Blender Foundation\Blender 5.3\blender.exe"
if not defined B for /f "delims=" %%D in ('dir /b /ad /o-n "%ProgramFiles%\Blender Foundation\Blender *" 2^>nul') do if not defined B if exist "%ProgramFiles%\Blender Foundation\%%D\blender.exe" set "B=%ProgramFiles%\Blender Foundation\%%D\blender.exe"
if not defined B for %%D in (blender.exe) do set "B=%%~$PATH:D"
if not defined B goto :badpath
:run
echo Using "%B%"
"%B%" --background --factory-startup --disable-autoexec "%CD%\JLU.blend" --python-exit-code 1 --python "%CD%\tools\render.py" -- %*
set "RC=%ERRORLEVEL%"
popd
exit /b %RC%
:missing
echo Missing JLU.blend. Keep all project files together. 1>&2
popd
exit /b 2
:badpath
echo Blender was not found. Set BLENDER_EXE to the full path of blender.exe. 1>&2
popd
exit /b 2
