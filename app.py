import os
import threading
import uuid

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for
from yt import AUDIO_FORMATS, DOWNLOAD_DIR, QUALITIES, download_batch, read_urls

app = Flask(__name__)

# job id -> state. Kept in memory, so jobs are lost when the server restarts.
JOBS = {}


def run_job(job, urls, options):
    def on_url(i, url):
        job["current_url"] = i + 1
        job["title"] = url
        job["item"] = ""
        job["stage"] = "starting"
        job["percent"] = 0

    def on_progress(d):
        info = d.get("info_dict", {})
        job["title"] = info.get("title", job["title"])
        if info.get("playlist_index") and info.get("n_entries"):
            job["item"] = f"{info['playlist_index']}/{info['n_entries']}"
        if d.get("postprocessor"):
            job["stage"] = "converting"
        elif d["status"] == "downloading":
            job["stage"] = "downloading"
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            if total:
                job["percent"] = round(d["downloaded_bytes"] * 100 / total, 1)
        elif d["status"] == "finished":
            job["percent"] = 100

    job["results"] = download_batch(urls, on_url=on_url, progress=on_progress, **options)
    job["done"] = True


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        urls = read_urls(request.form.get("urls", ""))
        if not urls:
            return render_template("index.html", qualities=QUALITIES,
                                   audio_formats=AUDIO_FORMATS,
                                   error="Paste at least one URL")

        os.makedirs(DOWNLOAD_DIR, exist_ok=True)
        options = {
            "mode": request.form.get("mode", "video"),
            "quality": request.form.get("quality", "best"),
            "audio_format": request.form.get("audio_format", "mp3"),
            "playlist": "playlist" in request.form,
            "out_dir": DOWNLOAD_DIR,
        }
        job_id = uuid.uuid4().hex
        JOBS[job_id] = {
            "done": False, "total_urls": len(urls), "current_url": 0,
            "title": "", "item": "", "stage": "starting", "percent": 0, "results": [],
        }
        threading.Thread(target=run_job, args=(JOBS[job_id], urls, options),
                         daemon=True).start()
        return redirect(url_for("job_page", job_id=job_id))

    return render_template("index.html", qualities=QUALITIES, audio_formats=AUDIO_FORMATS)


@app.route("/job/<job_id>")
def job_page(job_id):
    job = JOBS.get(job_id) or abort(404)
    if job["done"]:
        return render_template("success.html", results=job["results"],
                               folder=os.path.abspath(DOWNLOAD_DIR))
    return render_template("progress.html", job_id=job_id)


@app.route("/status/<job_id>")
def job_status(job_id):
    job = JOBS.get(job_id) or abort(404)
    return jsonify({k: v for k, v in job.items() if k != "results"})


if __name__ == "__main__":
    app.run(debug=True)
