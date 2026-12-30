# Medha AI: BD Exam Companion

![Frontend](https://img.shields.io/badge/Frontend-React%20%2B%20TypeScript%20%2B%20Vite-61DAFB?logo=react&logoColor=black)
![Backend](https://img.shields.io/badge/Backend-Node%20%2F%20Express-339933?logo=node.js&logoColor=white)
![AI](https://img.shields.io/badge/AI-Gemini%20API-4285F4)
![FastAPI](https://img.shields.io/badge/v2%20Backend-FastAPI-009688?logo=fastapi&logoColor=white)

Medha AI is a study app for students in Bangladesh preparing for SSC and HSC board exams (NCTB curriculum) and O/A Levels. It turns practice into a game with XP, streaks, and a leaderboard, uses Google's Gemini model as a tutor that explains answers, and includes a virtual lab for interactive science experiments. Built as a prototype in Google AI Studio.

Built in June 2026.

## Status and comparison

- **Status:** Local `v2` FastAPI + React/TypeScript PWA prototype; not deployed to a public URL.
- **Collaboration:** Collaboration is invited — open an issue or pull request, or reach out via my [GitHub profile](https://github.com/Oliul-Taj).
- **Comparison:** Compared to video-first platforms such as [Khan Academy](https://www.khanacademy.org/), [10 Minute School](https://10minuteschool.com/), and [Shikho](https://shikho.com/), Medha AI pairs Bangladesh NCTB SSC/HSC and O/A-Level practice with deterministic rubric and unit-tolerance answer-script grading (`marking.py`), interactive virtual labs, and optional Gemini tutoring.
- **Measured benchmark:** Running `v2/backend/app/services/marking.py` (`mark`, 3-point rubric with keyword groups and numeric/unit tolerance) via [`benchmarks/bench_marking.py`](benchmarks/bench_marking.py) grades 5,000 scripts in 224.93 ms (22.2k scripts/s, 45.0 µs/script) locally with zero LLM token cost.

![Medha AI v2 rubric marking benchmark](assets/benchmark-marking.png)

- **Side-by-side with simple graders:** [`benchmarks/compare_marking.py`](benchmarks/compare_marking.py) marks the same 37 hand-labelled answers to 6 written questions with Medha's rubric marking, an exact-match grader and a keyword-overlap grader. Medha gave the exact hand mark for 91.9% of answers, against 59.5% for keyword matching (54% higher) and 45.9% for exact match.

![Medha AI marking vs exact-match and keyword baselines](assets/compare-marking.png)

![Terminal output of the Medha AI marking comparison](assets/compare-marking-terminal.png)

## v2 Application (`v2/`)

The full-stack v2 implementation is in [`v2/`](v2/): a FastAPI backend and React + TypeScript PWA frontend with board-exam practice, rubric-based written answer evaluation, offline support, teacher/admin workflows, and optional Gemini AI integration.

```bash
cd v2
./setup.sh            # local dev run (or: docker compose up --build)
```

Details, demo roles, and setup instructions are in [`v2/README.md`](v2/README.md) and [`v2/DEVELOPMENT_PLAN.md`](v2/DEVELOPMENT_PLAN.md).

<p align="center">
  <img src="images/dashboard.png" width="800" alt="Medha AI dashboard">
</p>

## Features
- **Board-exam practice:** quizzes and past-paper questions for NCTB SSC/HSC and English-medium O/A-Level
- **AI tutor & generator:** Gemini-powered explanations in English, Bangla, or Banglish, plus custom board-style question generation (API called server-side so keys stay off the client)
- **Answer script evaluator:** checks typed or handwritten answers against marking schemes
- **Gamified progress:** XP, levels, streaks, badges, focus timer, study planner, and leaderboard
- **Virtual lab:** interactive simulated science experiments such as acid-base titration

## Screens
| Dashboard | Past paper library | Question generator |
|---|---|---|
| ![](images/dashboard.png) | ![](images/past-paper-library.png) | ![](images/question-generator.png) |

| AI tutor chat | Answer script evaluator | Virtual lab |
|---|---|---|
| ![](images/ai-tutor-chat.png) | ![](images/answer-script-evaluator.png) | ![](images/virtual-lab.png) |

> Screenshots were taken from a local build of the prototype.

## Tech stack
React, TypeScript, Vite, Node/Express server (`server.ts`), Gemini API.

## Repository structure
```text
├── images/                      # 6 prototype screenshots (dashboard, past papers, tutor, evaluator, lab)
├── v2/                          # FastAPI + React/TypeScript v2 application
├── .github/workflows/           # CI workflow for v2
└── README.md
```
