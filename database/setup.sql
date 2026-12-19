
PRAGMA foreign_keys = ON;

-- Blog posts
CREATE TABLE posts (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    excerpt TEXT,
    published_at TEXT NOT NULL,
    updated_at TEXT,
    image_path TEXT,
    image_alt TEXT NOT NULL DEFAULT ''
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

-- Starter content captured from the current blog database.

INSERT INTO posts (id, title, content, excerpt, published_at, updated_at, image_path) VALUES
(1, 'Learning to Slow Down', 'Sometimes productivity is not about doing more, but about giving yourself enough space to think.', 'Sometimes productivity is not about doing more.', '2026-10-18', NULL, NULL),
(2, 'Why I Started Keeping Notes Again', 'I stopped trying to make every note useful and started writing down small things I did not want to forget.', 'Small thoughts worth remembering.', '2026-10-12', NULL, NULL),
(3, 'Making Things Without a Plan', 'Not every project needs to begin with a perfect idea. Sometimes the interesting part is discovering it while working.', 'Not every project needs a perfect plan.', '2026-10-05', NULL, NULL),
(4, 'My First Database Post', 'This is my first blog post saved in SQLite! Fun fun', 'This is my first blog post saved in SQLite! Fun fun', '2026-12-17', NULL, NULL),
(5, 'How to Handle Exams Stress', 'Always remember that your health is number one priority: sleep well, eat well, don''t skip gym. Today my boyfriend gifted me a watercolor set and I remembered that I haven''t relaxed in a few days now. I took some time to draw and it worked wonders. Try to always find time for the things you love in life.', 'Always remember that your health is number one priority: sleep well, eat well, don''t skip gym. Today my boyfriend gifted me a watercolor set and I remembered th', '2026-12-18', '2026-12-18', 'uploads/33dc774887e04b4083e674feb340465a.jpeg'),
(6, 'Handmade Flowers', 'We all know flowers are beautiful and gifting a bouquet is a fine gesture from any man to a woman. It is a shame that they don''t last long enough for us to admire them. When looking for new DIY projects I stumbled upon pipecleaner flowers, and guess what, I bought the materials and made an everlasting bouquet for myself the same day.', 'We all know flowers are beautiful and gifting a bouquet is a fine gesture from any man to a woman. It is a shame that they don''t last long enough for us to admi', '2026-12-18', NULL, 'uploads/0378ba4858ac4ed8b8534a00b26b9742.jpg'),
(7, 'Funny Photo', 'My small sister just found this photo of me, I am about 7 years old here. I just thought it would be funny to share.', 'My small sister just found this photo of me, I am about 7 years old here. I just thought it would be funny to share.', '2026-12-18', NULL, 'uploads/a081cc96a29140729b07b99a266a23c8.jpg'),
(8, 'Upcoming Puppy', 'I am very happy to share that I am going to be a dog mom soon. My first dog is a family dog and he currently lives with my parents. I cannot imagine my life without a dog anymore, and after moving out I felt deeply lonely. So good news! I am getting a baby girl in January 2027! Her name is gonna be Lilou and she is a Chinese Crested Dog.', 'I am very happy to share that I am going to be a dog mom soon. My first dog is a family dog and he currently lives with my parents. I cannot imagine my life wit', '2026-12-19', NULL, 'uploads/06a0d72c52e9459eadad1646fb20afbc.jpg'),
(9, 'Side Hustle', 'Since I am an online student, I miss having a good income. I worked two very physical and high-paced jobs before and it was simply so hard on me that I decided to learn something completely new. Still, I miss doing things with my hands. So this summer, 2026, I decided to make organic handmade scented candles, 100 pieces! They are intended for selling and I hope it will go well.', 'Since I am an online student, I miss having a good income. I worked two very physical and high-paced jobs before and it was simply so hard on me that I decided ', '2026-12-19', NULL, 'uploads/c4c97daf77284ed1907c61a658f38a79.jpg'),
(10, 'Coloring Hobby', 'Another hobby of mine is coloring books. It is so relaxing! Sometimes when you don''t know what to draw, you can just color things. It is beyond genius.', 'Another hobby of mine is coloring books. It is so relaxing! Sometimes when you don''t know what to draw, you can just color things. It is beyond genius.', '2026-12-19', NULL, 'uploads/1ef0f30ab8e1473094e75da58ddac18b.jpg');

UPDATE posts
SET image_alt = CASE image_path
    WHEN 'uploads/33dc774887e04b4083e674feb340465a.jpeg' THEN
        'Watercolor painting of a yellow duck, a blue jellyfish, an orange bird and a rainbow of colors.'
    WHEN 'uploads/0378ba4858ac4ed8b8534a00b26b9742.jpg' THEN
        'A tabby cat looks at handmade blue pipe-cleaner flowers in a small vase.'
    WHEN 'uploads/a081cc96a29140729b07b99a266a23c8.jpg' THEN
        'A young girl in a light blue outfit stands on a shaded path in a park.'
    WHEN 'uploads/06a0d72c52e9459eadad1646fb20afbc.jpg' THEN
        'A small black-and-tan puppy sleeps curled up on a wooden floor.'
    WHEN 'uploads/c4c97daf77284ed1907c61a658f38a79.jpg' THEN
        'Four handmade candles in glass jars in cream, pink, peach and lavender.'
    WHEN 'uploads/1ef0f30ab8e1473094e75da58ddac18b.jpg' THEN
        'An open coloring book shows a brightly colored diner illustration on a blue cutting mat.'
    ELSE image_alt
END
WHERE image_path IS NOT NULL;

UPDATE posts SET excerpt = substr(content, 1, 150);

INSERT INTO comments (id, post_id, title, text, created_at) VALUES
(1, 1, 'This really resonated with me', 'Rest is sometimes part of the work too.', '2026-10-18'),
(2, 1, 'A good reminder', 'It is easy to forget this when everything feels so fast.', '2026-10-19'),
(3, 4, 'Test Comment', 'I hope this works fine', '2026-12-17'),
(4, 1, 'Wise Words', 'This is helpful in everyday life', '2026-12-18'),
(5, 6, 'Kitty', 'That is my cat Prince, but I just call him Pin'' cuz he''s too funny', '2026-12-18');

INSERT INTO tags (id, name) VALUES
(1, 'Life'),
(2, 'Thoughts'),
(3, 'Writing'),
(4, 'Memory'),
(5, 'Creativity'),
(6, 'Projects'),
(7, 'Testing'),
(8, 'Studies'),
(9, 'life'),
(10, 'studies'),
(11, 'art'),
(12, 'Art'),
(13, 'Childhood'),
(14, 'Funny'),
(15, 'Pets'),
(16, 'Work');

INSERT INTO post_tags (post_id, tag_id) VALUES
(1, 1),
(1, 2),
(2, 3),
(2, 4),
(3, 5),
(3, 6),
(4, 1),
(4, 7),
(4, 8),
(5, 1),
(5, 8),
(5, 12),
(6, 1),
(6, 12),
(7, 1),
(7, 13),
(7, 14),
(8, 1),
(8, 15),
(9, 1),
(9, 12),
(9, 16),
(10, 1),
(10, 12);
