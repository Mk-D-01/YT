import argparse
import os
import re

import yt_dlp


DOWNLOAD_DIR = "downloads"
QUALITIES = ["best", "1080", "720", "480", "360"]
AUDIO_FORMATS = ["mp3", "m4a"]
YT_LINK = re.compile(r"https?://(?:www\.|m\.|music\.)?(?:youtube\.com|youtu\.be)/[^\s\"'<>]+")


def video_format(quality):
    # Prefer mp4/m4a so the merged file plays everywhere, fall back to anything.
    if quality == "best":
        return "bv*[ext=mp4]+ba[ext=m4a]/bv*+ba/b"
    h = f"[height<={quality}]"
    return f"bv*{h}[ext=mp4]+ba[ext=m4a]/bv*{h}+ba/b{h}"


def build_options(mode="video", quality="best", audio_format="mp3",
                  playlist=False, out_dir=DOWNLOAD_DIR, progress=None):
    if playlist:
        outtmpl = f"{out_dir}/%(playlist_title)s/%(playlist_index)03d - %(title)s.%(ext)s"
    else:
        outtmpl = f"{out_dir}/%(title)s.%(ext)s"

    opts = {
        "outtmpl": outtmpl,
        "noplaylist": not playlist,
        "ignoreerrors": True,  # skip broken/private videos in a playlist
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
    }
    if progress:
        opts["progress_hooks"] = [progress]
        opts["postprocessor_hooks"] = [progress]

    if mode == "audio":
        opts["format"] = "ba/b"
        opts["postprocessors"] = [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": audio_format,
            "preferredquality": "192",
        }]
    else:
        opts["format"] = video_format(quality)
        opts["merge_output_format"] = "mp4"

    return opts


def download(url, **kwargs):
    """Download one URL (video or playlist). Returns a result dict."""
    with yt_dlp.YoutubeDL(build_options(**kwargs)) as ydl:
        info = ydl.extract_info(url, download=True)

    if info is None:
        return {"url": url, "ok": False, "title": url, "detail": "Download failed"}

    if "entries" in info:
        entries = list(info["entries"])
        done = sum(1 for e in entries if e)
        return {
            "url": url,
            "ok": done > 0,
            "title": info.get("title", url),
            "detail": f"Playlist: {done}/{len(entries)} downloaded",
        }

    return {"url": url, "ok": True, "title": info.get("title", url), "detail": "Done"}


def download_batch(urls, on_url=None, **kwargs):
    """Download each URL in turn. on_url(index, url) is called before each one."""
    results = []
    for i, url in enumerate(urls):
        if on_url:
            on_url(i, url)
        try:
            results.append(download(url, **kwargs))
        except Exception as e:
            results.append({"url": url, "ok": False, "title": url, "detail": str(e)})
    return results


def read_urls(text):
    return [line.strip() for line in text.splitlines()
            if line.strip() and not line.strip().startswith("#")]


def find_links(text):
    """All YouTube links in any text, in order, without duplicates."""
    # Trim punctuation picked up from surrounding prose, e.g. "(link)," -> "link".
    links = [link.rstrip(".,;:!?)]}") for link in YT_LINK.findall(text)]
    return list(dict.fromkeys(links))


def read_clipboard():
    import tkinter
    root = tkinter.Tk()
    root.withdraw()
    try:
        return root.clipboard_get()
    except tkinter.TclError:  # clipboard empty or not text
        return ""
    finally:
        root.destroy()


def print_progress(d):
    # Shared hook for downloads and post-processing (merge / mp3 conversion).
    info = d.get("info_dict", {})
    title = info.get("title", "")
    if d.get("postprocessor"):
        if d["status"] == "started":
            print(f"\r  converting: {title[:50]}".ljust(80), end="", flush=True)
        return
    if d["status"] == "downloading":
        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        pct = f"{d['downloaded_bytes'] * 100 / total:5.1f}%" if total else "  ...  "
        print(f"\r  {pct} {title[:50]}".ljust(80), end="", flush=True)
    elif d["status"] == "finished":
        print(f"\r  100.0% {title[:50]}".ljust(80), end="", flush=True)


def main():
    p = argparse.ArgumentParser(description="Download YouTube videos, audio and playlists")
    p.add_argument("urls", nargs="*", help="video or playlist URLs")
    p.add_argument("-f", "--file", help="text file with one URL per line")
    p.add_argument("-a", "--audio", action="store_true", help="download audio only")
    p.add_argument("--audio-format", choices=AUDIO_FORMATS, default="mp3")
    p.add_argument("-q", "--quality", choices=QUALITIES, default="best")
    p.add_argument("-p", "--playlist", action="store_true",
                   help="download the whole playlist when a URL contains one")
    p.add_argument("-c", "--clipboard", action="store_true",
                   help="take every YouTube link found in the clipboard")
    p.add_argument("-o", "--out", default=DOWNLOAD_DIR)
    args = p.parse_args()

    urls = list(args.urls)
    if args.file:
        with open(args.file, encoding="utf-8-sig") as f:
            urls += read_urls(f.read())
    if args.clipboard:
        found = find_links(read_clipboard())
        if not found:
            p.error("no YouTube links found in the clipboard")
        print(f"Found {len(found)} link(s) in clipboard:")
        for url in found:
            print(f"  {url}")
        urls += found
    if not urls:
        p.error("give at least one URL, --file or --clipboard")

    os.makedirs(args.out, exist_ok=True)
    results = download_batch(
        urls,
        mode="audio" if args.audio else "video",
        quality=args.quality,
        audio_format=args.audio_format,
        playlist=args.playlist,
        out_dir=args.out,
        progress=print_progress,
        on_url=lambda i, url: print(f"\n[{i + 1}/{len(urls)}] {url}"),
    )
    print()
    for r in results:
        print(f"[{'OK' if r['ok'] else 'FAIL'}] {r['title']} - {r['detail']}")


if __name__ == "__main__":
    main()
