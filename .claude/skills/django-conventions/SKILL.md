---
name: django-conventions
description: Use when writing or changing Django backend code in TextBook-ReSeller (the backend/ folder), such as new apps, models, serializers, views, URLs, settings, migrations or admin. Gives the project structure and coding rules.
---

# Django conventions

Follow the code that already exists in `backend/`. If a rule here and the code disagree, ask Atanas.

## Project layout

- `backend/config/`: project package. Settings live in `config/settings/{base,dev,prod}.py`.
- One Django app per domain area: `core` (shared), later `accounts`, `listings`, `orders`, ...
- New app: `python manage.py startapp <name>` inside `backend/`, then add it to `PROJECT_APPS` in `base.py`.
- Inside an app:
  - `models.py`, `serializers.py`, `views.py`, `urls.py`, `admin.py`
  - `tests/` package with `test_<feature>.py` files (see the `writing-tests` skill)
  - split a file into a package only when it grows past ~300 lines

## Settings and secrets

- Every secret or machine-specific value comes from an environment variable via `env(...)` (django-environ).
- Add every new variable to `backend/.env.example` with a safe placeholder, and to the CI `env:` block if tests need it.
- `dev.py` and `prod.py` only override what differs from `base.py`.

## Models

- Explicit field names that match `docs/erd.dbml`. If the ERD must change, the change goes to `docs/requirements.md` too.
- Add `__str__` to every model and `class Meta` with `ordering` when the order matters.
- Use `models.TextChoices` for status fields (e.g. order status).
- Money: `DecimalField(max_digits=10, decimal_places=2)`, never `FloatField`.
- Timestamps: `created_at = DateTimeField(auto_now_add=True)`, `updated_at = DateTimeField(auto_now=True)`.
- Refer to the user model with `settings.AUTH_USER_MODEL`, never import `User` directly.

## Migrations

- One migration per logical change, created with `makemigrations`, committed together with the model change.
- Never edit a migration that is already on `main`; add a new one.
- CI runs `makemigrations --check`, so a forgotten migration fails the build.

## API (Django REST Framework)

- All endpoints live under `/api/`. Each app has its own `urls.py`, included from `config/urls.py`.
- URLs: plural nouns, lowercase, trailing slash (`/api/listings/`, `/api/listings/<id>/`).
- Every URL has a `name=` so tests can use `reverse()`.
- Use DRF generic views or viewsets for CRUD; a function view with `@api_view` is fine for small endpoints like `health`.
- Validation goes in serializers, business rules in model methods or a small `services.py`, not in views.
- Every endpoint must appear correctly in `/api/docs/`: add `@extend_schema` when drf-spectacular cannot infer the schema. CI fails on schema warnings.
- JSON fields are `snake_case`.

## Admin

- Register every model in `admin.py` with at least `list_display` and `search_fields`.

## Style

- ruff + black decide formatting (line length 88). Do not fight them; run `pre-commit run --all-files`.
- Imports are sorted by ruff (`I` rule). Absolute imports across apps, relative inside an app (`from . import views`).
- Small functions, clear names, no comments that repeat the code.

## Teaching

Atanas reviews and learns from every change. Write code in small pieces, explain each new Django concept in one or two sentences in Bulgarian in the chat, and do not add libraries without asking.
