# MEDIGUARD AI - FastAPI backend

Backend for the MEDICURE React frontend: signup/login (JWT), dashboard, medicines (+ what-if simulation),
reminders, explainable warnings, interaction graph, prescription history/compare, scanner (OCR + verification)
and a grounded AI assistant.

## Run
```bash
cd backend
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                      # Windows: copy .env.example .env  (then edit SECRET_KEY)
uvicorn app.main:app --reload --port 8000
```
Open **http://localhost:8000/docs** (Swagger). Click *Authorize* and paste the `access_token` from `/auth/login`.
Tables are created automatically on startup. SQLite is the default; for PostgreSQL set `DATABASE_URL`
(`postgresql+psycopg2://user:pass@localhost:5432/mediguard`) and install `psycopg2-binary`.

Tests: `pytest -q`

## Endpoints (all under `/api/v1`, Bearer token except auth)
| Area | Endpoints |
|---|---|
| Auth | `POST /auth/signup` `POST /auth/login` `GET/PATCH /auth/me` `POST /auth/change-password` `POST /auth/forgot-password` `POST /auth/reset-password` |
| Dashboard | `GET /dashboard` (stats, medicines, safety score, today's reminders) |
| Medicines | `GET/POST /medicines` `GET/PATCH/DELETE /medicines/{id}` `GET /medicines/catalog` `POST /medicines/simulate` (What-If) |
| Reminders | `GET /reminders?date=` `POST /reminders` `DELETE /reminders/{id}` `POST/DELETE /reminders/{id}/taken` |
| Warnings | `GET /warnings` (level, reason -> why it matters -> what to consider, source) |
| Graph | `GET /graph` (nodes, edges, legend counts) |
| History | `GET/POST /history/snapshots` `GET /history/compare` `GET /history/report` |
| Scanner | `POST /scanner/analyze` (image -> OCR -> match) `POST /scanner/match-text` `POST /scanner/confirm` |
| Assistant | `POST /assistant/chat` `GET/DELETE /assistant/history` |

Signup/login validation mirrors your React rules (name letters only, 10-digit Indian mobile, strong password).
`frontend-integration/api.js` is a ready fetch client: copy it to `src/api.js` and replace the `localStorage`
user logic in `Login.js` / `Signup.js` with `api.login(...)` / `api.signup(...)`, and replace the hard-coded
arrays in each page with `api.dashboard()`, `api.medicines()`, `api.warnings()`, etc.

## How the safety engine works (`app/safety_engine.py`, `app/knowledge_base.py`)
Rule-based and explainable: ingredient resolution (brand -> ingredient, e.g. Dolo/Combiflam -> paracetamol),
interaction rules, duplicate ingredients, same-class duplication, spacing rules (only fire when scheduled times are
too close) and food-timing notes. Score = 100 minus 25/10/3 per High/Caution/Info finding.
Medicines the engine has no data for are reported as `unverified` and are never called "safe".

## Optional features
* **Gemini**: set `GEMINI_API_KEY` (and `GEMINI_MODEL` if the default is retired). The model only sees the user's own
  findings as context; any failure falls back to the rule-based answer. (Called directly over REST, not via LangChain.)
* **PaddleOCR**: `pip install paddlepaddle paddleocr` to enable `/scanner/analyze`. Without it that endpoint returns 503
  and `/scanner/match-text` still works.

## Known limitations (be upfront about these in your viva/report)
* The knowledge base is a small **curated starter set**, not clinical grade. Verify/expand it (DrugBank, openFDA, a pharmacist).
* Forgot-password does not send email yet (dev mode returns the token in the response; production only logs).
* Login rate-limiting is in-memory (single process). Use Redis/gateway limits for multi-worker deployments.
* Schema is created with `create_all`; use Alembic migrations for production.
* Not yet run against a live server in the authoring environment (no network to install FastAPI); the safety engine,
  OCR matcher, security helpers and comparison logic were executed and tested, and `tests/test_api.py` covers the HTTP layer.
