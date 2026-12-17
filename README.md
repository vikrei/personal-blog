
# Personal Blogging Application

This is my project for the PRO1002 Backend Essentials course at Oslo Nye Fagskole.

The goal is to create a personal blogging application where users can read posts and leave comments. The project is being developed step by step as I progress through the course.

## Current Progress

At this stage, the project includes a basic frontend built with HTML, CSS and JavaScript.

- A homepage with example blog posts.
- A separate page for reading a blog post (only one available right now)
- Example comments and a form that can be shown or hidden.
- A page with a form for creating new posts.
- Basic responsive styling.
- Separate Python files for practicing variables, classes and objects.

The forms are currently frontend prototypes. New posts and comments are not saved yet.

The homepage now uses Jinja2 to display example posts stored in Python. Each post has its own URL and can display its title, date, tags, content and comments.

The HTML templates use inheritance through `base.html`, which contains the shared page layout, navigation and static file links.

The data is still temporary and stored in `app.py`. SQLite and saving form submissions will be implemented later.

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
New posts and comments are not stored yet.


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

The generated `blog.db` file is excluded from Git.
It can be recreated using the SQL setup file.


## Python Database Module

The project includes a separate `database.py` module for working with SQLite.

It supports CRUD operations for blog posts and comments, as well as retrieving posts, comments and tags.

SQL queries use parameterised statements to reduce the risk of SQL injection.

## Database Testing

Automated database tests are stored in `test_database.py`.

The tests use temporary SQLite databases, so the main blog database is not modified.

To run all tests:

    python3 -m unittest discover -v

The database module is not connected to the Flask application yet. This will be done in the next stage.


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

After installing the dependencies, create the database if it does not exist yet:

    sqlite3 blog.db < database/setup.sql

Run this setup command only once for a new database.

Start the Flask development server:

    python -m flask --app app run --debug --port 5001

Open http://127.0.0.1:5001/ in a browser.

### Testing

Run all automated tests with:

    python -m unittest discover -v

The tests use temporary databases and do not modify the local blog.db file.

### Future Improvements

Post editing, deleting posts through the website, search and additional security checks will be implemented later.

## Project Structure

- `app.py` - Main Flask application and routes.
- `templates/` - HTML templates rendered by Flask.
  - `base.html` - Shared HTML layout used by other templates.
  - `index.html` - Homepage with example blog posts.
  - `post.html` - Individual blog post page.
  - `create-post.html` - Form for creating new posts.
- `static/` - Static frontend files.
  - `style.css` - Website styling.
  - `script.js` - JavaScript interactivity.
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
