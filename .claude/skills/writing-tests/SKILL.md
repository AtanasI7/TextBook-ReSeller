---
name: writing-tests
description: Use when writing, fixing or planning tests for the TextBook-ReSeller backend (pytest + pytest-django + DRF APIClient). Gives the file layout, test style and what to cover.
---

# Writing tests

Tests run with `pytest` from `backend/` (settings: `config.settings.dev`, see `pytest.ini`). CI runs the same tests against PostgreSQL 16.

## Where tests live

- `backend/<app>/tests/test_<feature>.py`, with an empty `__init__.py` in `tests/`.
- Shared fixtures go in `backend/conftest.py` (project-wide) or `backend/<app>/tests/conftest.py` (one app).

## Style

Follow `core/tests/test_health.py`:

```python
from django.urls import reverse
from rest_framework.test import APIClient


def test_health_returns_ok():
    client = APIClient()

    response = client.get(reverse("health"))

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

- Plain functions, no `TestCase` classes.
- Name: `test_<what>_<expected result>`, readable as a sentence.
- Three blocks separated by blank lines: arrange, act, assert.
- Use `reverse("<url name>")`, never hard-coded URLs.
- One behaviour per test. Several asserts are fine if they check the same behaviour.
- Tests that touch the database need `@pytest.mark.django_db` (or the `db` fixture).
- Prefer fixtures for repeated setup (e.g. an `api_client` or a `user` fixture) once two tests need it.
- No extra test libraries (factory_boy, faker, ...) without asking Atanas first.

## What to cover for each change

- The happy path.
- At least one failure path: invalid input (400), not logged in (401), not allowed (403), not found (404), wrong method (405).
- Rules from the issue's acceptance criteria, one test each.
- Model rules: required and unique fields, `__str__`, custom manager methods.

## Before saying "done"

1. `pytest -v` passes.
2. `pre-commit run --all-files` passes.
3. `python manage.py makemigrations --check --dry-run` reports no changes.
