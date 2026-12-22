# Contributing

Contributions to **AI SSC Board Exam Command Center** are welcome!

## Development Setup

1. Ensure Node.js 24 (see `.nvmrc`) is installed.
2. Copy `.env.example` to `.env` and add your `GEMINI_API_KEY`.
3. Install dependencies and initialize the database:
   ```bash
   npm run install:all
   npm run db:init
   ```
4. Start backend and frontend in separate terminals:
   ```bash
   npm run dev:backend
   npm run dev:frontend
   ```

## Guidelines

- Never commit `.env`, SQLite database files, or personal uploads (`uploads/`, `Homework/`).
- Run `npm run build` before opening a pull request to verify both frontend and backend compile cleanly.
