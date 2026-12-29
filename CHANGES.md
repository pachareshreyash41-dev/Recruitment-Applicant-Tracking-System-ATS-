# Changes

## Build blockers
- Added database migrations for all apps (there were none).
- Added missing dependencies: django-environ (base), celery, redis.
- base.html linked a missing `css/style.css` (breaks every page in production).
- Rewrote `.env.example` to use the variable names the settings actually read.
- docker-compose: added DATABASE_URL, Redis and a Celery worker.
- Fixed CI environment variables; removed stray text from `.gitignore` and moved
  the pre-commit config into `.pre-commit-config.yaml`.

## Templates
- Rewrote page templates: they used field names and URL names that do not exist.
- Added 14 templates that views referenced but were missing.
- Added password change / reset routes and resume download.
- Error pages are now standalone.
- Templates with no backend (offers, scorecards, calendar, pipeline board, user
  and department management, extra reports, notification preferences) were moved
  to `unused_templates/`.

## Logic bugs
- Analytics counted 0 hired/published etc. (status case mismatch).
- CSV export without a date range always failed; formula injection guarded.
- Saving a report with empty filters crashed.
- Applications could not be updated or deleted once their job closed.
- Reusing a deleted job's title raised a database error.
- Application status notifications were never connected.
- "Mark all read" did not set read_at; unread badge was never shown.
- Registered users did not get their role's group.
- Any user could pick other recruiters' applications for interviews/evaluations;
  interviewers could not evaluate their own interviews.
- Resume processing could run before the upload was committed.
- Login ignored `?next=`; notification redirect now checks the target host.
- Role permissions referred to models that do not exist.
- Never-cache middleware was not enabled.

## Tests and data
- Fixed wrong field names/values in factories and integration tests, and a few
  tests that could not pass.
- Fixed fixtures; removed `roles.json` and `pipeline_stages.json` (no such models;
  roles are created by `create_roles`).

## Still not implemented
- Interview reminders are only logged, not emailed, and no periodic schedule is set.
- Resume text extraction is a placeholder.
- `static/js/{charts,interview_calendar,pipeline_board}.js` are not used.
- Any logged-in user can view and edit all candidates and create jobs.
- Other documents in `docs/` were not checked against the code.
