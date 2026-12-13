@echo off
rem Copy YouTube links, then double-click: downloads the whole playlist of each one as mp3.
call "%~dp0_clipboard-run.bat" -a --audio-format mp3 -p
