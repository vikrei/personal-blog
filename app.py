
from flask import Flask, render_template, abort

app = Flask(__name__)


# Temporary example data.
# Later these posts will be stored in SQLite.

posts = [
    {
        "id": 1,
        "title": "Learning to Slow Down",
        "date": "October 18, 2026",
        "excerpt": "Sometimes productivity is not about doing more, but about giving yourself enough space to think.",
        "tags": ["Life", "Thoughts"],
        "body": [
            "Sometimes productivity is not about doing more, but about giving yourself enough space to think.",
            "I used to think that a good day had to be filled with tasks, plans and visible progress. If I slowed down, it felt like I was wasting time.",
            "Lately I have started to notice that some of my best ideas appear when I am not actively trying to be productive. A quiet walk, making coffee, or just sitting without doing anything can sometimes create more clarity than another hour in front of a screen."
        ],
        "comments": [
            {
                "title": "This really resonated with me",
                "date": "October 18, 2026",
                "text": "I have been trying to remind myself of the same thing lately. Rest is sometimes part of the work too."
            },
            {
                "title": "A good reminder",
                "date": "October 19, 2026",
                "text": "It is easy to forget this when everything around us feels so fast."
            }
        ]
    },
    {
        "id": 2,
        "title": "Why I Started Keeping Notes Again",
        "date": "October 12, 2026",
        "excerpt": "I stopped trying to make every note useful and started writing down small things I simply did not want to forget.",
        "tags": ["Writing", "Memory"],
        "body": [
            "I stopped trying to make every note useful and started writing down small things I simply did not want to forget."
        ],
        "comments": []
    },
    {
        "id": 3,
        "title": "Making Things Without a Plan",
        "date": "October 5, 2026",
        "excerpt": "Not every project needs to begin with a perfect idea. Sometimes the interesting part is discovering it while working.",
        "tags": ["Creativity", "Projects"],
        "body": [
            "Not every project needs to begin with a perfect idea. Sometimes the interesting part is discovering it while working."
        ],
        "comments": []
    }
]


@app.route("/")
def home():
    return render_template(
        "index.html",
        featured_heading="A small corner of the internet.",
        posts=posts
    )


@app.route("/posts/<int:post_id>")
def post(post_id):
    for blog_post in posts:
        if blog_post["id"] == post_id:
            return render_template(
                "post.html",
                post=blog_post
            )

    abort(404)


@app.route("/posts/new")
def create_post():
    return render_template("create-post.html")
