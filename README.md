# Medha AI: BD Exam Companion

Medha AI is a study app for students in Bangladesh preparing for SSC and HSC board exams (NCTB curriculum) and for O and A Levels. It turns practice into a game with XP, streaks and a leaderboard, uses Google's Gemini model as a tutor that explains answers, and has a virtual lab where students can try science experiments on screen. I built the prototype in Google AI Studio.

Built in June 2026.

The source code and project documents are not public because this work was done for someone else. This repo only shows what the project does, my part in it and some images.

## Screens
| Dashboard | Past paper library | Question generator |
|---|---|---|
| ![](images/dashboard.png) | ![](images/past-paper-library.png) | ![](images/question-generator.png) |

| AI tutor chat | Answer script evaluator | Virtual lab |
|---|---|---|
| ![](images/ai-tutor-chat.png) | ![](images/answer-script-evaluator.png) | ![](images/virtual-lab.png) |

The screenshots come from a local build of the prototype.

- Dashboard: practice accuracy, exam countdown, streak, a focus timer and a study planner
- Past paper library: board questions filtered by curriculum, subject and level
- Question generator: AI-made board-style questions by subject, chapter and difficulty
- AI tutor chat: answers in English, Bangla or Banglish
- Answer script evaluator: checks typed or handwritten answers against the marking scheme
- Virtual lab: simulated science experiments such as acid-base titration

## What's in it
- Quizzes and board-question practice for NCTB SSC/HSC and English-medium O/A-Level
- AI tutor that explains answers and generates questions (Gemini API, called from the server so the key stays off the client)
- Gamified progress: XP, levels, streaks, badges and a leaderboard
- Virtual lab component for interactive science experiments

## Stack
React, TypeScript, Vite, Node/Express server (`server.ts`), Gemini API.
