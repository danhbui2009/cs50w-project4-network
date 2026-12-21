# Network

A CS50-style social network learning project built with Django and SQLite. Users can publish posts, follow accounts, view a following feed, like posts and edit their own content.

## Local setup

Use a Python virtual environment:

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Register a local test account in the browser. Development mode generates a temporary secret if `DJANGO_SECRET_KEY` is not set; sessions may become invalid after a restart. Set the environment variable for a stable local secret. Do not commit it.

## Tests

```bash
python manage.py test
```

Tests cover following, ownership, CSRF protection, likes and logout method restrictions.

## Scope and limitations

This is a learning project, not a production deployment. For deployment set `DJANGO_DEBUG=0`, provide a strong `DJANGO_SECRET_KEY` and configure `DJANGO_ALLOWED_HOSTS` plus HTTPS and secure cookie settings. Perform a complete security review before handling real accounts.
