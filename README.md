# Coffice ☕💻

[![Tests](https://github.com/NugyTomas/coffice/actions/workflows/tests.yml/badge.svg)](https://github.com/NugyTomas/coffice/actions/workflows/tests.yml)

A web application for finding work-friendly cafés (Wi-Fi, power outlets, noise levels, etc.).

Users can suggest new cafés through a multi-step form.

> 🚧 **Status:** Work in progress, developed as part of my portfolio.

## Features implemented so far

- Search for cafés using Geoapify autocomplete, with automatic form filling
- Manually add a café with address autocomplete
- Automatically load opening hours from OpenStreetMap data
- Multi-step form with client-side and server-side validation
- Photo uploads with file type, size, and content validation
- Detection of cafés that are already in the database or are waiting for approval
- User registration and login (hashed passwords, CSRF protection)
- Only logged-in users can suggest cafés

## Technologies

Python, Flask, Flask-Login, Flask-WTF, SQLAlchemy (SQLite), JavaScript, Bootstrap 5, Geoapify API

## How to run it

1. Clone the repository:

   `git clone https://github.com/NugyTomas/coffice.git`

2. Create a virtual environment:

   `python -m venv .venv`

   Activate the virtual environment.

3. Install the dependencies:

   `pip install -r requirements.txt`

4. Sign up for a [Geoapify](https://www.geoapify.com/) account and obtain your API key.

5. Create your environment file by copying the example.

   **Linux / macOS:**

   `cp .env.example .env`

   **Windows (PowerShell):**

   `Copy-Item .env.example .env`

   **Windows (Command Prompt):**

   `copy .env.example .env`

   Fill in the required values in `.env`, including your Geoapify API key
   and a `SECRET_KEY` (used for sessions and CSRF protection).
   You can generate one with:

   `python -c "import secrets; print(secrets.token_hex(32))"`

6. Apply database migrations:

   `flask --app run.py db upgrade`

   Run it again after every git pull that includes a new migration.

7. Run the application:

   `python run.py`

## Planned Features

- [ ] Admin login and café suggestion approval
- [ ] Café listing and filtering
- [ ] Ability for users to suggest café changes and write reviews

## Testing

Install the development dependencies:

`pip install -r requirements-dev.txt`

Run the test suite:

`pytest`

The test suite creates its database schema using `db.create_all()` in the pytest application fixture, independently of the database migrations used by the application.

## Code quality

The project uses [Ruff](https://docs.astral.sh/ruff/) for linting and formatting. CI checks both on every pull request.

Check the code for problems:

`ruff check .`

Format the code:

`ruff format .`

„Guarded by CI“ se neříká, běžn
