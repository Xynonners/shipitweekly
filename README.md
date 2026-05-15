# Market Analyst App

FastAPI MVP for publishing market summaries, browsing/searching archives, managing email subscriptions, and administering published content.

## Supply-Chain Policy

Use `uv sync` for dependency installation. The project config sets `tool.uv.exclude-newer` to `2026-05-08T00:00:00Z`, which excludes dependencies released less than 7 days before this project was created.

No JavaScript package manager is required; the frontend is served as static HTML/CSS/JS by FastAPI.

## Run Locally

1. Copy environment settings:

```bash
cp .env.example .env
```

2. Start PostgreSQL:

```bash
docker compose up -d db
```

The database is exposed on host port `5433` to avoid conflicts with local PostgreSQL
instances that commonly use `5432`.

3. Install dependencies:

```bash
uv sync
```

4. Start the app:

```bash
uv run uvicorn app.main:app --reload
```

5. Open `http://127.0.0.1:8000`.

Default admin credentials come from `.env`. Change `ADMIN_PASSWORD` and `SECRET_KEY` before sharing a deployment.

## Features

- Latest published market summary on the homepage
- Historical archive with keyword search and category filtering
- Email subscribe and unsubscribe flow
- Admin login with signed HTTP-only session cookie
- Admin create, edit, delete, and publish/unpublish summaries
- PostgreSQL-ready SQLAlchemy persistence
- Manual email digest trigger with SMTP support or dry-run logging

## API Overview

- `GET /api/summaries/latest`
- `GET /api/summaries?search=&category=`
- `GET /api/categories`
- `POST /api/subscriptions`
- `POST /api/unsubscribe`
- `POST /api/admin/login`
- `GET /api/admin/summaries`
- `POST /api/admin/summaries`
- `PUT /api/admin/summaries/{summary_id}`
- `DELETE /api/admin/summaries/{summary_id}`
- `POST /api/admin/digests/send`

## Notes

If `DATABASE_URL` is unset, the app falls back to local SQLite for quick demos. PostgreSQL is the intended deployment database.
