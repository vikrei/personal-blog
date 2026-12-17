
from flask import Flask, render_template, abort

app = Flask(__name__)


@app.route("/")
def home():
    return render_template(
        "index.html",
        featured_heading="A small corner of the internet."
    )


@app.route("/posts/<int:post_id>")
def post(post_id):
    if post_id != 1:
        abort(404)

    return render_template("post.html")


@app.route("/posts/new")
def create_post():
    return render_template("create-post.html")
