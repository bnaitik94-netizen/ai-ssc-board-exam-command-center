# AI SSC Board Exam Command Center

[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org)
[![Express](https://img.shields.io/badge/Express-4-000000?logo=express&logoColor=white)](https://expressjs.com)
[![Gemini AI](https://img.shields.io/badge/Google%20Gemini-AI%20Powered-8E75B2?logo=google&logoColor=white)](https://ai.google.dev)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A full-stack **AI-Powered Class 10 Maharashtra SSC Board Exam Command Center** designed for structured exam preparation, daily homework tracking, mistake analysis, AI handwriting scoring, and live class integration.

---

## Key Features

- **Full-Stack Study Command Center**
  - React + Tailwind + Framer Motion + Recharts frontend with smooth analytics dashboards.
  - Node.js + Express + TypeScript backend with local **SQLite (`sql.js`)** persistence and automated scheduled jobs (`node-cron`).
- **Google Gemini AI Integration**
  - Configurable AI engine (`GEMINI_API_KEY` via `.env` or inside **Settings → AI Settings**).
  - Supports intelligent study assistance and **AI Handwriting Scoring** with timer & progress charts.
- **Mistake Vault**
  - Track recurring mistakes, categorize weak concepts, and review them systematically before board exams.
- **Maharashtra SSC Syllabus & Timetable Sync**
  - Structured support for `semiClass8`, `semiClass9`, and `semiClass10` curricula, Sunday planning, and SSC board timetable synchronization.
- **Live Class Integration**
  - Direct **Join Live Class** integration to seamlessly launch live lecture sessions from the dashboard.
- **File & Homework Management**
  - Upload and organize study notes, exercises, and homework submissions locally via `multer`.
- **One-Click Windows Scripts**
  - `INSTALL.bat`, `START.bat`, and `STOP.bat` make setup, launch, and shutdown effortless.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, TypeScript, Vite 5, Tailwind CSS, Framer Motion, Recharts, Lucide React |
| **Backend** | Node.js, Express 4, TypeScript, `tsx`, `sql.js` (SQLite), `multer`, `node-cron` |
| **AI Engine** | Google Generative AI (`@google/generative-ai` / Gemini) |

---

## Project Structure

```text
├── backend/              # Express + TypeScript API, SQLite DB & cron jobs
│   ├── src/
│   └── package.json
├── frontend/             # React + Vite + Tailwind web dashboard
│   ├── src/
│   └── package.json
├── Homework/             # Local homework storage (gitignored)
├── uploads/              # Uploaded notes & exercises (gitignored)
├── .env.example          # Environment configuration template
├── INSTALL.bat           # First-time setup & database seed
├── START.bat             # Launch backend & frontend
└── STOP.bat              # Stop running servers
```

---

## Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/bnaitik94-netizen/ai-ssc-board-exam-command-center.git
cd ai-ssc-board-exam-command-center
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and add your Gemini API key:
```bash
copy .env.example .env
```
```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY_HERE
GEMINI_MODEL=gemini-2.5-flash
BACKEND_PORT=5000
FRONTEND_PORT=3000
BOARD_EXAM_DATE=2027-02-15T11:00:00
DAILY_HOMEWORK_DEADLINE=22:45
```
*(You can also configure the API key directly inside the web app under **Settings → AI Settings**.)*

### 3. Install & Run

**Windows One-Click:**
1. Double-click **`INSTALL.bat`** once to install packages and seed the database.
2. Double-click **`START.bat`** anytime to launch the app at `http://localhost:3000`.
3. Double-click **`STOP.bat`** to shut down the servers.

**Manual CLI:**
```bash
npm run install:all
npm run db:init
npm run dev:backend   # Terminal 1
npm run dev:frontend  # Terminal 2
```

---

## Author

**Naitik Bobade** — [@bnaitik94-netizen](https://github.com/bnaitik94-netizen)

## License

Licensed under the [MIT License](LICENSE).
