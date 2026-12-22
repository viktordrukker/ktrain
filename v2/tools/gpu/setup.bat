@echo off
rem Prepares everything inside this folder: .venv, bin (ffmpeg if there is none), models. Nothing is installed into the system except Python 3.11 if it is missing.
setlocal
cd /d "%~dp0"
echo === Video card
nvidia-smi --query-gpu=name,memory.total,memory.used,driver_version --format=csv
if errorlevel 1 (echo NVIDIA driver not found. Install it from nvidia.com and run again. & exit /b 1)

echo === Free space
powershell -NoProfile -Command "$g=[math]::Round((Get-PSDrive -Name (Get-Location).Drive.Name).Free/1GB); Write-Host \"$g GB free, 40 needed\"; if($g -lt 40){exit 1}"
if errorlevel 1 (echo Not enough space on this disk. Free some and run again. & exit /b 1)

echo === Python
set "PY="
for %%v in (3.12 3.11 3.13) do if not defined PY (py -%%v -c "1" >nul 2>nul && set "PY=py -%%v")
if not defined PY (
  winget install -e --id Python.Python.3.11 --scope user --accept-package-agreements --accept-source-agreements
  set "PY=py -3.11"
)
if not exist .venv\Scripts\python.exe %PY% -m venv .venv
if not exist .venv\Scripts\python.exe (echo Could not make .venv. Close this window, open a new one and run again. & exit /b 1)
.venv\Scripts\python -m pip install --upgrade pip -q || exit /b 1
echo === PyTorch for the video card, about 2.5 GB
.venv\Scripts\python -m pip install torch==2.14.1 torchvision --index-url https://download.pytorch.org/whl/cu126 || exit /b 1
echo === Libraries
.venv\Scripts\python -m pip install -r requirements.txt || exit /b 1

echo === ffmpeg
where ffmpeg >nul 2>nul && where ffprobe >nul 2>nul && goto check
if exist bin\ffmpeg.exe if exist bin\ffprobe.exe goto check
if not exist bin mkdir bin
curl -L --fail -o bin\ffmpeg.zip https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip || (echo Could not download ffmpeg. & exit /b 1)
powershell -NoProfile -Command "Expand-Archive -Force bin\ffmpeg.zip bin\x; Get-ChildItem bin\x -Recurse -Include ffmpeg.exe,ffprobe.exe | Copy-Item -Destination bin; Remove-Item -Recurse bin\x,bin\ffmpeg.zip"
if not exist bin\ffprobe.exe (echo ffmpeg was not unpacked. & exit /b 1)

:check
set "PATH=%~dp0bin;%PATH%"
.venv\Scripts\python check.py || exit /b 1
echo === Ready. Next: run_all.bat
