# Medha AI: BD Exam Companion

![Frontend](https://img.shields.io/badge/Frontend-React%20%2B%20TypeScript%20%2B%20Vite-61DAFB?logo=react&logoColor=black)
![Backend](https://img.shields.io/badge/Backend-Node%20%2F%20Express-339933?logo=node.js&logoColor=white)
![AI](https://img.shields.io/badge/AI-Gemini%20API-4285F4)
![Type](https://img.shields.io/badge/Type-Prototype%20Showcase-orange)

Medha AI is a study app for students in Bangladesh preparing for SSC and HSC board exams (NCTB curriculum) and O/A Levels. It turns practice into a game with XP, streaks, and a leaderboard, uses Google's Gemini model as a tutor that explains answers, and includes a virtual lab for interactive science experiments. Built as a prototype in Google AI Studio.

Built in June 2026.

> The source code and project documents are not public because this work was done for someone else. This repo shows what the project does, my part in it, and prototype screenshots.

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
└── README.md
```
