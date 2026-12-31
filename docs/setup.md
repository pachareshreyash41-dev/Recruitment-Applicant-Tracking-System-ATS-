# Recruitment ATS - Setup / Build Guide

Requirements: Python 3.11 or newer, pip. PostgreSQL, Redis and Docker are optional.

## 1. Local development (SQLite, no Redis needed)

Unzip the project and open a terminal in the folder that contains `manage.py`.

Windows (Command Prompt):

```cmd
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements/test.txt
copy .env.example .env
```

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements/test.txt
cp .env.example .env
```

Then (all systems):

```bash
python manage.py migrate
python manage.py seed_data
python manage.py loaddata fixtures/departments.json
python manage.py loaddata fixtures/sample_candidates.json
python manage.py loaddata fixtures/sample_jobs.json
python manage.py runserver
```

Open http://127.0.0.1:8000/ and log in:

| Username       | Password     | Role           |
|----------------|--------------|----------------|
| admin          | ChangeMe123! | Admin          |
| recruiter      | ChangeMe123! | Recruiter      |
| hiring.manager | ChangeMe123! | Hiring Manager |
| interviewer    | ChangeMe123! | Interviewer    |

These are demo accounts: never use them on a real server.
Load the fixtures on a new, empty database only (they use fixed ids).
The sample jobs have no recruiter, so only staff (admin) can edit them.

For the Django admin with full access: `python manage.py createsuperuser`.

## 2. Run the tests

```bash
pytest
```

## 3. PostgreSQL (optional)

Create a database, then set in `.env`:

```env
DATABASE_URL=postgres://USER:PASSWORD@localhost:5432/recruitment_ats
```

Run `python manage.py migrate` again.

## 4. Background worker (optional)

By default tasks run inside the web process. To use a real worker, start Redis,
set `CELERY_TASK_ALWAYS_EAGER=False` in `.env`, and run:

```bash
celery -A config worker -l info
```

(On Windows add `--pool=solo`.)

## 5. Docker

```bash
cp .env.example .env        # change DB_PASSWORD and DJANGO_SECRET_KEY
docker compose up --build
docker compose exec web python manage.py create_roles
docker compose exec web python manage.py createsuperuser
```

`DJANGO_SECRET_KEY` must not start with `django-insecure-`. Generate one with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Also set `DJANGO_DEBUG=False`. See `deployment.md` before going live.
