
import sqlite3
import tempfile
import unittest
from pathlib import Path

import database


class TestDatabase(unittest.TestCase):

    def setUp(self):
        # Create a temporary database for each test
        self.temp_folder = tempfile.TemporaryDirectory()

        self.original_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_folder.name) / "test_blog.db"

        # Load the database schema and example data
        setup_file = Path(__file__).parent / "database" / "setup.sql"

        connection = sqlite3.connect(database.DB_PATH)

        try:
            connection.executescript(
                setup_file.read_text(encoding="utf-8")
            )
        finally:
            connection.close()

    def tearDown(self):
        database.DB_PATH = self.original_path
        self.temp_folder.cleanup()

    def test_read_operations(self):
        posts = database.get_all_posts()

        self.assertEqual(len(posts), 10)
        self.assertEqual(
            database.get_post(1)["title"],
            "Learning to Slow Down"
        )
        self.assertEqual(len(database.get_comments(1)), 3)
        self.assertEqual(len(database.get_tags(1)), 2)
        self.assertEqual(len(database.get_posts_by_tag("Life")), 8)
        self.assertIsNone(database.get_post(999))

    def test_post_crud(self):
        post_id = database.create_post(
            "Test Post",
            "This is a test.",
            "Test excerpt",
            "2026-12-17"
        )

        self.assertEqual(
            database.get_post(post_id)["title"],
            "Test Post"
        )

        updated_rows = database.update_post(
            post_id,
            "Updated Post",
            "Updated content",
            "Updated excerpt",
            "2026-12-17"
        )

        self.assertEqual(updated_rows, 1)
        self.assertEqual(
            database.get_post(post_id)["title"],
            "Updated Post"
        )

        database.delete_post(post_id)

        self.assertIsNone(database.get_post(post_id))

    def test_comment_crud(self):
        comment_id = database.create_comment(
            1,
            "Test Comment",
            "Hello!",
            "2026-12-17"
        )

        database.update_comment(
            comment_id,
            "Edited Comment",
            "Updated text"
        )

        comments = database.get_comments(1)

        self.assertTrue(
            any(c["title"] == "Edited Comment" for c in comments)
        )
        self.assertEqual(
            database.get_comment(comment_id)["title"],
            "Edited Comment"
        )

        database.delete_comment(comment_id)

        comments = database.get_comments(1)

        self.assertFalse(
            any(c["title"] == "Edited Comment" for c in comments)
        )
        self.assertIsNone(database.get_comment(comment_id))

    def test_foreign_key_validation(self):
        with self.assertRaises(sqlite3.IntegrityError):
            database.create_comment(
                9999,
                "Invalid Comment",
                "This post does not exist.",
                "2026-12-17"
            )

    def test_parameterised_query(self):
        result = database.get_posts_by_tag(
            "Life' OR 1=1 --"
        )

        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
