# Medha AI v2: development plan

26 December 2026. Based on `00_assessment/Medha-AI-commercial-assessment.md`.

## Position

Others drill multiple choice. Medha shows where written marks are won and lost, for HSC science and O Level first.

## What changed from v1

| Area | v1 | v2 |
|---|---|---|
| Data | Lost on reload | Database, accounts, offline practice that syncs later |
| Marking | Model gives a number out of 10 | Fixed rubric. Each mark shows its evidence. The server adds up marks; a model may only tick rubric points and must quote the script |
| Doubt | None | Under 70% confidence goes to a teacher. The bank page tracks how often automatic marks are within 1 of the teacher's |
| Cost | Unlimited 15 MB uploads | Daily limits per plan held under parallel requests, cost ledger in taka, shared answers cached |
| Tutor | Open prompt | Finds matching notes, names them, asks a guiding question, admits gaps. Messages about self-harm get a caring reply at once and never reach a model |
| Labs | 2, with a straight-line pH formula | 5 with correct physics and chemistry, a personal unknown each day, result checked on the server |
| Children | None | Guardian agreement under 18, nickname-only opt-in leaderboard, parent link that shows no answers |

The v1 sample question "x² + (k+3)x + k = 0" had a wrong answer key: its roots are real for every k. It is replaced by a corrected question. The O Level paper data in `study app` is presented as a 2025 Cambridge paper, so it was not reused.

## Structure

```
backend/app/content    questions and rubrics, tutor notes (all original, English and Bangla)
backend/app/services   marking, learning (plans, streak, mastery, next question), notes search, labs, gemini
backend/app/routers    study (students), teach (teachers)
frontend/src/pages     Home, Practice, Write, Labs, Bank
```

## Interface decisions

- The page is an exam booklet: ruled lines, margin, blue ink. Red is kept for marks.
- Right and wrong are shown by words and icons as well as colour. Keys 1 to 4 answer a question.
- One question at a time in practice; the real exam format in timed tests.
- The pendulum lab offers a reading without motion for people who switch animation off.

## Not built yet

| Item | Needs |
|---|---|
| 2,500 questions | Teachers. v2 has 33 and an entry form with second-teacher approval |
| Proof of 85% agreement on handwriting | 50 to 100 real scripts marked by two teachers, plus a Gemini key |
| bKash / Nagad payment | Merchant account. The demo has a pretend button, off in production |
| Phone OTP and Google sign-in | SMS and Google accounts |
| Typeset formulas (KaTeX), AI question generator | Next phase. Generated questions should enter as drafts for the same approval |
| Android app, Alembic migrations, Redis | Next phase. The site installs from the browser |

## Before opening to students

1. A subject teacher reads every question, rubric and note. Numerical keys are recomputed by the tests; wording and Bangla have not been checked by a teacher.
2. Run the script trial above. Do not advertise automatic marking of handwriting before it.
3. Legal review of consent for minors under PDPA 2026.
4. Test on PostgreSQL (only SQLite so far) and load-test an exam-eve evening.
