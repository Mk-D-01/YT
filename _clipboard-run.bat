@echo off
rem Shared by audio.bat, video.bat, "playlist audio.bat" and "playlist video.bat".
rem Downloads every YouTube link in the clipboard with the yt.py options passed in.
setlocal
cd /d "%~dp0"

where python >nul 2>nul || (echo Python is not installed or not on PATH. & pause & exit /b 1)
python -c "import yt_dlp" 2>nul || (
    echo Installing requirements...
    python -m pip install -r requirements.txt || (pause & exit /b 1)
)

python yt.py --clipboard %*
if errorlevel 1 (
    echo.
    echo Copy one or more YouTube links first, then run this again.
    pause
    exit /b 1
)
echo.
echo Files are in "%~dp0downloads"
rem Closes by itself; press any key to close sooner.
timeout /t 30
