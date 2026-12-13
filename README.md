# Yt content dowloader
A simple website (and CLI) to download YouTube videos, audio and playlists, built on [yt-dlp](https://github.com/yt-dlp/yt-dlp).

## Setup
```
pip install -r requirements.txt
```
[ffmpeg](https://ffmpeg.org/) must be on your PATH (needed to merge HD video+audio and to convert to mp3).

## Web app
```
python app.py
```
Open http://127.0.0.1:5000, paste one or more URLs (one per line), pick video/audio, quality, and whether to grab whole playlists. Files go to `downloads/` (playlists get their own subfolder).

Downloads run in a background thread and the page shows live progress (current URL, playlist item, percent). Job state is kept in memory, so it is lost if the server restarts. The app is meant to run locally: files are saved on the machine running `app.py`, not sent to the browser.

## CLI
```
python yt.py URL                       # best quality video
python yt.py URL -q 720                # up to 720p
python yt.py URL -a                    # audio as mp3
python yt.py URL -a --audio-format m4a
python yt.py PLAYLIST_URL -p           # whole playlist
python yt.py -f urls.txt -a            # batch from a file (one URL per line, # for comments)
python yt.py -c -a                     # every YouTube link currently in the clipboard
```

## One-click clipboard download (Windows)
Copy one or more YouTube links (even inside other text: a chat message, a list of links), then double-click `yt-clipboard.bat`. It asks video/audio, quality or format, and whether to grab whole playlists, then downloads everything into `downloads/`. It installs the requirements the first time if needed.

### No questions at all
If you always want the same thing, copy the links and double-click one of these instead. They start downloading straight away:

| Program | Downloads |
|---|---|
| `audio.bat` | each link as mp3 (just that video, even if it is in a playlist) |
| `video.bat` | each link as best-quality mp4 (just that video) |
| `playlist audio.bat` | the whole playlist of each link as mp3 |
| `playlist video.bat` | the whole playlist of each link as best-quality mp4 |

They share `_clipboard-run.bat`, which checks for Python and installs the requirements on first run. The window closes by itself 30 seconds after the downloads finish.

## Static page (no backend)
`site/index.html` runs entirely in the browser, so you can open it directly or host it on GitHub Pages. A browser page cannot download from YouTube by itself (cross-origin restrictions and YouTube's signed stream URLs need a program like yt-dlp), so the page finds the links in whatever you paste and builds the `yt.py` command or a `urls.txt` for you to run locally.

Only download content you have the right to download.
