from datetime import date
from pathlib import Path
from uuid import uuid4

from flask import (
    Flask,
    abort,
    redirect,
    render_template,
    request,
    url_for,
)
from werkzeug.utils import secure_filename

import database


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

ALLOWED_IMAGE_TYPES = {
    ".jpg": lambda data: data.startswith(b"\xff\xd8\xff"),
    ".jpeg": lambda data: data.startswith(b"\xff\xd8\xff"),
    ".png": lambda data: data.startswith(b"\x89PNG\r\n\x1a\n"),
    ".webp": lambda data: data[:4] == b"RIFF" and data[8:12] == b"WEBP",
}


def save_post_image(file):
    if not file or not file.filename:
        return None

    extension = Path(secure_filename(file.filename)).suffix.lower()
    validate_signature = ALLOWED_IMAGE_TYPES.get(extension)
    if validate_signature is None:
        raise ValueError("Choose a JPG, PNG, or WebP image.")

    signature = file.stream.read(12)
    file.stream.seek(0)
    if not validate_signature(signature):
        raise ValueError("The selected file is not a valid image of that type.")

    upload_folder = Path(app.static_folder) / "uploads"
    upload_folder.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}{extension}"
    file.save(upload_folder / filename)
    return f"uploads/{filename}"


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


@app.errorhandler(413)
def upload_too_large(error):
    return render_template(
        "413.html",
        message="Image files must be 8 MB or smaller."
    ), 413


def make_excerpt(content):
    paragraphs = [
        paragraph.strip()
        for paragraph in content.split("\n\n")
        if paragraph.strip()
    ]
    return paragraphs[0][:150] if paragraphs else ""


# Convert a database row into data for Jinja2
def prepare_post(row):
    post_data = dict(row)

    post_data["date"] = row["published_at"]
    post_data["excerpt"] = make_excerpt(row["content"])
    post_data["tags"] = [
        tag["name"]
        for tag in database.get_tags(row["id"])
    ]

    return post_data


# Homepage and optional tag filtering
def render_post_list(selected_tag=""):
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


@app.route("/")
def home():
    selected_tag = request.args.get("tag", "").strip()
    return render_post_list(selected_tag)


@app.route("/tags/<tag_name>")
def tag_page(tag_name):
    return render_post_list(tag_name.strip())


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
            "id": comment["id"],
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
    row = database.get_post(post_id)
    if row is None:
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
        image_file = request.files.get("post-image")
        has_new_image = bool(image_file and image_file.filename)
        remove_image = request.form.get("remove-image") == "on"
        image_alt = request.form.get(
            "post-image-alt",
            row["image_alt"] or title
        ).strip()

        tags = list(dict.fromkeys(
            tag.strip()
            for tag in raw_tags.split(",")
            if tag.strip()
        ))

        if not title or not content:
            post_data["title"] = title
            post_data["content"] = content
            post_data["tags"] = tags
            post_data["image_alt"] = image_alt

            return render_template(
                "edit-post.html",
                post=post_data,
                error="Please enter a title and post content."
            ), 400

        if has_new_image and not image_alt:
            post_data["image_alt"] = image_alt
            return render_template(
                "edit-post.html",
                post=post_data,
                error="Add a description for the new photo."
            ), 400

        if (
            row["image_path"]
            and not has_new_image
            and not remove_image
            and not image_alt
        ):
            post_data["image_alt"] = image_alt
            return render_template(
                "edit-post.html",
                post=post_data,
                error="Add a description for the post photo or remove it."
            ), 400

        try:
            new_image_path = save_post_image(image_file)
        except ValueError as error:
            post_data["title"] = title
            post_data["content"] = content
            post_data["tags"] = tags
            post_data["image_alt"] = image_alt
            return render_template(
                "edit-post.html",
                post=post_data,
                error=str(error)
            ), 400

        image_path = new_image_path
        if image_path is None and remove_image:
            image_path = ""
            image_alt = ""
        elif image_path is None and not row["image_path"]:
            image_alt = ""

        database.update_post(
            post_id,
            title,
            content,
            make_excerpt(content),
            date.today().isoformat(),
            image_path,
            image_alt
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
        image_file = request.files.get("post-image")
        has_new_image = bool(image_file and image_file.filename)
        image_alt = request.form.get("post-image-alt", "").strip()

        if not title or not content:
            return render_template(
                "create-post.html",
                error="Please enter a title and post content.",
                form_data=request.form
            ), 400

        if has_new_image and not image_alt:
            return render_template(
                "create-post.html",
                error="Add a description for the photo.",
                form_data=request.form
            ), 400

        try:
            image_path = save_post_image(image_file)
        except ValueError as error:
            return render_template(
                "create-post.html",
                error=str(error),
                form_data=request.form
            ), 400

        excerpt = make_excerpt(content)

        post_id = database.create_post(
            title,
            content,
            excerpt,
            date.today().isoformat(),
            image_path,
            image_alt if image_path else ""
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


@app.route("/comments/<int:comment_id>/edit", methods=["GET", "POST"])
def edit_comment(comment_id):
    row = database.get_comment(comment_id)

    if row is None:
        abort(404)

    comment = dict(row)
    if request.method == "POST":
        title = request.form.get("comment-title", "").strip()
        text = request.form.get("comment-text", "").strip()

        if not title or not text:
            comment["title"] = title
            comment["text"] = text
            return render_template(
                "edit-comment.html",
                comment=comment,
                error="Please enter a comment title and text."
            ), 400

        database.update_comment(comment_id, title, text)
        return redirect(url_for("post", post_id=comment["post_id"]))

    return render_template("edit-comment.html", comment=comment)


@app.route("/comments/<int:comment_id>/delete", methods=["POST"])
def delete_comment(comment_id):
    comment = database.get_comment(comment_id)

    if comment is None:
        abort(404)

    database.delete_comment(comment_id)
    return redirect(url_for("post", post_id=comment["post_id"]))
