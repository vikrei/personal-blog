
# Backend Planning - Personal Blogging Application

## Overview

The backend will be responsible for handling requests from the browser, providing blog posts, and accepting new posts and comments.

I plan to use Flask for the server, Jinja2 for HTML templates, and SQLite for storing data later in the project.

## Planned Routes

| Method | Route | Purpose |
| --- | --- | --- |
| GET | / | Display all blog posts |
| GET | /posts/<int:post_id> | Display one post and its comments |
| GET | /posts/new | Display the new post form |
| POST | /posts/new | Receive and save a new post |
| POST | /posts/<int:post_id>/comments | Receive and save a comment |

## Blog Post Data

Each blog post will include:
- Title
- Content
- Date of publication
- Tags

## Comment Data

Each comment will include:
- Title
- Date
- Comment text
- A reference to its blog post

## How It Will Work

1. The browser sends an HTTP request to the Flask server.
2. Flask checks which route was requested.
3. Python prepares the appropriate blog data.
4. Jinja2 uses the data to generate an HTML page.
5. The server sends the HTML response back to the browser.

## Future Development

Later, SQLite will store blog posts and comments instead of keeping example content directly in HTML.

I also plan to add post editing, tag filtering and search as the project develops.

This document is a plan. The routes and database functionality have not been implemented yet.
