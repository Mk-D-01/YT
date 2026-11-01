@echo off
rem Copy one or more YouTube links (videos or playlists), then double-click this file.
setlocal
cd /d "%~dp0"

where python >nul 2>nul || (echo Python is not installed or not on PATH. & pause & exit /b 1)
python -c "import yt_dlp" 2>nul || (
    echo Installing requirements...
    python -m pip install -r requirements.txt || (pause & exit /b 1)
)

echo.
choice /c VAQ /n /m "Download [V]ideo, [A]udio or [Q]uit? "
if errorlevel 3 exit /b 0
if errorlevel 2 goto audio

choice /c B1748 /n /m "Quality: [B]est, [1]080p, [7]20p, [4]80p, 360p [8]? "
if errorlevel 5 set "ARGS=-q 360"
if errorlevel 5 goto playlist
if errorlevel 4 set "ARGS=-q 480"
if errorlevel 4 goto playlist
if errorlevel 3 set "ARGS=-q 720"
if errorlevel 3 goto playlist
if errorlevel 2 set "ARGS=-q 1080"
if errorlevel 2 goto playlist
set "ARGS=-q best"
goto playlist

:audio
choice /c MA /n /m "Format: [M]p3 or m4[A]? "
if errorlevel 2 (set "ARGS=-a --audio-format m4a") else (set "ARGS=-a --audio-format mp3")

:playlist
choice /c YN /n /m "If a link is in a playlist, download the whole playlist? [Y/N] "
if errorlevel 2 goto run
set "ARGS=%ARGS% -p"

:run
echo.
python yt.py --clipboard %ARGS%
echo.
echo Files are in "%~dp0downloads"
pause
