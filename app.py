
from datetime import date

from flask import (
    Flask,
    abort,
    redirect,
    render_template,
    request,
    url_for
)

import database


app = Flask(__name__)

# Privacy and community guidelines page
@app.route("/guidelines")
def guidelines():
    return render_template("guidelines.html")

# Error handling
@app.errorhandler(400)
def bad_request(error):
    return render_template(
        "400.html",
        message=error.description
    ), 400


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404

# Convert a database row into data for Jinja2
def prepare_post(row):
    post_data = dict(row)

    post_data["date"] = row["published_at"]
    post_data["tags"] = [
        tag["name"]
        for tag in database.get_tags(row["id"])
    ]

    return post_data


# Homepage and optional tag filtering
@app.route("/")
def home():
    selected_tag = request.args.get("tag", "").strip()

    if selected_tag:
        rows = database.get_posts_by_tag(selected_tag)
    else:
        rows = database.get_all_posts()

    posts = [prepare_post(row) for row in rows]

    return render_template(
        "index.html",
        featured_heading="A small corner of the internet.",
        posts=posts,
        selected_tag=selected_tag
    )


# Individual blog post
@app.route("/posts/<int:post_id>")
def post(post_id):
    row = database.get_post(post_id)

    if row is None:
        abort(404)

    post_data = prepare_post(row)

    post_data["body"] = [
        paragraph.strip()
        for paragraph in row["content"].split("\n\n")
        if paragraph.strip()
    ]

    post_data["comments"] = [
        {
            "title": comment["title"],
            "date": comment["created_at"],
            "text": comment["text"]
        }
        for comment in database.get_comments(post_id)
    ]

    return render_template("post.html", post=post_data)


# Delete a blog post and its related comments and tags
@app.route("/posts/<int:post_id>/delete", methods=["POST"])
def delete_post(post_id):
    if database.get_post(post_id) is None:
        abort(404)

    database.delete_post(post_id)
    return redirect(url_for("home"))


# Display and save edits to an existing post
@app.route("/posts/<int:post_id>/edit", methods=["GET", "POST"])
def edit_post(post_id):
    row = database.get_post(post_id)

    if row is None:
        abort(404)

    post_data = prepare_post(row)

    if request.method == "POST":
        title = request.form.get("post-title", "").strip()
        content = request.form.get("post-body", "").strip()
        raw_tags = request.form.get("post-tags", "")

        tags = list(dict.fromkeys(
            tag.strip()
            for tag in raw_tags.split(",")
            if tag.strip()
        ))

        if not title or not content:
            post_data["title"] = title
            post_data["content"] = content
            post_data["tags"] = tags

            return render_template(
                "edit-post.html",
                post=post_data,
                error="Please enter a title and post content."
            ), 400

        database.update_post(
            post_id,
            title,
            content,
            content[:160],
            date.today().isoformat()
        )

        database.replace_post_tags(post_id, tags)

        return redirect(url_for("post", post_id=post_id))

    return render_template(
        "edit-post.html",
        post=post_data
    )

# Display form and save new blog post
@app.route("/posts/new", methods=["GET", "POST"])
def create_post():
    if request.method == "POST":
        title = request.form.get("post-title", "").strip()
        content = request.form.get("post-body", "").strip()
        raw_tags = request.form.get("post-tags", "")

        if not title or not content:
            return render_template(
                "create-post.html",
                error="Please enter a title and post content."
            ), 400

        excerpt = content[:160]

        post_id = database.create_post(
            title,
            content,
            excerpt,
            date.today().isoformat()
        )

        tags = list(dict.fromkeys(
            tag.strip()
            for tag in raw_tags.split(",")
            if tag.strip()
        ))

        database.save_post_tags(post_id, tags)

        return redirect(url_for("post", post_id=post_id))

    return render_template("create-post.html")


# Save a new comment
@app.route(
    "/posts/<int:post_id>/comments",
    methods=["POST"]
)
def add_comment(post_id):
    if database.get_post(post_id) is None:
        abort(404)

    title = request.form.get("comment-title", "").strip()
    text = request.form.get("comment-text", "").strip()

    if not title or not text:
        abort(400, description="Comment title and text are required.")

    database.create_comment(
        post_id,
        title,
        text,
        date.today().isoformat()
    )

    return redirect(url_for("post", post_id=post_id))
