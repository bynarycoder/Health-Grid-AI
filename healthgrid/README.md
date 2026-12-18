# HealthGrid AI

Facility finder for Yola North and Yola South, built on public data. Two clients read one public view, so the list, the map and the assistant cannot disagree about what a facility offers.

**Status:** contract and data model agreed, backend skeleton running with 7 contract tests. Ingestion and the real queries are the next task.

## Layout

```
healthgrid/
  api/                 FastAPI
    app/core/          configuration, database connection
    app/features/
      facilities/      router, service, repository, models, schemas
      services/        the controlled vocabulary
      assistant/       provider seam, template provider, endpoint
      reports/         public correction reports
    app/tests/         contract tests
  web/                 frontend (not started, see web/README.md)
  schema.sql           PostgreSQL schema, 11 tables, 2 triggers, facility_public view
  docs/
    api-contract.md
    grid3-counts-yola.md
    grid3-gap-and-assistant-design.md
```

## Run it

```bash
cd healthgrid/api
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8010     # /health, /api/v1/facilities, /docs
pytest -q                                      # 7 contract tests
```

The database is not required for the contract tests: they exercise validation, the error shape and the assistant's refusal rules. Point `DATABASE_URL` at Postgres when the repository is wired.

## The three rules that matter more than the endpoints

1. **A field we do not have returns `null`.** Never defaulted, never inferred, never borrowed from a neighbouring record. `openNow: null` means "hours not recorded", not "closed".
2. **One error shape**, always: `{"error": {"code": "...", "message": "..."}}`.
3. **Everything camelCase**, so the Pydantic schemas and the TypeScript types read the same.

## Data

GRID3 NGA Health Facilities v4.0, CIESIN, Columbia University, CC BY 4.0, via HDX. Yola North 81 facilities, Yola South 83, **161 of 164 with usable coordinates**. OpenStreetMap supplies tiles only (ODbL 1.0 is share-alike, so it stays out of our database). NHFR is a cross-check, not a source.

Attribution as rendered in the interface: `GRID3 NGA Health Facilities v4.0 (CIESIN, Columbia University, CC BY 4.0)`.

No restricted or partner data is in scope. Nothing from a partner dataset may enter this repository, the demo, or any unapproved service.

## The assistant

Retrieval first: SQL returns the facility facts, a provider only phrases them. The default provider is `template`, which makes no network call and needs no approval. A hosted provider would sit behind the same one-method interface and be switched on by configuration only when ATF approves it in writing.

## What is not built

Ingestion from the GRID3 file, the real repository queries, the services vocabulary endpoint's counts, the reports and verification endpoints, and the frontend. The API contract in `docs/` is the boundary; keep it and the pieces can be built in parallel.
