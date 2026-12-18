
import sqlite3
import tempfile
import unittest
from pathlib import Path

import database
from app import app


class TestFlaskDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_folder = tempfile.TemporaryDirectory()

        self.original_path = database.DB_PATH
        database.DB_PATH = (
            Path(self.temp_folder.name) / "test_blog.db"
        )

        setup_file = (
            Path(__file__).parent / "database" / "setup.sql"
        )

        connection = sqlite3.connect(database.DB_PATH)

        try:
            connection.executescript(
                setup_file.read_text(encoding="utf-8")
            )
        finally:
            connection.close()

        app.config["TESTING"] = True
        self.client = app.test_client()

    def tearDown(self):
        database.DB_PATH = self.original_path
        self.temp_folder.cleanup()

    def test_homepage(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b"Learning to Slow Down",
            response.data
        )

    def test_create_post(self):
        response = self.client.post(
            "/posts/new",
            data={
                "post-title": "New Test Post",
                "post-body": "This is a new post.",
                "post-tags": "Life, Testing"
            },
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"New Test Post", response.data)

        posts = database.get_all_posts()
        self.assertEqual(len(posts), 4)

    def test_add_comment(self):
        response = self.client.post(
            "/posts/1/comments",
            data={
                "comment-title": "New Comment",
                "comment-text": "This is a test comment."
            },
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"New Comment", response.data)

        comments = database.get_comments(1)
        self.assertEqual(len(comments), 3)

    def test_tag_filter(self):
        response = self.client.get("/?tag=Life")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b"Learning to Slow Down",
            response.data
        )
        self.assertNotIn(
            b"Why I Started Keeping Notes Again",
            response.data
        )

    def test_post_not_found(self):
        response = self.client.get("/posts/9999")
        self.assertEqual(response.status_code, 404)

    def test_empty_post_not_saved(self):
        before = len(database.get_all_posts())

        response = self.client.post(
            "/posts/new",
            data={
                "post-title": "",
                "post-body": "",
                "post-tags": ""
            }
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            len(database.get_all_posts()),
            before
        )

    def test_empty_comment_not_saved(self):
        before = len(database.get_comments(1))

        response = self.client.post(
            "/posts/1/comments",
            data={
                "comment-title": "",
                "comment-text": ""
            }
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            len(database.get_comments(1)),
            before
        )
    
    def test_create_post_page(self):
        response = self.client.get("/posts/new")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b'name="post-title"',
            response.data
        )

    def test_navigation_links(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b'href="/posts/new"',
            response.data
        )
        self.assertIn(
            b'href="/static/style.css"',
            response.data
        )
        self.assertIn(
            b'src="/static/script.js"',
            response.data
        )

    def test_static_files(self):
        for filename in ("style.css", "script.js"):
            with self.subTest(filename=filename):
                response = self.client.get(
                    f"/static/{filename}"
                )

                self.assertEqual(
                    response.status_code,
                    200
                )
                self.assertGreater(
                    len(response.data),
                    0
                )
    
    def test_dynamic_post_count(self):
        response = self.client.get("/")

        self.assertIn(
            b"Showing 3 posts",
            response.data
        )

        database.create_post(
            "Dynamic Test Post",
            "This is another post.",
            "Test excerpt",
            "2026-12-18"
        )

        response = self.client.get("/")

        self.assertIn(
            b"Showing 4 posts",
            response.data
        )

        self.assertIn(
            b"Dynamic Test Post",
            response.data
        )

    def test_dynamic_comment_count(self):
        response = self.client.get("/posts/1")

        self.assertIn(
            b"Comments (2)",
            response.data
        )

        database.create_comment(
            1,
            "Another Comment",
            "Testing dynamic comments.",
            "2026-12-18"
        )

        response = self.client.get("/posts/1")

        self.assertIn(
            b"Comments (3)",
            response.data
        )

        self.assertIn(
            b"Another Comment",
            response.data
        )

    def test_empty_tag_template(self):
        response = self.client.get(
            "/?tag=DefinitelyNotExisting"
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertIn(
            b"Showing 0 posts",
            response.data
        )

        self.assertIn(
            b"No posts found for this tag.",
            response.data
        )

    def test_edit_post_page(self):
        response = self.client.get("/posts/1/edit")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Learning to Slow Down", response.data)
        self.assertIn(b"Save Changes", response.data)

    def test_edit_post_saves_changes(self):
        response = self.client.post(
            "/posts/1/edit",
            data={
                "post-title": "Updated Title",
                "post-body": "Updated blog content.",
                "post-tags": "Projects, Testing"
            },
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)

        post = database.get_post(1)
        self.assertEqual(post["title"], "Updated Title")
        self.assertEqual(post["content"], "Updated blog content.")

        tags = {
            tag["name"]
            for tag in database.get_tags(1)
        }

        self.assertEqual(tags, {"Projects", "Testing"})

    def test_edit_missing_post(self):
        response = self.client.get("/posts/9999/edit")
        self.assertEqual(response.status_code, 404)

    def test_edit_empty_post_not_saved(self):
        original_title = database.get_post(1)["title"]

        response = self.client.post(
            "/posts/1/edit",
            data={
                "post-title": "",
                "post-body": "",
                "post-tags": ""
            }
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            database.get_post(1)["title"],
            original_title
        )

    def test_custom_404_page(self):
        for url in (
            "/posts/9999",
            "/this-page-does-not-exist"
        ):
            with self.subTest(url=url):
                response = self.client.get(url)

                self.assertEqual(
                    response.status_code, 404
                )
                self.assertIn(
                    b"Page not found",
                    response.data
                )

    def test_invalid_comment_shows_400_page(self):
        before = len(database.get_comments(1))

        response = self.client.post(
            "/posts/1/comments",
            data={
                "comment-title": "",
                "comment-text": ""
            }
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn(
            b"Please check your request",
            response.data
        )
        self.assertEqual(
            len(database.get_comments(1)),
            before
        )

    def test_comment_belongs_to_correct_post(self):
        response = self.client.post(
            "/posts/2/comments",
            data={
                "comment-title": "Second Post Comment",
                "comment-text": "This belongs to post 2."
            },
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b"Second Post Comment",
            response.data
        )

        self.assertEqual(
            len(database.get_comments(1)), 2
        )
        self.assertEqual(
            len(database.get_comments(2)), 1
        )

    def test_delete_post_removes_comments(self):
        post_id = database.create_post(
            "Temporary Post",
            "This post will be deleted.",
            "Temporary excerpt",
            "2026-12-18"
        )

        database.create_comment(
            post_id,
            "Temporary Comment",
            "A comment on this post.",
            "2026-12-18"
        )

        response = self.client.post(
            f"/posts/{post_id}/delete"
        )

        self.assertEqual(response.status_code, 302)

        self.assertIsNone(
            database.get_post(post_id)
        )
        self.assertEqual(
            len(database.get_comments(post_id)),
            0
        )

    def test_comment_route_rejects_get(self):
        response = self.client.get(
            "/posts/1/comments"
        )

        self.assertEqual(response.status_code, 405)

    def test_comment_privacy_reminder(self):
        response = self.client.get("/posts/1")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b"A quick privacy reminder",
            response.data
        )
        self.assertIn(
            b"Why does this matter?",
            response.data
        )

    def test_guidelines_page(self):
        response = self.client.get("/guidelines")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Your privacy", response.data)
        self.assertIn(b"Respectful comments", response.data)
        self.assertIn(b"Copyright", response.data)

    def test_guidelines_link_in_footer(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            b'href="/guidelines"',
            response.data
        )

if __name__ == "__main__":
    unittest.main()
