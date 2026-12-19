# Personal Blogging Application

This is my project for the PRO1002 Backend Essentials course at Oslo Nye Fagskole.

This app lets visitors read posts and comments, and create, edit and delete
content. It uses Flask, Jinja2 and SQLite.

## Features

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
- Use parameterised SQL queries and Jinja2 autoescaping to reduce injection
  risks.

## Known Limitations

- The application has no user accounts or access control. Anyone who can access
  it can create, edit or delete posts and comments.
- Comment authorship is not tracked, so comments cannot be tied to individual
  commenters.
- Forms do not include CSRF protection. This project is intended as a local
  coursework demonstration.

## Future Improvements

Possible improvements include search, user accounts and stronger request
protection.

## Setup and Run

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

## Database and Starter Content

On its first request, the app creates a local `blog.db` from
`database/setup.sql` if the database does not already exist. The SQL file is
the permanent source for the ten starter posts, their tags and comments.
Changes to a local database do not alter this source data.

The local `blog.db` is excluded from Git. Starter photos are included in
`static/uploads/`; new uploads are saved in that folder too.

## Tests

The automated tests cover Flask routes, post and comment flows, and database
operations. They use temporary SQLite databases and do not modify the local
`blog.db`.

Run the full suite from the project folder:

```bash
python -m unittest discover -v
```

## Main Routes

- `/` - Displays all blog posts or posts filtered by tag.
- `/posts/<int:post_id>` - Displays an individual blog post.
- `/tags/<tag_name>` - Displays posts with the selected tag.
- `/posts/new` - Displays the creation form and saves new posts.
- `/posts/<int:post_id>/comments` - Saves a comment using POST.
- `/comments/<int:comment_id>/edit` - Displays and processes the comment edit form.
- `/comments/<int:comment_id>/delete` - Deletes a comment using POST.
- `/posts/<int:post_id>/delete` - Deletes a post using POST.
- `/posts/<int:post_id>/edit` - Displays and processes the edit form.
- `/guidelines` - Displays the privacy and community guidelines.

## Project Structure

- `app.py` - Flask routes and request handling.
- `database.py`, `database/setup.sql` - SQLite access, schema and starter data.
- `templates/` - Jinja2 pages using the shared base template.
- `static/` - Styles, JavaScript and post photos.
- `test_app.py`, `test_database.py`, `test_blog.py` - Automated tests.
- `modules.py`, `python-practice.py`, `practice/` - Course practice exercises.
- `requirements.txt` - Python dependencies.
