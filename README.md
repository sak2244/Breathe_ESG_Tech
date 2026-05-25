# Breathe ESG — Ingestion & Audit Platform

Multi-tenant prototype for ingesting SAP procurement, utility electricity, and corporate travel CSVs; normalizing to Scope 1/2/3 records; and supporting analyst review with immutable audit trails.

## Stack

- **Backend:** Django 5 + DRF + JWT
- **Frontend:** React (Vite)
- **Database:** PostgreSQL (SQLite for local quick start)

## Quick start (local)

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy ..\.env.example .env
python manage.py migrate
# Set a demo password in backend/.env (see .env.example), then:
python manage.py seed_demo --ingest-samples
python manage.py runserver
```

Copy `docs/CREDENTIALS.local.md.example` to `docs/CREDENTIALS.local.md` (gitignored) and record usernames there — **do not commit passwords**.

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 and sign in with credentials from your local setup (see below).

## Documentation

- **[docs/SUBMISSION.md](docs/SUBMISSION.md)** — 10-min demo script & rubric map (start here for reviewers)
- [docs/MODEL.md](docs/MODEL.md) — entities, tenancy, lineage
- [docs/DECISIONS.md](docs/DECISIONS.md) — architectural choices
- [docs/TRADEOFFS.md](docs/TRADEOFFS.md) — what we intentionally skipped
- [docs/SOURCES.md](docs/SOURCES.md) — source research & sample data rationale

## Sample files

Upload from `backend/sample_data/` or use `seed_demo --ingest-samples`.

## Deploy (Render)

See [render.yaml](render.yaml). Set `DJANGO_SETTINGS_MODULE=config.settings_production` and `DATABASE_URL` from managed Postgres.
