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

## Technologies

Python, Flask, SQLAlchemy (SQLite), JavaScript, Bootstrap 5, Geoapify API

## How to run it

1. Clone the repository:

   `git clone https://github.com/NugyTomas/coffice.git`

2. Create a virtual environment:

   `python -m venv venv`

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

   Fill in the required values in `.env`, including your Geoapify API key.

6. Apply database migrations:

   `flask --app run.py db upgrade`

7. Run the application:

   `python run.py`

## Planned Features

- [ ] Admin login and café suggestion approval
- [ ] User registration and login
- [ ] Café listing and filtering
- [ ] Ability for users to suggest café changes and write reviews

## Testing

Install the development dependencies:

`pip install -r requirements-dev.txt`

Run the test suite:

`pytest`

The test suite creates its database schema using `db.create_all()` in the pytest application fixture, independently of the database migrations used by the application.