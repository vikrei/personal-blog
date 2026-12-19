
# Personal Blogging Application

This is my project for the PRO1002 Backend Essentials course at Oslo Nye Fagskole.

The goal is to create a personal blogging application where users can read posts and leave comments. The project is being developed step by step as I progress through the course.



## Current Progress

The application now uses Flask, Jinja2 and SQLite.

Implemented features:
- Display blog posts stored in SQLite.
- Open individual blog posts with comments and tags.
- Create, edit and delete blog posts.
- Upload a JPG, PNG, or WebP photo with a post (up to 8 MB).
- Add a text description for each uploaded photo for screen readers.
- Show post photos in fixed horizontal 4:3 frames on post pages and homepage
  previews.
- Add comments to existing posts.
- Edit and delete comments from their post page.
- Filter posts by tags.
- Display dynamic post and comment counts.
- Store data between server restarts.
- Handle invalid form submissions.
- Display custom error pages for HTTP 400, 404 and 413.
- Support keyboard skip navigation, visible focus, descriptive image text and
  screen-reader announcements for form errors and expandable comment forms.
- Run automated tests using Python's unittest module.

The database logic is separated into `database.py`.
The database schema and sample data are stored in `database/setup.sql`.

Future improvements include search, user accounts and additional security measures.

## Known Limitations

- The application has no user accounts or access control. Anyone who can access
  it can create, edit or delete posts and comments.
- Comment authorship is not tracked, so comments cannot be tied to individual
  commenters.
- Forms do not include CSRF protection. This project is intended as a local
  coursework demonstration.


## How to Run

1. Download or clone the repository.
2. Open the project folder in VS Code.
3. Create and activate a Python virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install the required packages:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Start the Flask development server:

   ```bash
   python -m flask --app app run --debug --port 5001
   ```

6. Open http://127.0.0.1:5001/ in a browser.

The frontend is now served through Flask using Jinja2 templates.
New posts and comments are stored in SQLite.


## SQLite Database Setup

The project uses SQLite for storing blog posts, comments and tags.

The database structure and example data are defined in
`database/setup.sql`.

To create the local database, open the project folder
in a terminal and run:

    sqlite3 blog.db

Inside SQLite, execute:

    .read database/setup.sql

To check the tables:

    .tables

To exit:

    .quit

The generated `blog.db` file is excluded from Git. The starter dataset in
`database/setup.sql` is the project's permanent source copy and contains the
10 posts, their tags and comments. On the first request, the app creates a
local `blog.db` from this file if one does not already exist.

Uploaded post photos are stored in `static/uploads/` and travel with the
project. Changes and deletions made in a local `blog.db` do not change the
starter dataset in `database/setup.sql`.


## Python Database Module

The project includes a separate `database.py` module for working with SQLite.

It supports CRUD operations for blog posts and comments, as well as retrieving posts, comments and tags.

SQL queries use parameterised statements to reduce the risk of SQL injection.

## Database Testing

Automated database tests are stored in `test_database.py`.

The tests use temporary SQLite databases, so the main blog database is not modified.

To run all tests:

    python3 -m unittest discover -v

The database module is connected to the Flask application through the routes in app.py.


## Flask and SQLite Integration

The Flask application now uses SQLite to store and retrieve blog posts and comments.

The database logic is separated into `database.py`, while `app.py` handles HTTP requests and renders Jinja2 templates.

### Current Features

- Display blog posts from SQLite on the homepage.
- Open individual posts with their comments and tags.
- Create new blog posts.
- Add comments to existing posts.
- Filter posts by tags.
- Keep saved data after restarting the server.

### Running the Application

After installing the dependencies, start the Flask development server. The
app creates `blog.db` from `database/setup.sql` on the first request if needed.

Start the Flask development server:

    python -m flask --app app run --debug --port 5001

Open http://127.0.0.1:5001/ in a browser.

### Testing

Run all automated tests with:

    python -m unittest discover -v

The tests use temporary databases and do not modify the local blog.db file.

## Flask Routing

The Flask application uses routes to connect URLs to Python functions.

The main routes are:

- `/` - Displays all blog posts or posts filtered by tag.
- `/posts/<int:post_id>` - Displays an individual blog post.
- `/tags/<tag_name>` - Displays posts with the selected tag.
- `/posts/new` - Displays the creation form and saves new posts.
- `/posts/<int:post_id>/comments` - Saves a comment using POST.
- `/comments/<int:comment_id>/edit` - Displays and processes the comment edit form.
- `/comments/<int:comment_id>/delete` - Deletes a comment using POST.
- `/posts/<int:post_id>/delete` - Deletes a post using POST.
- `/posts/<int:post_id>/edit` - Displays and processes the edit form.

Flask uses Jinja2 templates to display dynamic content from SQLite.

The templates use `url_for()` to generate links to pages and static files.

CSS and JavaScript are stored in the `static` folder.


## Project Structure

- `app.py` - Main Flask application and routes.
- `templates/` - HTML templates rendered by Flask.
    - `base.html` - Shared HTML layout used by other templates.
    - `index.html` - Homepage with example blog posts.
    - `post.html` - Individual blog post page.
    - `create-post.html` - Form for creating new posts.
    - `edit-post.html` - Form for editing an existing blog post.
    - `edit-comment.html` - Form for editing a comment.
    - `400.html` - Custom bad request error page.
    - `413.html` - Custom upload too large error page.
    - `404.html` - Custom page not found error page.
- `static/` - Static frontend files.
    - `style.css` - Website styling.
    - `script.js` - JavaScript interactivity.
    - `uploads/` - Starter and uploaded post photos.
- `modules.py` - BlogPost and Comment classes.
- `python-practice.py` - Python fundamentals practice.
- `test_blog.py` - Automated Python tests.
- `database.py` - SQLite database functions and CRUD operations.
- `test_database.py` - Automated database tests.
- `test_app.py` - Flask and SQLite integration tests.
- `practice/` - Server-side learning exercises.
    - `socket_server.py` - Basic socket and HTTP server practice.
- `backend-plan.md` - Planned backend routes and data structure.
- `requirements.txt` - Python packages required for the project.
- `README.md` - Project documentation.
