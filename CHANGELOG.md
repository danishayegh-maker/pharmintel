# CHANGELOG

## V1 — Baseline (as uploaded)
PubMed polling → dedup → LLM/analyzer classification → in-app notifications → source link.

## V2 — Journal credibility & tunable cadence
- `app/credibility.py`: journal credibility scoring (curated top-tier list + heuristic fallback).
- Pipeline now drops low-credibility PubMed results before spending an LLM call on them.
- `POLL_INTERVAL_MINUTES`, `MIN_CREDIBILITY_SCORE` now configurable via `.env`.
- `Article.source`, `Article.credibility_score` columns added.

## V3 — Multi-source ingestion
- `app/sources/clinicaltrials.py`: new drug trial registrations from ClinicalTrials.gov.
- `app/sources/biorxiv.py`: bioRxiv/medRxiv preprints (always labeled "not peer-reviewed").
- Pipeline merges all three streams; credibility filter only applies to PubMed (trials/preprints
  are kept but clearly labeled instead of silently dropped).

## V4 — Real outbound notifications
- `app/notifier.py`: email (SMTP) and Telegram bot dispatch, best-effort/never blocks ingestion.
- Every dispatched message always includes the source link (product requirement).
- All channels are optional/inert until configured in `.env`.

## V5 — Structured evidence extraction
- Analyzer prompt + schema extended with PICO fields (population/intervention/comparison/outcome)
  and an Oxford CEBM evidence level (1a–5).
- Fallback (no-LLM-key) analyzer returns safe placeholders for these fields.

## V6 — Search & filtering
- `/api/v1/articles` now accepts `q`, `category`, `source`, `evidence_level`, `min_importance`.
- `/api/v1/categories` returns distinct values to populate the filter bar.
- Frontend home page gained a server-rendered filter form (no client JS required).

## V7 — Analytics dashboard
- `/api/v1/analytics/trends`: category/source breakdown, score averages, top articles, over N days.
- New `/analytics` page with simple bar charts.

## V8 — Auth & personalized subscriptions
- `app/auth.py`: JWT-based register/login (`passlib` + `python-jose`).
- `User` model with per-user category/keyword subscriptions, min-importance threshold, and a
  personal Telegram chat id.
- `dispatch_to_subscribers()` sends a personalized notification to every matching user in addition
  to the global admin channels from V4.

---

## Bug-review pass (this session)
Everything above was re-audited end-to-end before delivery:
- **Static checks**: every backend `.py` file compiled cleanly with `python -m py_compile`
  (no syntax errors).
- **Schema/model/pipeline consistency**: manually cross-checked that every field written in
  `pipeline.py` exists on `Article`/`ArticleOut`, and that no field is passed twice (the earlier
  draft had `source` both inside `raw` and as an explicit kwarg — fixed so `source` only ever
  comes from the per-record dict).
- **Pure-logic runtime tests** (no external deps needed, run directly in the sandbox):
  - `credibility.score()` / `is_indexed()` / `source_label()` — verified against known and
    unknown journal names.
  - Subscription-matching logic (`_matches_subscription`) — verified against 5 hand-built
    scenarios (importance threshold, category filter, keyword filter, combinations).
- **Frontend**: `tsc --noEmit` run against all `.tsx`/`.ts` files. No real type or syntax errors —
  remaining diagnostics are only "cannot find module next/react" style noise from not having
  `node_modules` installed (no network access in this sandbox to run `npm install`), which
  disappears once you run `npm install` in `frontend/`.
- Existing unit tests (`tests/test_analyzer.py`, `tests/test_health.py`) remain valid against the
  extended fallback analyzer output (superset of the original keys).

### Known non-bug caveat
`OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")` in `auth.py` is only used to render the
Swagger "Authorize" button; that endpoint expects JSON, not OAuth2 form data, so the Swagger
"Authorize" flow itself won't work out of the box. Regular clients (curl, the frontend, Postman)
are unaffected — they call `/api/v1/auth/login` with JSON and send the returned token as a normal
`Authorization: Bearer <token>` header. Flagging this here rather than silently leaving it, in
case you want a form-based login route added later for Swagger convenience.

### Not independently runtime-tested
This sandbox has no network access, so `pip install` / `npm install` could not be run, meaning the
full app was not booted end-to-end against a live Postgres/Docker stack. Please run
`docker compose up --build` on your machine as a final check before deploying.
