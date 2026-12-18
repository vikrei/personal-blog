import sqlite3
from pathlib import Path
from threading import Lock


DB_PATH = Path(__file__).with_name("blog.db")
_image_schema_ready = set()
_database_init_lock = Lock()


def _initialize_database_if_missing():
    with _database_init_lock:
        if DB_PATH.exists():
            return

        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        setup_file = Path(__file__).parent / "database" / "setup.sql"
        connection = sqlite3.connect(DB_PATH)
        try:
            connection.executescript(setup_file.read_text(encoding="utf-8"))
        finally:
            connection.close()


def get_connection():
    _initialize_database_if_missing()
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    # Add the image column to existing local databases on first use.
    db_key = str(DB_PATH.resolve())
    with _database_init_lock:
        if db_key not in _image_schema_ready:
            columns = connection.execute("PRAGMA table_info(posts)").fetchall()
            if columns:
                if not any(column["name"] == "image_path" for column in columns):
                    connection.execute(
                        "ALTER TABLE posts ADD COLUMN image_path TEXT"
                    )
                    connection.commit()
                _image_schema_ready.add(db_key)

    return connection

def _fetch_all(query, parameters=()):
    connection = get_connection()

    try:
        return connection.execute(query, parameters).fetchall()
    finally:
        connection.close()


def _fetch_one(query, parameters=()):
    connection = get_connection()

    try:
        return connection.execute(query, parameters).fetchone()
    finally:
        connection.close()


def _write(query, parameters=(), return_id=False):
    connection = get_connection()

    try:
        cursor = connection.execute(query, parameters)
        connection.commit()

        if return_id:
            return cursor.lastrowid

        return cursor.rowcount

    finally:
        connection.close()

#######################################
# READ operations
#######################################

def get_all_posts():
    return _fetch_all(
        "SELECT * FROM posts ORDER BY published_at DESC, id DESC"
    )


def get_post(post_id):
    return _fetch_one(
        "SELECT * FROM posts WHERE id = ?",
        (post_id,)
    )


def get_comments(post_id):
    return _fetch_all(
        """
        SELECT * FROM comments
        WHERE post_id = ?
        ORDER BY created_at, id
        """,
        (post_id,)
    )


def get_comment(comment_id):
    return _fetch_one(
        "SELECT * FROM comments WHERE id = ?",
        (comment_id,)
    )


def get_tags(post_id):
    return _fetch_all(
        """
        SELECT tags.name
        FROM tags
        JOIN post_tags ON post_tags.tag_id = tags.id
        WHERE post_tags.post_id = ?
        ORDER BY tags.name
        """,
        (post_id,)
    )


def get_posts_by_tag(tag_name):
    return _fetch_all(
        """
        SELECT posts.*
        FROM posts
        JOIN post_tags ON post_tags.post_id = posts.id
        JOIN tags ON tags.id = post_tags.tag_id
        WHERE tags.name = ?
        ORDER BY posts.published_at DESC, posts.id DESC
        """,
        (tag_name,)
    )

#######################################
# CREATE, UPDATE and DELETE blog posts
#######################################

def create_post(title, content, excerpt, published_at, image_path=None):
    return _write(
        """
        INSERT INTO posts (title, content, excerpt, published_at, image_path)
        VALUES (?, ?, ?, ?, ?)
        """,
        (title, content, excerpt, published_at, image_path),
        return_id=True
    )


def update_post(post_id, title, content, excerpt, updated_at, image_path=None):
    return _write(
        """
        UPDATE posts
        SET title = ?, content = ?, excerpt = ?, updated_at = ?,
            image_path = COALESCE(?, image_path)
        WHERE id = ?
        """,
        (title, content, excerpt, updated_at, image_path, post_id)
    )


def delete_post(post_id):
    return _write(
        "DELETE FROM posts WHERE id = ?",
        (post_id,)
    )

#######################################
# CREATE, UPDATE and DELETE comments
#######################################

def create_comment(post_id, title, text, created_at):
    return _write(
        """
        INSERT INTO comments (post_id, title, text, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (post_id, title, text, created_at),
        return_id=True
    )


def update_comment(comment_id, title, text):
    return _write(
        """
        UPDATE comments
        SET title = ?, text = ?
        WHERE id = ?
        """,
        (title, text, comment_id)
    )


def delete_comment(comment_id):
    return _write(
        "DELETE FROM comments WHERE id = ?",
        (comment_id,)
    )

def save_post_tags(post_id, tag_names):
    connection = get_connection()
    try:
        for name in tag_names:
            connection.execute(
                "INSERT OR IGNORE INTO tags (name) VALUES (?)",
                (name,)
            )

            tag = connection.execute(
                "SELECT id FROM tags WHERE name = ?",
                (name,)
            ).fetchone()

            connection.execute(
                "INSERT OR IGNORE INTO post_tags (post_id, tag_id) VALUES (?, ?)",
                (post_id, tag["id"])
            )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def replace_post_tags(post_id, tag_names):
    connection = get_connection()

    try:
        # Remove old tag connections
        connection.execute(
            "DELETE FROM post_tags WHERE post_id = ?",
            (post_id,)
        )

        # Add new tag connections
        for name in tag_names:
            connection.execute(
                "INSERT OR IGNORE INTO tags (name) VALUES (?)",
                (name,)
            )

            tag = connection.execute(
                "SELECT id FROM tags WHERE name = ?",
                (name,)
            ).fetchone()

            connection.execute(
                """
                INSERT INTO post_tags (post_id, tag_id)
                VALUES (?, ?)
                """,
                (post_id, tag["id"])
            )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
