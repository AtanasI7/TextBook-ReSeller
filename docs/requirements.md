# Second-hand textbook marketplace — analysis and plan

Nov 9, 2026 · @Atanas

> This file is the current version of the requirements. Every change goes through a pull request, and the full history is visible on GitHub (the file's **History** button).

## Change history

| Date       | Change                                                                                      |
|------------|---------------------------------------------------------------------------------------------|
| 2026-12-09 | Step 2c done; login returns only the access token, the refresh token goes into an httpOnly cookie; added POST /auth/logout/ to the API table |
| 2026-12-08 | Step 2b done; display_name is required at registration |
| 2026-12-07 | Step 2a done; Profile.avatar moved to Stage 3 (needs photo upload) |
| 2026-12-06 | The API is served under /api/ without a version prefix (as in the django-conventions skill) |
| 2026-12-06 | Stage 2 split into steps 2a–2k                                                               |
| 2026-12-06 | Document translated to English; from now on it is written in English. Stage 0 and Stage 1 checkboxes ticked |
| 2026-11-26 | Stage 1 completed                                                                           |
| 2026-11-22 | Python 3.13 instead of 3.12                                                                 |
| 2026-11-20 | Stage 1 split into steps 1a–1d: backend only, PostgreSQL, linters and CI; React, Redis and MinIO are added in the stage that needs them; no ADRs |
| 2026-11-18 | A review is tied to a received order (Order), not to a conversation; ListingImage.order → sort_order |
| 2026-11-17 | MVP: 1 order = 1 listing (no cart); added the Order model, user stories and orders API      |
| 2026-11-17 | Added cash on delivery payment and price transparency (from the online version)             |
| 2026-11-09 | First version                                                                               |

## Vision and scope

The application connects students and pupils who sell used textbooks with people looking for cheaper copies. The project is built in 8 stages: first a working MVP, then real-time chat, notifications and cloud deployment.

**The problem:** new textbooks are expensive, while old ones sit unused. Listings are scattered across Facebook groups and OLX, with no search by ISBN, subject or course.

**Users (roles):**

| Role              | What they do                                                        | Account needed          |
|-------------------|---------------------------------------------------------------------|-------------------------|
| Guest             | Browses and searches listings                                       | No                      |
| User              | Publishes listings, orders a textbook with cash on delivery (1 order = 1 listing), messages sellers (other users), leaves reviews | Yes                     |
| Moderator / Admin | Reviews reports, blocks listings and users, manages categories      | Yes, with special permissions |

**MVP scope (required):**

- Registration, login, email verification, profile

- Listing CRUD with photos

- Search and filters (title, author, ISBN, subject, condition, price, city)

- Favorite listings

- Messages between buyer and seller (plain first, real-time later)

- Marking a listing as sold

- Admin panel

**After the MVP (nice to have):**

- Cart with several listings (the order is split into separate parcels per seller)

- Real-time chat with WebSockets and notifications

- Seller reviews and ratings

- Automatic book data by ISBN (Open Library / Google Books API)

- Saved searches with a notification when a new listing appears

- Reports of inappropriate listings

- Email notifications to users (seller and buyer) after an order

**Out of scope:** online card payments. For now payment is cash on delivery only, which removes the need for a payment provider.

**Payment and price transparency (MVP):**

- One order is for exactly one listing: 1 order = 1 listing = 1 parcel. The cart is postponed until after the MVP.

- Cash on delivery only: the seller ships with a courier (Econt or Speedy), the buyer pays on receipt. A new Order model stores the listing, the buyer, the delivery address, the courier, the cash on delivery amount and the status (created → shipped → received / refused).

- Every listing shows two prices side by side: **Price new** and **Price now**, plus the discount in percent (e.g. "−55%").

- The new price is stored in Book (field `retail_price`) and is entered with the first listing for that book; later sellers of the same ISBN see it pre-filled.

- Rule: the current price cannot be higher than the new price (validated in the API).

- Recommended range by condition (a proposal, can be adjusted): Like new 70–85%, Very good 55–70%, Good 40–55%, Acceptable 20–40% of the new price.

- Above the range the seller sees a warning when publishing, and the listing gets an "Above the recommended price" label so the buyer can see it.

- The buyer can sort results by discount.

## Functional requirements and user stories

Requirements are grouped by module; each module becomes a separate Django app. Priorities follow MoSCoW: Must = MVP, Should = after MVP, Could = if time allows.

| Module         | User story                                                                          | Priority  |
|----------------|-------------------------------------------------------------------------------------|-----------|
| Accounts       | As a guest I want to register with email and password so that I can publish listings | Must      |
| Accounts       | As a user I want to verify my email to prove that I am a real person               | Must      |
| Accounts       | As a user I want to change or reset my password                                     | Must      |
| Accounts       | As a user I want a profile with name, city, photo and my listings                   | Must      |
| Listings       | As a seller I want to create a listing with up to 5 photos, price, condition and description | Must      |
| Listings       | As a seller I want to edit, hide or mark a listing as sold                          | Must      |
| Listings       | As a seller I want the fields to fill in automatically when I enter an ISBN         | Should    |
| Catalog        | As a buyer I want to search by title, author or ISBN                                | Must      |
| Catalog        | As a buyer I want to filter by subject, grade/course, condition, price and city     | Must      |
| Catalog        | As a buyer I want results sorted by price, date or relevance                        | Must      |
| Favorites      | As a buyer I want to save listings to favorites                                     | Must      |
| Messaging      | As a buyer I want to message the seller about a specific listing                    | Must      |
| Messaging      | As a user I want to receive messages in real time                                   | Should    |
| Notifications  | As a user I want a notification for a new message (in the app and by email)         | Should    |
| Reviews        | As a buyer I want to rate the seller after a received order                         | Should    |
| Moderation     | As a user I want to report an inappropriate listing                                 | Should    |
| Moderation     | As an admin I want to review reports and block listings or users                    | Must      |
| Orders         | As a buyer I want to order a textbook with cash on delivery by entering an address and choosing a courier | Must      |
| Orders         | As a seller I want to see the orders for my listings and mark them as shipped       | Must      |
| Saved searches | As a buyer I want a notification when a listing matching a saved search appears     | Could     |

**Business rules the code must enforce:**

- Only the owner of a listing can edit or delete it.

- A seller cannot message themselves and cannot review themselves.

- A review can be left only once per order, only by the buyer and only when the order status is "received".

- A sold listing stays visible for 7 days with a "Sold" label, then is hidden from search.

- Deleting a listing is a soft delete, so that conversation history is not lost.

## Non-functional requirements

This is the part that separates a "learning project" from a "production-like project", and it is exactly what interviewers ask about.

| Area                 | Requirement                                      | How it is achieved                                                                  |
|----------------------|--------------------------------------------------|-------------------------------------------------------------------------------------|
| Security             | Passwords stored only as hashes                  | Django PBKDF2 / Argon2 hasher                                                       |
| Security             | Brute-force protection on login                  | Rate limiting (DRF throttling or django-axes)                                       |
| Security             | API authentication                               | JWT (djangorestframework-simplejwt), short-lived access token, refresh in an httpOnly cookie |
| Security             | Access rights                                    | Custom DRF permissions (IsOwnerOrReadOnly) + tests for them                         |
| Security             | Safe file uploads                                | Type and size check (up to 5 MB), resizing, EXIF data removal                       |
| Security             | Secrets outside the code                         | .env files, django-environ, nothing sensitive in Git                                |
| Security             | XSS, CSRF, SQL injection                         | ORM instead of raw SQL, escaping in the frontend, CORS only for our own domain      |
| Performance          | The listings page loads in under 300 ms          | Pagination, indexes, select_related / prefetch_related against N+1 queries          |
| Performance          | Fast search                                      | PostgreSQL full-text search with a GIN index and pg_trgm for misspelled words       |
| Performance          | Photos                                           | Thumbnails on upload, separate storage (S3-compatible), not in the database         |
| Reliability          | Heavy work does not block the request            | Celery + Redis for emails, image processing, notifications                          |
| Quality              | Backend test coverage above 80%                  | pytest, pytest-django, factory_boy, coverage                                        |
| Quality              | Consistent code style                            | ruff, black, pre-commit; ESLint + Prettier for the frontend                         |
| Observability        | Errors are visible                               | Structured logging + Sentry (free plan)                                             |
| Accessibility and UX | Works on a phone                                 | Mobile-first design, semantic HTML, WCAG AA contrast                                |
| Privacy (GDPR)       | A user can delete their account and data         | Endpoint for deletion and anonymization, Privacy Policy page                        |

## Tech stack

The choice is Django REST Framework + PostgreSQL for the backend and React + TypeScript for the frontend: a mature stack in demand on the Bulgarian market, where every need from the requirements has an established solution.

| Layer             | Technology                                                                                     | Why                                                                                               |
|-------------------|------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------|
| Backend           | Python 3.13, Django 5, Django REST Framework                                                   | Built-in ORM, admin panel, authentication and migrations; DRF gives serializers, permissions and pagination |
| Database          | PostgreSQL 16                                                                                  | Full-text search, pg_trgm, JSON fields, transactions                                              |
| Real-time         | Django Channels + Redis                                                                        | WebSockets for chat and notifications without a separate server in another language             |
| Background jobs   | Celery + Redis                                                                                 | Emails, thumbnails, saved-search notifications                                                    |
| Files             | S3-compatible storage (MinIO locally, Cloudflare R2 or AWS S3 in production) + django-storages | Photos do not weigh on the server and the database                                               |
| API documentation | drf-spectacular (OpenAPI 3 + Swagger UI)                                                       | The documentation is generated from the code and does not go stale                                |
| Frontend          | React 18 + TypeScript + Vite                                                                   | Typed code, fast dev server, the most popular frontend library                                    |
| Data fetching     | TanStack Query + Axios                                                                         | Caching, retry and pagination without manual state management                                     |
| Forms             | React Hook Form + Zod                                                                          | Validation with types shared with the schema                                                      |
| UI                | Tailwind CSS (+ shadcn/ui components)                                                          | Fast, consistent and responsive design                                                            |
| Tests             | pytest, factory_boy; Vitest + React Testing Library; Playwright for E2E                        | Cover unit, integration and full user scenarios                                                   |
| Infrastructure    | Docker, Docker Compose, Nginx, Gunicorn / Uvicorn                                              | The same environment locally and in production                                                    |
| CI/CD             | GitHub Actions                                                                                 | Lint, tests and deploy on every push                                                              |
| Hosting           | VPS (Hetzner, DigitalOcean) or Render / Railway                                                | Cheap start; a VPS shows more DevOps skills                                                       |
| Monitoring        | Sentry, health-check endpoint, UptimeRobot                                                     | You know about a problem before the users do                                                      |

**Alternative with fewer parts:** Django templates + HTMX instead of React. The project is faster to build but shows fewer frontend skills. If the goal is a full-stack position, React is the better choice.

## Architecture and data model

The architecture is a modular monolith: one Django project split into apps (accounts, listings, catalog, messaging, notifications, reviews, moderation), plus a separate React frontend. At this scale this is more appropriate than microservices and easy to explain in an interview.

![Architecture · 8 components](images/architecture.png)

Nginx routes the traffic: regular requests go to the REST API, WebSocket connections go to Channels. Heavy work (emails, image processing) is sent to Celery through Redis so that it does not slow down the response.

**Data model**

| Model        | Main fields                                                                           | Relations and constraints                                                                                               |
|--------------|---------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------|
| User         | email, password, is_verified, date_joined                                             | Custom model, email is unique                                                                                           |
| Profile      | display_name, city, avatar, rating_avg                                                | 1:1 with User                                                                                                           |
| Subject      | name, slug                                                                            | Lookup table (Mathematics, History…)                                                                                    |
| City         | name                                                                                  | Lookup table                                                                                                            |
| Book         | isbn, title, author, publisher, year, grade, retail_price (price new)                 | FK to Subject; isbn is unique but nullable (old textbooks have no ISBN)                                                 |
| Listing      | price, condition, description, status, created_at, sold_at, is_deleted, search_vector | FK to User (seller), Book, City; condition and status are TextChoices; GIN index on search_vector; CHECK price > 0; price ≤ book.retail_price (checked in the serializer) |
| ListingImage | image, thumbnail, sort_order                                                          | FK to Listing, at most 5 per listing                                                                                    |
| Favorite     | created_at                                                                            | FK to User and Listing; unique (user, listing)                                                                          |
| Conversation | created_at, updated_at                                                                | FK to Listing, buyer and seller; unique (listing, buyer)                                                                |
| Message      | body, created_at, read_at                                                             | FK to Conversation and sender; index on (conversation, created_at)                                                      |
| Notification | type, payload (JSON), is_read                                                         | FK to User                                                                                                              |
| Review       | rating (1–5), comment                                                                 | FK to Order, reviewer and reviewee; unique (order): one review per order                                                |
| Order        | delivery_address, courier, cod_amount, status, created_at, shipped_at                 | FK to Listing and buyer; courier and status are TextChoices; at most one active order per listing; the buyer cannot be the seller |
| Report       | reason, status, resolved_by                                                           | FK to reporter and Listing                                                                                              |

Book is deliberately separate from Listing: many listings point to the same book, which enables search by ISBN, price statistics and a future "notify me when this textbook appears" feature.

## API design

The API is REST, served under /api/ (without a version prefix), with JSON responses, cursor or page pagination and a uniform error format. The full documentation is generated automatically at /api/docs/. All paths in the table below are relative to /api/ (for example /api/auth/register/).

| Method             | Endpoint                                                                       | Description                                    | Access                      |
|--------------------|--------------------------------------------------------------------------------|------------------------------------------------|-----------------------------|
| POST               | /auth/register/                                                                | Registration                                   | Public                      |
| POST               | /auth/verify-email/                                                            | Verification with a token from the email       | Public                      |
| POST               | /auth/token/                                                                   | Login, returns the access token; the refresh token goes into an httpOnly cookie | Public                      |
| POST               | /auth/token/refresh/                                                           | New access token                               | Public (with refresh cookie) |
| POST               | /auth/logout/                                                                  | Logout, blacklists the refresh token and deletes the cookie | Public (with refresh cookie) |
| POST               | /auth/password-reset/                                                          | Request a new password                         | Public                      |
| GET, PATCH, DELETE | /users/me/                                                                     | Own profile, editing, account deletion         | Logged in                   |
| GET                | /users/{id}/                                                                   | Public profile with listings and rating        | Public                      |
| GET                | /listings/?q=&subject=&grade=&condition=&city=&min_price=&max_price=&ordering= | Search and filters                             | Public                      |
| POST               | /listings/                                                                     | New listing                                    | Logged in                   |
| GET, PATCH, DELETE | /listings/{id}/                                                                | Details, editing, soft delete                  | Public / owner              |
| POST               | /listings/{id}/mark-sold/                                                      | Marks as sold                                  | Owner                       |
| POST, DELETE       | /listings/{id}/images/                                                         | Upload and remove photos                       | Owner                       |
| GET                | /books/lookup/?isbn=                                                           | Book data by ISBN                              | Logged in                   |
| GET                | /subjects/, /cities/                                                           | Lookup lists for the filters                   | Public                      |
| GET, POST, DELETE  | /favorites/                                                                    | Favorite listings                              | Logged in                   |
| GET, POST          | /conversations/                                                                | My conversations, start a conversation about a listing | Logged in           |
| GET, POST          | /conversations/{id}/messages/                                                  | Messages in a conversation                     | Participant                 |
| WS                 | /ws/chat/{conversation_id}/                                                    | Real-time chat channel                         | Participant                 |
| GET, PATCH         | /notifications/                                                                | Notifications, mark as read                    | Logged in                   |
| POST               | /reviews/                                                                      | Seller review                                  | Buyer of a received order   |
| GET, POST          | /orders/                                                                       | My orders (as buyer and seller), new order     | Logged in                   |
| PATCH              | /orders/{id}/                                                                  | Status change (shipped, received, refused)     | Buyer / seller              |
| POST               | /reports/                                                                      | Report a listing                               | Logged in                   |

**Error format (the same everywhere):**

```json
{
  "error": {
    "code": "validation_error",
    "message": "Invalid data",
    "fields": { "price": ["The price must be a positive number."] }
  }
}
```

**Rules:** HTTP status codes are used as intended (201 on create, 204 on delete, 403 for missing permissions, 404 for other users' hidden resources), and all lists are paginated by default with at most 50 results.

## Implementation stages

The project goes through 8 stages over about 16 weeks at 10–12 hours of work per week. Every stage ends with a working, tested result merged into main; the next stage does not start before the current one meets its Definition of Done.

### Stage 0 — Preparation and design (1 week)

Goal: a clear picture of what is being built before a single line of code is written.

- [x] GitHub repository (monorepo: backend/, frontend/, infra/), license, .gitignore

- [x] GitHub Projects board with issues for every user story in the table above

- [x] Database ERD (dbdiagram.io) saved in docs/

- [x] Wireframes of the 6 main screens in Figma or on paper: home/search, listing, create listing, profile, conversations, login

**Definition of Done:** the repo contains a backlog, an ERD and wireframes.

### Stage 1 — Project foundation and infrastructure (1 week)

Goal: an empty but professionally set up backend that starts with one command. Each technology is added in the stage that needs it: Redis in Stage 2, MinIO in Stage 3, React in the first stage with frontend tasks. Each step is 1 issue + 1 branch + 1 PR.

**1a. Empty Django project + health endpoint + first test**

- [x] Django 5 + Django REST Framework in backend/ (Python 3.13)

- [x] GET /api/health/ returns {"status": "ok"}

- [x] pytest + pytest-django and a test for the health endpoint

DoD: runserver starts locally, /api/health/ returns 200, pytest passes.

**1b. PostgreSQL in Docker Compose + secrets outside the code**

- [x] docker-compose.yml with the services db (PostgreSQL 16) and backend

- [x] django-environ, .env.example in the repo, .env in .gitignore

- [x] Settings split into base, dev and prod

DoD: docker compose up starts the database and the backend, migrate runs against PostgreSQL, tests pass against PostgreSQL, no secrets in Git.

**1c. Linters and CI**

- [x] ruff + black, hooked into pre-commit

- [x] GitHub Actions on every pull request: lint + pytest with a PostgreSQL service container

- [x] main protection: merge only through a PR and with green CI

DoD: CI is green on a clean PR and red on a formatting error; direct pushes to main are blocked.

**1d. API documentation + README**

- [x] drf-spectacular with Swagger UI at /api/docs/

- [x] README with instructions for running locally and with Docker

DoD: /api/docs/ shows the health endpoint; the project starts using only the README instructions.

**Definition of Done:** docker compose up starts backend + PostgreSQL, /api/health/ and /api/docs/ work, CI is green, main is protected, the README explains how to start the project, all issues of the stage are closed through merged PRs.

### Stage 2 — Users and authentication (2 weeks)

Goal: a user can go through the whole journey registration → email → login → profile, in the API and in the browser. Each step is 1 issue + 1 branch + 1 PR, in this order.

**2a. Custom User model with email login + Profile**

- [x] New app accounts; User model with email instead of username, is_verified; custom UserManager

- [x] AUTH_USER_MODEL = "accounts.User"; Profile (display_name, city, rating_avg) created automatically with the User; avatar comes in Stage 3 with photo upload

- [x] Both models in Django admin; tests for the manager and the profile

DoD: createsuperuser asks for an email, admin login works with email, pytest passes in CI. The local database is recreated once because the user model changed.

**2b. Registration + uniform error format**

- [x] POST /api/auth/register/ (email, password, display_name) with Django's password validators; the new user has is_verified = False

- [x] Custom DRF exception handler with the error format from the "API design" section

DoD: registration returns 201; a duplicate email returns 400 in the uniform format.

**2c. JWT login, refresh and logout**

- [x] djangorestframework-simplejwt with the token blacklist

- [x] /auth/token/ returns an access token, the refresh token goes into an httpOnly cookie; /auth/token/refresh/ with rotation; /auth/logout/ blacklists the refresh token

- [x] An unverified user can log in; email verification is required later for publishing a listing (Stage 3)

DoD: after logout the old refresh token no longer works.

**2d. Redis + Celery worker**

- [ ] redis and worker services in docker-compose.yml, config/celery.py

- [ ] Console email backend in dev; a trivial task with a test (eager mode in tests)

DoD: docker compose up starts db, redis, backend and worker; the task runs in the worker.

**2e. Email verification**

- [ ] Registration queues a Celery task that sends an email with a link (token with an expiry)

- [ ] POST /auth/verify-email/ and POST /auth/resend-verification/ (does not reveal whether an email exists)

DoD: the link from the email sets is_verified = True; an invalid or expired token is rejected.

**2f. Password change and reset**

- [ ] POST /auth/password-change/ (logged in)

- [ ] POST /auth/password-reset/ and /auth/password-reset/confirm/ (email through Celery, same response for an unknown email)

DoD: request → email → new password → login with the new password works.

**2g. Profile API**

- [ ] GET and PATCH /users/me/; GET /users/{id}/ without the email

- [ ] Avatar upload in Stage 3 (with S3 storage), account deletion in Stage 6 (GDPR)

DoD: an anonymous user gets 401 on /users/me/; the public profile does not show the email.

**2h. Rate limiting + coverage gate**

- [ ] DRF throttling on login, register, password-reset and resend-verification; 429 in the uniform format

- [ ] pytest-cov; CI fails below 80% coverage

DoD: repeated failed logins return 429; CI shows the coverage.

**2i. Frontend skeleton**

- [ ] Vite + React + TypeScript + Tailwind + React Router in frontend/

- [ ] ESLint + Prettier in pre-commit; Vitest + React Testing Library; a frontend job in CI (lint, tsc, test, build), required for merging into main

- [ ] Vite proxy /api → backend, so the refresh cookie works without CORS

DoD: npm run dev shows the home page; the frontend CI job is green.

**2j. Frontend: registration, login, auth context**

- [ ] Axios client with automatic refresh on 401; auth context with the access token in memory only

- [ ] Register and login pages (React Hook Form + Zod), logout in the header

DoD: register → login → reload keeps the session → logout.

**2k. Frontend: protected routes, email verification, password, profile**

- [ ] ProtectedRoute; /verify-email page; "forgot password" and "new password" pages

- [ ] Profile page with editing and password change; banner for an unverified email

DoD: the whole journey register → email → login → profile works in the browser.

**Definition of Done:** a user goes through the whole journey registration → email → login → profile, backend coverage is above 80% (checked in CI), all issues of the stage are closed through merged PRs.

### Stage 3 — Listings and photos (3 weeks)

- [ ] Models Book, Listing, ListingImage, Subject, City + migrations and seed data

- [ ] CRUD API with owner permissions, soft delete, mark-sold

- [ ] Order model and API for ordering with cash on delivery (1 order = 1 listing); the listing becomes "Sold" when the order is received

- [ ] MinIO in docker-compose.yml as S3-compatible storage for local development

- [ ] Photo upload to S3-compatible storage, validation, thumbnails in Celery

- [ ] Book data by ISBN through the Open Library API (cached in Redis)

- [ ] Frontend: listing form (multi-step), listing page, "My listings"

- [ ] Django admin set up for moderation

**Definition of Done:** a listing is created, edited and sold from the UI; another user gets 403 when trying to edit it (covered by a test).

### Stage 4 — Search, filters and favorites (2 weeks)

- [ ] PostgreSQL full-text search (SearchVector, SearchRank) with a GIN index

- [ ] pg_trgm for tolerance to typos

- [ ] django-filter for the filters, sorting, pagination

- [ ] Favorite listings

- [ ] Frontend: search bar, filter panel synced with the URL (to share a search), infinite scroll

- [ ] Query check with django-debug-toolbar for N+1 problems

**Definition of Done:** searching for part of a title with a typo finds the book; the list makes a fixed number of SQL queries.

### Stage 5 — Messages and real-time chat (2–3 weeks)

- [ ] Models Conversation, Message; REST API for the history

- [ ] Django Channels + Redis channel layer, WebSocket authentication with JWT

- [ ] Unread messages indicator

- [ ] Notification model + email notification if the user is not online

- [ ] Frontend: conversation list, chat window, reconnect when the connection drops

- [ ] Tests for the consumers (channels.testing)

**Definition of Done:** two users in different browsers chat in real time; a third user cannot read their conversation.

### Stage 6 — Reviews, moderation and product polish (2 weeks)

- [ ] Reviews and the seller's average rating

- [ ] Listing reports and a moderator workflow

- [ ] Account deletion (GDPR), Privacy Policy and Terms

- [ ] Empty states, loading skeletons, error pages, responsive check

- [ ] E2E tests with Playwright for 3–4 key scenarios

**Definition of Done:** all Must and Should stories are done; the E2E tests pass in CI.

### Stage 7 — Production deployment (1–2 weeks)

- [ ] Production Dockerfiles (multi-stage build), Gunicorn/Uvicorn + Nginx

- [ ] VPS or PaaS, domain, HTTPS (Let's Encrypt)

- [ ] CD in GitHub Actions: build the images, push to a registry, deploy on merge into main

- [ ] Automatic database backup

- [ ] Sentry, logs, UptimeRobot

- [ ] Seed with realistic demo data and a demo account for employers

**Definition of Done:** the application is publicly available on its own domain, deployment is automatic.

### Stage 8 — Presentation (1 week)

- [ ] README with a description, screenshots, a GIF demo, an architecture diagram, a link to the live version

- [ ] "Technical decisions and trade-offs" section (useful for interviews)

- [ ] Short video (2–3 min) with a demo

- [ ] Pin the repo on the GitHub profile and describe it in the CV and on LinkedIn

## Workflow

Even when working alone, the process should look like a team's: an employer will look at the history on GitHub, not only at the final code.

**Git and pull requests**

- Branching: GitHub Flow — main always works, every task is in its own branch (feature/listing-crud, fix/login-throttle).

- Commit messages follow Conventional Commits: feat(listings): add mark-sold endpoint, fix(auth): handle expired refresh token.

- Every change goes in through a pull request linked to an issue (Closes #12), with a short description and screenshots for UI changes.

- main is protected: merge only with green CI.

**Testing strategy**

| Level       | What is tested                                               | Tool                                           |
|-------------|--------------------------------------------------------------|------------------------------------------------|
| Unit        | Models, serializers, business rules, helper functions        | pytest, Vitest                                 |
| Integration | API endpoints with a database, permissions, WebSocket consumers | pytest-django, DRF APIClient, channels.testing |
| Component   | React components and forms                                   | React Testing Library                          |
| E2E         | Registration → listing → search → message                    | Playwright                                     |

Rule: every bug gets a test that reproduces it before it is fixed.

**CI/CD pipeline (GitHub Actions)**

1.  On a pull request: lint (backend and frontend), type check (mypy, tsc), tests with PostgreSQL and Redis service containers, coverage report.

2.  On merge into main: build the Docker images, push to GitHub Container Registry.

3.  Deploy to the server, migrations, smoke test of /api/health/.

**Documentation in the repo**

- README.md — what it is, how to start it, link to the demo

- docs/architecture.md — diagram and description of the components

- CONTRIBUTING.md and .env.example

- OpenAPI documentation generated from the code

## Risks and next steps

The biggest risk in a personal project is not technical: it is that the scope grows and the project stays unfinished. That is why the MVP is strictly limited and everything else waits.

| Risk                                 | Consequence                            | How to avoid it                                                                 |
|--------------------------------------|----------------------------------------|---------------------------------------------------------------------------------|
| Scope creep                          | The project never reaches production   | Only Must stories until the end of Stage 4; new ideas go to the backlog         |
| Real-time chat is the hardest part   | Blocks progress for weeks              | REST messages first, WebSockets are added on top of a working model             |
| New to you: Channels, Celery, S3     | Slow start, wrong architecture         | A small separate prototype (spike) of 1–2 days before each new technology       |
| Lack of time (university, exams)     | Long breaks, lost context              | Small issues (up to 3 hours), a short "where I stopped" note at the end of each session |
| Hosting costs                        | Monthly fees                           | A VPS for about €5/month or free plans; R2 has a free tier for photos           |
| Abuse (spam, fake listings)          | The live demo looks bad                | Verified email required to publish, rate limiting, moderation                   |

**First steps this week:**

- [x] Create the repository and the GitHub Projects board

- [x] Draw the ERD from the model in this document

- [x] Make wireframes of the home page and the listing page

- [x] Prepare docker-compose.yml with PostgreSQL and an empty Django project
