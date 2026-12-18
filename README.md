# Health-Grid-AI

One repository, two projects. Both use feature-first clean architecture: a feature owns a capability, an entity owns a concept, shared owns only plumbing, and dependencies point one way.

| Folder | Project | Status |
|---|---|---|
| `atf-todo/` | ATF Warm-Up Exercise: To-Do List Web Application. FastAPI + SQLite, authentication, per-user lists, 25 tests | Running |
| `healthgrid/` | HealthGrid AI: facility finder on GRID3 data for Yola North and Yola South. FastAPI + PostgreSQL, contract-first | Skeleton with 7 contract tests |

## Quick start

```bash
# to-do app (the active build)
cd atf-todo/api && pip install -r requirements.txt && uvicorn app.main:app --reload --port 8000

# healthgrid API
cd healthgrid/api && pip install -r requirements.txt && uvicorn app.main:app --reload --port 8010
```

Each folder has its own README with the detail, the API contract and the rules.

## House rules

- **One person per file at a time.** Five people on a small app loses a day to two people editing the same router.
- **The API contract is the boundary.** A backend can be rewritten file by file; the contract is what the other side is written against.
- **Unknown data returns `null`.** In both projects. The interface says "not recorded" instead of inventing something.
- **No secrets in the repository.** No API keys, no tokens, no `.env`. `COOKIE_SECURE` and `DATABASE_URL` come from the host's environment.
- **Never commit a database file.** `*.db` and `*.sqlite` are ignored.
