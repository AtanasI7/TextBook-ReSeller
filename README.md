# TextBook ReSeller

A marketplace for second-hand textbooks: students and pupils sell the textbooks they no longer need to people looking for cheaper copies.

## Status

**Stage 2: users and authentication (in progress).** The custom User model (login with email) and user profiles are in place, and a user can register, log in and log out through the API with JWT. Background tasks (Celery) and email verification come next.

## Tech stack

- **Backend:** Python 3.13, Django 5.2, Django REST Framework, drf-spectacular (OpenAPI docs)
- **Database:** PostgreSQL 16
- **Frontend (planned):** React, TypeScript, Vite
- **Tooling:** Docker Compose, pytest, ruff, black, pre-commit, GitHub Actions

## Project structure

```
.
├── backend/                 Django project
│   ├── config/              project package: settings (base/dev/prod), urls, wsgi/asgi
│   ├── core/                shared app: health endpoint, uniform API error format
│   ├── accounts/            users, profiles, their admin and the auth API (register, login, logout)
│   ├── Dockerfile           development image for the backend
│   ├── .env.example         template for the environment variables
│   ├── requirements.txt     runtime dependencies
│   └── requirements-dev.txt development dependencies (tests, linters)
├── docs/                    requirements, ERD, wireframes
├── .github/workflows/       CI pipeline
├── .pre-commit-config.yaml  pre-commit hooks
└── docker-compose.yml       local services: db and backend
```

## Getting started

### Prerequisites

- [Git](https://git-scm.com/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (on Windows with the WSL 2 backend)
- [Python 3.13](https://www.python.org/downloads/), only needed to run Django outside Docker

### 1. Clone the repository

```bash
git clone https://github.com/AtanasI7/TextBook-ReSeller.git
cd TextBook-ReSeller
```

### 2. Create the `.env` file

Copy the template:

```bash
# Linux / macOS
cp backend/.env.example backend/.env

# Windows (PowerShell)
Copy-Item backend\.env.example backend\.env
```

Then edit `backend/.env`:

- `SECRET_KEY`: generate one with
  ```bash
  python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
  ```
  and put it in single quotes. It must be at least 32 characters long, because it also signs the login tokens (JWT).
- `POSTGRES_PASSWORD`: any password with letters and digits only.
- `JWT_ACCESS_MINUTES`, `JWT_REFRESH_DAYS` (optional): how long the access token (default 15 minutes) and the refresh token (default 7 days) live.

`backend/.env` is listed in `.gitignore` and must never be committed.

### Option A: run everything in Docker

```bash
docker compose up --build
```

In a second terminal, apply the migrations:

```bash
docker compose exec backend python manage.py migrate
```

Run `docker compose up --build` again whenever `requirements*.txt` or the `Dockerfile` change.

### Option B: run Django locally, the database in Docker

```bash
docker compose up -d db

cd backend
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# Linux / macOS: source .venv/bin/activate
python -m pip install -r requirements-dev.txt

python manage.py migrate
python manage.py runserver
```

The database is exposed on host port **5433** (not the default 5432) so that it does not clash with a locally installed PostgreSQL.

### Create an admin user

```bash
python manage.py createsuperuser
```

It asks for an email and a password. Log in with them at http://localhost:8000/admin/.

### Reset the local database

Some changes cannot be applied on top of an existing local database (for example the custom User model added in Stage 2). To start again from an empty database:

```bash
docker compose down -v
docker compose up -d db
cd backend
python manage.py migrate
```

`-v` deletes the Docker volume with all local data, so you will have to create the admin user again.

### Useful URLs

| URL | What it is |
|---|---|
| http://localhost:8000/api/health/ | Health check, returns `{"status": "ok"}` |
| http://localhost:8000/api/docs/ | Interactive API documentation (Swagger UI) |
| http://localhost:8000/api/schema/ | OpenAPI schema |
| http://localhost:8000/admin/ | Django admin |

### Authentication

| Endpoint | What it does |
|---|---|
| `POST /api/auth/register/` | Creates an account (`email`, `password`, `display_name`) |
| `POST /api/auth/token/` | Logs in with `email` and `password`. Returns `{"access": "..."}` and puts the refresh token in an httpOnly cookie |
| `POST /api/auth/token/refresh/` | Returns a new access token using the refresh cookie; the refresh token is rotated |
| `POST /api/auth/logout/` | Blacklists the refresh token and deletes the cookie |

Send the access token with every request that needs a logged-in user, in the header `Authorization: Bearer <access token>`. It lives 15 minutes; after that, call the refresh endpoint.

To try it in Swagger UI (http://localhost:8000/api/docs/): log in with `POST /api/auth/token/`, copy the `access` value, click **Authorize** and paste it. The browser keeps the refresh cookie, so refresh and logout work without a request body.

## Running the tests

```bash
# locally, from backend/
pytest -v

# or inside Docker
docker compose exec backend pytest -v
```

## Code quality

Install the git hooks once after cloning (from the repository root, with the virtual environment active):

```bash
pre-commit install
```

From then on, ruff, black and a few general file checks run on every commit. To run them on all files manually:

```bash
pre-commit run --all-files
```

## Development workflow

- Every change goes through a pull request linked to an issue (`Closes #<number>`).
- `main` is protected: direct pushes are blocked and CI (lint + tests) must pass before merging.
- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/), e.g. `feat(api): add health endpoint`.

## Documentation

- [Requirements and plan](docs/requirements.md)
- [ERD](docs/images/erd.png)

## License

[MIT](LICENSE)
