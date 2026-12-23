# Bugly

AI-assisted Python error analysis and practice exercises.

[Live demo](https://bugly-eight.vercel.app)

Bugly helps learners understand tracebacks, inspect a suggested correction and practise explaining the same kind of error. Google Gemini produces structured explanations, generates exercises and evaluates written answers.

## Features

- Explanations, hints and suggested fixes in Uzbek, Russian and English
- Optional source code with a line-by-line comparison of the proposed correction
- AI-generated exercises with correct, partial and incorrect verdicts
- Anonymous browser sessions with reference answers stored on the server
- Responsive interface, light and dark themes, clipboard support and reduced-motion support

## Stack

Python, Django, Django REST Framework, PostgreSQL, Google Gemini API, HTML, CSS and JavaScript.

## Run locally

Use Python 3.12 or newer.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Fill in your Gemini key, model and a Django secret key in .env. For local use, set DJANGO_DEBUG=true. With an empty DATABASE_URL, Django uses SQLite.

```powershell
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py runserver
```

## API

| Endpoint | Request | Result |
|---|---|---|
| POST /api/debug/ | error_message, optional source_code and language | cause, hint, fix, corrected_code |
| POST /api/practice/ | error_message, optional language | id, question, code |
| POST /api/practice/answer/ | practice_id, answer | verdict, feedback |

Exercise requests use the same browser session cookie. Another session receives 404 when trying to answer the exercise.

## AI and limitations

Submitted text and code are sent to Google Gemini. Review suggestions before applying them. AI explanations and exercise feedback can be inaccurate. Provider limits or outages can interrupt requests. Code is treated as text.

I wrote the backend while learning Django and used AI coding assistance for explanations, debugging, API checks, frontend implementation and deployment.

## Deployment

The repository includes a Vercel Python entry point. Configure the environment variables from .env.example, use a persistent PostgreSQL database and apply migrations before opening the site.
