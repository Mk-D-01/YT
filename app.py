from flask import Flask,render_template, request
from yt import download,title

app = Flask(__name__)


@app.route("/",  methods=["GET", "POST"])
def home():
    try:
        if request.method == "POST":
            url = request.form["URL"]
            download(url)
            name = title(url)
            return render_template("success.html",result = "SUCCESS" ,name = name)
    except:
        return render_template("templates/success.html",result = "ERROR" ,name = name)

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)