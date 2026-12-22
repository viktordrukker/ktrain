@echo off
rem Music, then films. Can be stopped with Ctrl+C and started again: ready pieces are kept.
setlocal
cd /d "%~dp0"
set "PATH=%~dp0bin;%PATH%"
set PYTHONUTF8=1
set HF_HUB_DISABLE_SYMLINKS_WARNING=1
if not exist .venv\Scripts\python.exe (echo Run setup.bat first. & exit /b 1)
.venv\Scripts\python check.py || exit /b 1
echo === Music
.venv\Scripts\python music.py %*
if errorlevel 1 (echo Music is not complete. Run run_all.bat again: only the missing takes will be made. & exit /b 1)
echo === Films, new ones first come with git pull
.venv\Scripts\python film.py
if errorlevel 1 (echo Films need a look, see the lines marked with !! above. & exit /b 1)
echo === Done. Listen: ..\..\media\music   Watch: ..\..\media\film   Check: work\film\*\sheet.webp
