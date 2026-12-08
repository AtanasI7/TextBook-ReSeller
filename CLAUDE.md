# TextBook-ReSeller

Marketplace for second-hand textbooks. This is a learning project: Atanas is learning
the full software development life cycle, so work in small steps he can review and understand.

## Stack

- Backend: Python 3.13, Django 5.2, Django REST Framework, drf-spectacular, in `backend/`
- Database: PostgreSQL 16 in Docker, exposed on host port **5433** (5432 is a local Windows Postgres)
- Settings: `backend/config/settings/{base,dev,prod}.py`, env vars via django-environ from `backend/.env`
- Quality: ruff + black via pre-commit; GitHub Actions CI runs `lint` and `test`
- Frontend (planned, Stage 2): React + TypeScript + Vite

## Commands

- Start the database: `docker compose up -d db`
- Run tests (from `backend/`): `pytest -v`
- Lint and format everything (from the repo root): `pre-commit run --all-files`
- Migrations (from `backend/`): `python manage.py makemigrations` / `python manage.py migrate`

## Working rules

- Small steps: one issue = one branch = one PR. Never build a whole feature or stage at once.
- Always ask Atanas before creating a branch, a commit or a push. Show the change first.
- Everything on GitHub is in English: issues, commits, PRs, branch names, code comments.
- Chat with Atanas is in Bulgarian.
- Atanas creates GitHub issues himself; give him ready-to-paste issue text.
- `main` is protected: changes land only through a PR with green CI.
- Commit messages follow Conventional Commits: `type(scope): description`, imperative.
- Requirement changes go to `docs/requirements.md` (in English, with its change-history table) via a PR.
- MVP decision: one order = one listing, no cart.
- No ADRs in this project.
- Never commit secrets: `backend/.env` stays local.

## Where things are

- Requirements and stage plan: `docs/requirements.md`
- ERD: `docs/erd.dbml`, `docs/images/erd.png`
- Wireframes: `docs/wireframes/`
- Project skills: `.claude/skills/`
  - `issue-and-pr`: issue text, branch, commit and PR rules
  - `django-conventions`: how backend code is structured and written
  - `writing-tests`: pytest style and what to cover
  - `api-errors`: the API error format and how to raise errors
