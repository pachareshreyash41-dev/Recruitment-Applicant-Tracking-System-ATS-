"""
Split settings package.

Pick one with DJANGO_SETTINGS_MODULE:

    config.settings.development   local work (manage.py default)
    config.settings.production    live server (wsgi.py / asgi.py default)
    config.settings.test          pytest / CI

Nothing is imported here on purpose, so that no environment is loaded by
accident.
"""