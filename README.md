# Recruitment Applicant Tracking System (ATS)

A Django-based Recruitment Applicant Tracking System designed to organize the hiring process in one place. It supports recruiter and hiring-team workflows across job postings, candidate profiles and resumes, applications, interview scheduling, candidate evaluations, notifications, and recruitment analytics.

## Badges

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![Database](https://img.shields.io/badge/Database-SQLite%20%7C%20PostgreSQL-336791?logo=postgresql&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-pytest-0A9EDC?logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## Installation

### Prerequisites

- Python 3.11 or newer
- Git
- Visual Studio Code (recommended)
- PostgreSQL 16 (optional for local development; SQLite is used when `DATABASE_URL` is not set)
- Docker Desktop (optional, for containerized setup)

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd Recruitment-Applicant-Tracking-System
```

### 2. Create and activate a virtual environment

**Windows CMD:**

```cmd
py -3.11 -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

For development and testing:

```bash
python -m pip install --upgrade pip
pip install -r requirements/test.txt
```

> **Dependency note:** `config/settings/base.py` imports `django-environ`, but the current `requirements/base.txt` does not list it (it is listed in `requirements/production.txt`). Until that dependency is moved into `requirements/base.txt`, install it explicitly for local development:
>
> ```bash
> pip install django-environ==0.12.0
> ```

### 4. Configure environment variables

Copy the example file:

**Windows CMD:**

```cmd
copy .env.example .env
```

**macOS / Linux:**

```bash
cp .env.example .env
```

See [Configuration](#configuration) below. Do not commit `.env` or real credentials.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
```

### 7. Start the development server

```bash
python manage.py runserver
```

Open the application at [http://127.0.0.1:8000/](http://127.0.0.1:8000/).

The Django administration site is available at [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/).

## Usage

1. Start the development server and sign in with an account that has the required role.
2. Create or manage departments and publish job openings.
3. Add candidate profiles and upload resumes.
4. Create applications and move candidates through the recruitment stages.
5. Schedule interviews and assign interviewers.
6. Record interview feedback and candidate evaluations.
7. Review notifications and recruitment analytics.
8. Use the available reports and CSV export options to review recruitment activity.

The main application sections are mounted under `/accounts/`, `/candidates/`, `/jobs/`, `/applications/`, `/interviews/`, `/evaluations/`, `/notifications/`, and `/analytics/`. The dashboard is served from the root URL.

## Features

- **User accounts and roles:** Custom user model with role-based account information and authentication.
- **Candidate management:** Candidate profiles, contact and professional details, skills, and resume uploads.
- **Job management:** Departments, job categories, job descriptions, employment types, work modes, experience levels, and job publishing statuses.
- **Application tracking:** Application records, recruiter assignment, status changes, ratings, and application-stage timestamps.
- **Interview management:** Interview scheduling, interview types and modes, interviewer assignment, status tracking, feedback, and recommendations.
- **Candidate evaluations:** Structured evaluation scores, written feedback, and hiring recommendations.
- **Notifications:** In-app notifications with read/unread tracking and notification categories.
- **Recruitment analytics:** Recruitment reporting and CSV exports for application status, job performance, and interview status.
- **Resume validation:** File validation for supported resume formats and configured upload-size limits.
- **Automated tests:** Unit and integration test suites using pytest and pytest-django.
- **Deployment support:** Separate development, test, and production settings, plus Docker and Docker Compose configuration.

## Configuration

The project reads its settings from environment variables. The current settings modules use the `DJANGO_`-prefixed variable names below. Some keys in the supplied `.env.example` use older/unmatched names, so use the names in this section when configuring the application.

### Local development

A minimal `.env` for local development with SQLite and console email output:

```env
DJANGO_SETTINGS_MODULE=config.settings.development
DJANGO_SECRET_KEY=replace-with-a-generated-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
DJANGO_TIME_ZONE=Asia/Kolkata

# Leave DATABASE_URL unset to use the default SQLite database.
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
DEFAULT_FROM_EMAIL=noreply@example.com

SITE_URL=http://127.0.0.1:8000
```

Generate a Django secret key with:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copy the generated value into `DJANGO_SECRET_KEY`.

### PostgreSQL

To use PostgreSQL locally, set `DATABASE_URL` in `.env`:

```env
DATABASE_URL=postgres://postgres:your_password@localhost:5432/recruitment_ats
```

Ensure PostgreSQL is running and that the database and user exist before applying migrations.

### Important environment variables

| Variable | Purpose |
|---|---|
| `DJANGO_SETTINGS_MODULE` | Selects the settings module |
| `DJANGO_SECRET_KEY` | Django secret key |
| `DJANGO_DEBUG` | Enables/disables debug mode |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated permitted host names |
| `DJANGO_TIME_ZONE` | Application time zone |
| `DATABASE_URL` | Optional database URL; SQLite is used when unset in base/development settings |
| `EMAIL_BACKEND` | Email backend; console backend is suitable for development |
| `DEFAULT_FROM_EMAIL` | Default sender address |
| `SITE_URL` | Base URL used when building absolute links |
| `REDIS_URL` | Redis server URL used for Celery/cache configuration |

### Run tests

Install the test dependencies as described above, then run the integration tests:

```bash
pytest tests/ -v
```

Run the app-level and integration test suites together:

```bash
pytest apps/ tests/ -v
```

For the dedicated test settings module:

```bash
pytest apps/ tests/ -v --ds=config.settings.test
```

Generate a coverage report:

```bash
pytest apps/ tests/ --ds=config.settings.test --cov=apps --cov-report=term-missing --cov-report=html
```

The project configuration sets a 70% coverage threshold. Test results and coverage should be verified in your own environment before treating the project as fully tested.

### Docker (optional)

After creating and configuring `.env` with the production variables required by `config.settings.production`, start the services:

```bash
docker compose up --build -d
```

View service logs:

```bash
docker compose logs -f web
```

Stop the services:

```bash
docker compose down
```

The Docker Compose setup runs PostgreSQL and the Django application. Production settings require a secure `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DATABASE_URL`, `SITE_URL`, and the required email configuration.

## Contributing

Contributions, bug reports, and feature suggestions are welcome.

1. Fork the repository.
2. Create a feature branch:

   ```bash
   git checkout -b feature/your-feature-name
   ```

3. Make your changes and add or update tests.
4. Run the checks:

   ```bash
   python manage.py check
   pytest apps/ tests/ -v --ds=config.settings.test
   ```

5. Commit your changes:

   ```bash
   git add .
   git commit -m "Describe your changes"
   ```

6. Push your branch:

   ```bash
   git push origin feature/your-feature-name
   ```

7. Open a Pull Request describing the change and the tests performed.

Please avoid committing `.env` files, passwords, secret keys, uploaded candidate documents, or other personal data.

## Author

**Shreyash Pachare**

- GitHub: [@pachareshreyash41-dev](https://github.com/pachareshreyash41-dev)

## Acknowledgements

- [Python](https://www.python.org/) — programming language.
- [Django](https://www.djangoproject.com/) — web framework.
- [Django REST Framework](https://www.django-rest-framework.org/) — API and serialization toolkit included in the project dependencies.
- [PostgreSQL](https://www.postgresql.org/) and [SQLite](https://www.sqlite.org/) — database systems.
- [pytest](https://pytest.org/) — automated testing framework.
- [ReportLab](https://www.reportlab.com/) and [openpyxl](https://openpyxl.readthedocs.io/) — document and spreadsheet tooling included in the dependencies.
- [WhiteNoise](https://whitenoise.readthedocs.io/) — static-file serving support.
- [Shields.io](https://shields.io/) — README badges.

---

This project is provided under the [MIT License](LICENSE).
