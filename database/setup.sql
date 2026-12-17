
PRAGMA foreign_keys = ON;

-- Blog posts
CREATE TABLE posts (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    excerpt TEXT,
    published_at TEXT NOT NULL,
    updated_at TEXT
);

-- Comments belonging to posts
CREATE TABLE comments (
    id INTEGER PRIMARY KEY,
    post_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    text TEXT NOT NULL,
    created_at TEXT NOT NULL,

    FOREIGN KEY (post_id)
        REFERENCES posts(id)
        ON DELETE CASCADE
);

-- Unique tags
CREATE TABLE tags (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

-- Connection between posts and tags
CREATE TABLE post_tags (
    post_id INTEGER NOT NULL,
    tag_id INTEGER NOT NULL,

    PRIMARY KEY (post_id, tag_id),

    FOREIGN KEY (post_id)
        REFERENCES posts(id)
        ON DELETE CASCADE,

    FOREIGN KEY (tag_id)
        REFERENCES tags(id)
        ON DELETE CASCADE
);


-- Example blog posts
INSERT INTO posts
(id, title, content, excerpt, published_at)
VALUES
(
    1,
    'Learning to Slow Down',
    'Sometimes productivity is not about doing more, but about giving yourself enough space to think.',
    'Sometimes productivity is not about doing more.',
    '2026-10-18'
),
(
    2,
    'Why I Started Keeping Notes Again',
    'I stopped trying to make every note useful and started writing down small things I did not want to forget.',
    'Small thoughts worth remembering.',
    '2026-10-12'
),
(
    3,
    'Making Things Without a Plan',
    'Not every project needs to begin with a perfect idea. Sometimes the interesting part is discovering it while working.',
    'Not every project needs a perfect plan.',
    '2026-10-05'
);

-- Example comments
INSERT INTO comments
(id, post_id, title, text, created_at)
VALUES
(
    1,
    1,
    'This really resonated with me',
    'Rest is sometimes part of the work too.',
    '2026-10-18'
),
(
    2,
    1,
    'A good reminder',
    'It is easy to forget this when everything feels so fast.',
    '2026-10-19'
);

-- Example tags
INSERT INTO tags (id, name)
VALUES
(1, 'Life'),
(2, 'Thoughts'),
(3, 'Writing'),
(4, 'Memory'),
(5, 'Creativity'),
(6, 'Projects');

-- Connect posts with their tags
INSERT INTO post_tags (post_id, tag_id)
VALUES
(1, 1),
(1, 2),
(2, 3),
(2, 4),
(3, 5),
(3, 6);
