
from io import BytesIO
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import database
from app import app, make_excerpt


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

    def test_login_routes_are_removed(self):
        self.assertEqual(self.client.get("/login").status_code, 404)
        self.assertEqual(self.client.post("/logout").status_code, 404)

    def test_post_and_comment_management_routes_are_public(self):
        self.assertEqual(self.client.get("/posts/new").status_code, 200)
        self.assertEqual(self.client.get("/posts/1/edit").status_code, 200)
        self.assertEqual(self.client.get("/comments/1/edit").status_code, 200)

    def test_excerpt_uses_first_paragraph_and_maximum_150_characters(self):
        first_paragraph = "A" * 170
        content = first_paragraph + "\n\nThis second paragraph must not appear."

        excerpt = make_excerpt(content)

        self.assertEqual(excerpt, "A" * 150)
        self.assertEqual(len(excerpt), 150)

    def test_dedicated_tag_page_and_tag_links(self):
        response = self.client.get("/tags/Life")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Posts tagged "Life"', response.data)
        self.assertIn(b'href="/tags/Life"', response.data)
        self.assertIn(b"Learning to Slow Down", response.data)
        self.assertNotIn(b"Why I Started Keeping Notes Again", response.data)

    def test_starter_photos_have_descriptive_alt_text(self):
        homepage = self.client.get("/")

        self.assertIn(
            b'alt="Watercolor painting of a yellow duck, a blue jellyfish, an orange bird and a rainbow of colors."',
            homepage.data
        )
        self.assertIn(b'href="#main-content">Skip to main content</a>', homepage.data)
        self.assertIn(b'<main id="main-content" tabindex="-1">', homepage.data)

        post_page = self.client.get("/posts/5")
        self.assertIn(
            b'alt="Watercolor painting of a yellow duck, a blue jellyfish, an orange bird and a rainbow of colors."',
            post_page.data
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
        self.assertEqual(len(posts), 11)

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
        self.assertEqual(len(comments), 4)

    def test_edit_comment_page_and_saves_changes(self):
        response = self.client.get("/comments/1/edit")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Update Your Comment", response.data)

        response = self.client.post(
            "/comments/1/edit",
            data={
                "comment-title": "Updated comment title",
                "comment-text": "Updated comment text."
            },
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Updated comment title", response.data)
        self.assertIn(b"Updated comment text.", response.data)
        self.assertIn(b'href="/comments/1/edit"', response.data)
        self.assertIn(b'action="/comments/1/delete"', response.data)
        self.assertEqual(
            database.get_comment(1)["title"],
            "Updated comment title"
        )

    def test_empty_comment_edit_is_rejected(self):
        original_title = database.get_comment(1)["title"]

        response = self.client.post(
            "/comments/1/edit",
            data={
                "comment-title": "",
                "comment-text": ""
            }
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(database.get_comment(1)["title"], original_title)

    def test_delete_comment_route(self):
        response = self.client.post(
            "/comments/1/delete",
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertIsNone(database.get_comment(1))
        self.assertNotIn(b"This really resonated with me", response.data)

    def test_missing_comment_routes_return_404(self):
        self.assertEqual(self.client.get("/comments/9999/edit").status_code, 404)
        self.assertEqual(self.client.post("/comments/9999/delete").status_code, 404)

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

    def test_post_and_comment_text_is_html_escaped(self):
        unsafe_text = "<script>alert(1)</script>"
        post_id = database.create_post(
            "Unsafe title",
            unsafe_text,
            unsafe_text,
            "2026-12-19"
        )

        post_response = self.client.get(f"/posts/{post_id}")
        self.assertIn(b"&lt;script&gt;alert(1)&lt;/script&gt;", post_response.data)
        self.assertNotIn(unsafe_text.encode(), post_response.data)

        comment_response = self.client.post(
            f"/posts/{post_id}/comments",
            data={
                "comment-title": "Unsafe comment",
                "comment-text": unsafe_text
            },
            follow_redirects=True
        )
        self.assertEqual(comment_response.status_code, 200)
        self.assertIn(
            b"&lt;script&gt;alert(1)&lt;/script&gt;",
            comment_response.data
        )
        self.assertNotIn(unsafe_text.encode(), comment_response.data)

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

    def test_fresh_database_loads_ten_starter_posts_and_photos(self):
        original_path = database.DB_PATH
        fresh_path = Path(self.temp_folder.name) / "fresh_blog.db"
        database.DB_PATH = fresh_path

        try:
            posts = database.get_all_posts()
        finally:
            database.DB_PATH = original_path

        self.assertEqual(len(posts), 10)
        posts_with_photos = [post for post in posts if post["image_path"]]
        self.assertEqual(len(posts_with_photos), 6)

        for post in posts_with_photos:
            photo_path = Path(app.static_folder) / post["image_path"]
            self.assertTrue(photo_path.is_file(), photo_path)

    def test_create_post_with_photo_upload(self):
        static_folder = Path(self.temp_folder.name) / "static"
        sample_photo = (
            Path(__file__).parent
            / "static"
            / "uploads"
            / "0378ba4858ac4ed8b8534a00b26b9742.jpg"
        )

        with patch.object(app, "_static_folder", str(static_folder)):
            with sample_photo.open("rb") as photo:
                response = self.client.post(
                    "/posts/new",
                    data={
                        "post-title": "Photo Upload Test",
                        "post-body": "A post with a photo.",
                        "post-tags": "Photos",
                        "post-image-alt": "A tabby cat looks at handmade blue flowers.",
                        "post-image": (BytesIO(photo.read()), "cover.jpg")
                    },
                    follow_redirects=True
                )

            self.assertEqual(response.status_code, 200)
            self.assertIn(b"post-image-frame", response.data)

            post = next(
                post for post in database.get_all_posts()
                if post["title"] == "Photo Upload Test"
            )
            self.assertTrue(post["image_path"].startswith("uploads/"))
            self.assertEqual(
                post["image_alt"],
                "A tabby cat looks at handmade blue flowers."
            )
            saved_photo = static_folder / post["image_path"]
            self.assertTrue(saved_photo.is_file())

            homepage = self.client.get("/")
            self.assertIn(b"post-thumbnail", homepage.data)
            photo_response = self.client.get(
                f"/static/{post['image_path']}"
            )
            self.assertEqual(photo_response.status_code, 200)
            photo_response.close()

    def test_photo_upload_requires_alt_text(self):
        before = len(database.get_all_posts())

        response = self.client.post(
            "/posts/new",
            data={
                "post-title": "Photo Without Description",
                "post-body": "The photo description should be required.",
                "post-tags": "Photos",
                "post-image": (
                    BytesIO(b"\xff\xd8\xff" + b"valid test image"),
                    "photo.jpg"
                )
            }
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn(b"Add a description for the photo", response.data)
        self.assertEqual(len(database.get_all_posts()), before)

    def test_invalid_photo_upload_is_rejected(self):
        before = len(database.get_all_posts())

        response = self.client.post(
            "/posts/new",
            data={
                "post-title": "Invalid Photo Test",
                "post-body": "This should not be saved.",
                "post-tags": "",
                "post-image-alt": "An invalid image file.",
                "post-image": (BytesIO(b"not an image"), "cover.png")
            }
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn(b"not a valid image", response.data)
        self.assertEqual(len(database.get_all_posts()), before)

    def test_oversized_photo_upload_shows_413_page(self):
        response = self.client.post(
            "/posts/new",
            data={
                "post-title": "Large Photo Test",
                "post-body": "This image is too large.",
                "post-tags": "",
                "post-image-alt": "A large image.",
                "post-image": (
                    BytesIO(b"x" * (8 * 1024 * 1024 + 1)),
                    "large.jpg"
                )
            }
        )

        self.assertEqual(response.status_code, 413)
        self.assertIn(b"Error 413", response.data)

    def test_edit_post_can_replace_and_remove_photo(self):
        static_folder = Path(self.temp_folder.name) / "static"
        upload_folder = static_folder / "uploads"
        upload_folder.mkdir(parents=True)
        original_photo = upload_folder / "original.png"
        original_photo.write_bytes(b"original photo")
        database.update_post(
            1,
            "Learning to Slow Down",
            database.get_post(1)["content"],
            database.get_post(1)["excerpt"],
            "2026-12-19",
            "uploads/original.png",
            "An original post image."
        )

        sample_photo = (
            Path(__file__).parent
            / "static"
            / "uploads"
            / "0378ba4858ac4ed8b8534a00b26b9742.jpg"
        )

        with patch.object(app, "_static_folder", str(static_folder)):
            with sample_photo.open("rb") as photo:
                replace_response = self.client.post(
                    "/posts/1/edit",
                    data={
                        "post-title": "Updated Photo Post",
                        "post-body": "Updated content.",
                        "post-tags": "Life",
                        "post-image-alt": "A tabby cat looks at handmade blue flowers.",
                        "post-image": (BytesIO(photo.read()), "replacement.jpg")
                    }
                )

            self.assertEqual(replace_response.status_code, 302)
            replaced_post = database.get_post(1)
            self.assertNotEqual(
                replaced_post["image_path"],
                "uploads/original.png"
            )
            self.assertEqual(
                replaced_post["image_alt"],
                "A tabby cat looks at handmade blue flowers."
            )
            self.assertTrue(original_photo.is_file())
            self.assertTrue((static_folder / replaced_post["image_path"]).is_file())

            remove_response = self.client.post(
                "/posts/1/edit",
                data={
                    "post-title": "Updated Photo Post",
                    "post-body": "Updated content.",
                    "post-tags": "Life",
                    "remove-image": "on"
                }
            )

        self.assertEqual(remove_response.status_code, 302)
        self.assertEqual(database.get_post(1)["image_path"], "")
        self.assertEqual(database.get_post(1)["image_alt"], "")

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
                response.close()
    
    def test_dynamic_post_count(self):
        response = self.client.get("/")

        self.assertIn(
            b"Showing 10 posts",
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
            b"Showing 11 posts",
            response.data
        )

        self.assertIn(
            b"Dynamic Test Post",
            response.data
        )

    def test_dynamic_comment_count(self):
        response = self.client.get("/posts/1")

        self.assertIn(
            b"Comments (3)",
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
            b"Comments (4)",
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
            len(database.get_comments(1)), 3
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

    def test_deleting_post_keeps_starter_photo_file(self):
        post = database.get_post(5)
        photo_path = Path(app.static_folder) / post["image_path"]

        response = self.client.post("/posts/5/delete")

        self.assertEqual(response.status_code, 302)
        self.assertIsNone(database.get_post(5))
        self.assertTrue(photo_path.is_file())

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
