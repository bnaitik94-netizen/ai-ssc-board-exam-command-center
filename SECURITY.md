# Security Policy

## Reporting a Vulnerability

Please do not open public issues for security vulnerabilities or leaked credentials. Contact the repository maintainer directly.

## Configuration Best Practices

- Store `GEMINI_API_KEY` only in your local `.env` file (never commit it).
- Keep `backend/data/*.sqlite`, `uploads/`, and `Homework/` excluded from version control (already configured in `.gitignore`).
