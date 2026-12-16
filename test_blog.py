
import unittest
from modules import BlogPost


class TestBlogPost(unittest.TestCase):

    def test_existing_tag(self):
        post = BlogPost("My Post", "Hello world!", ["life", "personal"])
        self.assertTrue(post.has_tag("life"))

    def test_missing_tag(self):
        post = BlogPost("My Post", "Hello world!", ["life", "personal"])
        self.assertFalse(post.has_tag("travel"))


if __name__ == "__main__":
    unittest.main()
