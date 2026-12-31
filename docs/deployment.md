# Deployment Guide (Linux server)

1. Install Python 3.11+, PostgreSQL, Redis and Nginx.
2. Copy the project, create `.venv`, and create `.env` with:

```env
DJANGO_SETTINGS_MODULE=config.settings.production
DJANGO_SECRET_KEY=<long random value>
DJANGO_ALLOWED_HOSTS=ats.example.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://ats.example.com
SITE_URL=https://ats.example.com
DATABASE_URL=postgres://USER:PASSWORD@localhost:5432/recruitment_ats
REDIS_URL=redis://localhost:6379
EMAIL_HOST=smtp.example.com
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
DEFAULT_FROM_EMAIL=noreply@example.com
```

3. `bash scripts/deploy.sh` (installs, checks, migrates, collects static files).
4. `python manage.py create_roles && python manage.py createsuperuser`
   (`manage.py` uses development settings unless `DJANGO_SETTINGS_MODULE` is
   exported in the shell, so export it first).
5. Run under systemd:
   - `gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers 3`
   - `celery -A config worker -l info`
6. Put Nginx with HTTPS in front; it must set `X-Forwarded-Proto`.
   Do not serve `media/` publicly: resumes are downloaded through the app.

Note: anyone can open `/accounts/register/` and becomes a Recruiter, who can
see candidate data. Block that URL (or remove the route) on a public server.
