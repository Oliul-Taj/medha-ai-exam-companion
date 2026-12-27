# Medha AI v2

Exam practice for SSC, HSC and O Level: adaptive questions, written answers marked point by point with a teacher as backup, a tutor that answers from notes, and five virtual labs. The June 2026 prototype is in `../v1/`. Scope and design: [DEVELOPMENT_PLAN.md](./DEVELOPMENT_PLAN.md).

## Run

```bash
./setup.sh
```

Needs Python 3.11+, Node 20+ and internet. Every start installs fresh packages (a minute or two). Ctrl+C, or closing the terminal, stops the app and deletes the packages and download cache. Your database in `backend/data` is kept. Open http://127.0.0.1:5176 (API docs: http://127.0.0.1:8003/api/v1/docs).

Demo accounts are buttons on the sign-in page (password `MedhaV2!2026`).

| Role | Email | Try this |
|---|---|---|
| Student, O Level | student@medha.demo | Written, Electricity: answer without a unit and see the mark it costs |
| Student, HSC | hsc@medha.demo | Open Practise, turn off Wi-Fi, keep going |
| Teacher | teacher@medha.demo | Mark the waiting answer, test a rubric in the question bank |
| Administrator | admin@medha.demo | Totals, staff, approve questions |

## Turn on AI

Everything above works without a key. With one, handwritten photos are marked by Gemini and the tutor writes its own replies:

```bash
export MEDHA_GEMINI_API_KEY=...
export MEDHA_GEMINI_MODEL=gemini-3.5-flash   # same model as v1
export MEDHA_PRICE_IN=3600 MEDHA_PRICE_OUT=30000   # paisa per million tokens: set from your bill
./setup.sh
```

The Gemini path has been tested with simulated replies only, not with a live key.

## Test

```bash
# with the app running, in a second terminal
(cd backend && .venv/bin/python -m pytest -q)
(cd frontend && npm run build)
```

## Production

`docker compose up --build` with `POSTGRES_PASSWORD`, `MEDHA_JWT_SECRET`, `MEDHA_FIELD_ENCRYPTION_KEY`, `MEDHA_SIGNING_SECRET` (32+ characters each), and for the first run `MEDHA_ADMIN_EMAIL` / `MEDHA_ADMIN_PASSWORD`. To use AI there, add the Gemini variables to the backend service. Put HTTPS in front, and back up `MEDHA_FIELD_ENCRYPTION_KEY`.
