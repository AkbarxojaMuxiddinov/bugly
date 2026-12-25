# Bugly

AI-assisted Python error analysis and practice exercises.

[Live demo](https://bugly-eight.vercel.app)

Bugly helps learners understand tracebacks, inspect a suggested correction and practise explaining the same kind of error. Google Gemini produces structured explanations, generates exercises and evaluates written answers.

## Features

- Explanations, hints and suggested fixes in Uzbek, Russian and English
- Optional source code with a line-by-line comparison of the proposed correction
- Python reference links for matching errors
- Clickable Python lines in a find-the-error exercise, with a written explanation
- Separate server-side line checks and AI grading of the explanation
- Progressive simpler explanations through the “I did not understand” action
- AI-generated exercises with correct, partial and incorrect verdicts
- Account registration with email, session login and private analysis and exercise history
- Password reset by email with one-use links that expire after one hour
- Guest practice sessions with reference answers stored on the server
- Responsive interface, light and dark themes, clipboard support and reduced-motion support

## Stack

Python, Django, Django REST Framework, PostgreSQL, Google Gemini API, scikit-learn, HTML, CSS and JavaScript.

## How Bugly finds reference material

I strengthened retrieval-augmented generation (RAG) with Google Gemini embeddings. Eight Python error references are embedded using gemini-embedding-001 and stored in knowledge/embeddings.json. Each reference has a 3072-dimensional vector. The user query is embedded with RETRIEVAL_QUERY and compared against reference vectors using cosine similarity.

Semantic retrieval replaces the earlier TF-IDF search, allowing differently worded queries to match the same error. The best reference is sent to Gemini as context and displayed as a source link.

The initial similarity threshold is 0.58, checked with a few relevant and unrelated queries. It needs broader evaluation. If the index is missing, out of date or embedding retrieval fails, analysis continues without retrieved references. Each search makes an embedding API request, adding latency and provider usage.

After changing knowledge/python_errors.json or the embedding model, configure GEMINI_API_KEY and GEMINI_EMBEDDING_MODEL and run python build_embeddings.py. This sends reference texts to Google Gemini. Commit the rebuilt index with the knowledge changes and use the same embedding model in deployment.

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
| POST /api/debug/ | error_message, optional source_code and language | cause, hint, fix, corrected_code, sources |
| GET /api/line-exercise/ | optional exercise_id | id, title, question, code |
| POST /api/line-exercise/answer/ | exercise_id, selected_line, explanation, optional language | correct, feedback, evaluation, evaluation_status |
| POST /api/simplify/ | error_message, previous_cause, optional language | simplified explanation |
| POST /api/practice/ | error_message, optional language | id, question, code |
| POST /api/practice/answer/ | practice_id, answer | verdict, feedback |

Signed-in users access their own history across sessions. Guest exercises belong to the browser session. Other users cannot access an exercise by guessing its ID.

## AI and limitations

Submitted text and code are sent to Google Gemini. Review suggestions before applying them. AI explanations and exercise feedback can be inaccurate. Provider limits or outages can interrupt requests. Code is treated as text.

I wrote the backend while learning Django and used AI coding assistance for explanations, debugging, API checks, frontend implementation and deployment.

## Deployment

The repository includes a Vercel Python entry point. Configure the environment variables from .env.example, use a persistent PostgreSQL database and apply migrations before opening the site.

## Accounts and email

Account endpoints are under /api/accounts/. Registration accepts username, email, password1 and password2. Login accepts username and password. POST requests require a CSRF token from GET /api/accounts/csrf/ and the same session cookies.

- POST register/, login/ and logout/
- GET me/ and history/
- POST password/reset/ accepts email
- POST password/reset/confirm/ accepts uid, token, new_password1 and new_password2

Configure EMAIL_HOST, EMAIL_PORT, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD, EMAIL_USE_TLS and DEFAULT_FROM_EMAIL for SMTP. PUBLIC_BASE_URL must point to the public site. Gmail requires an app password. Secret values belong in environment variables.

Earlier accounts without a recovery email cannot use email reset.
## Find the faulty line

The learner selects a numbered code line and explains the cause in their own words. Django checks the selected line against the exercise stored on the server. Gemini independently grades the explanation as correct, partial or incorrect. If AI grading is unavailable, the line check still returns a result. The dialog supports Uzbek, Russian and English, keyboard selection and mobile screens.

The current exercise library contains one curated KeyError exercise in exercises/line_errors.json. The exercise endpoint omits the correct line and reference explanation. This activity is currently separate from saved account history.

## Tests

Install development dependencies with python -m pip install -r requirements-dev.txt, then run python -m pytest -v.

Five pytest-django tests cover the line exercise endpoints: hidden answers, unknown exercise IDs, invalid line numbers, independent line and explanation verdicts, and continued line checking when AI evaluation fails. AI calls are mocked, so these tests do not use Gemini credits or measure model quality. These tests cover the line exercise feature rather than the entire application.
