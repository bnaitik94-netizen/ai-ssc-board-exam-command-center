#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI SSC BOARD EXAM COMMAND CENTER — PART 1 BUILDER (build_part1.py)
Generates without cutting a single line:
1. Full directory structure (frontend, backend, Homework, uploads, backups)
2. Root, Backend, and Frontend package.json, tsconfig, Vite, Tailwind & PostCSS configs
3. .env.example, initial .env, .gitignore, and README.md
4. Windows Batch launchers: INSTALL.bat, START.bat, STOP.bat
5. Complete 25-table SQLite schema (backend/src/db/database.ts)
6. Exact Maharashtra Board Syllabus seed for semiClass8, semiClass9, and semiClass10 (backend/src/db/seed.ts)
7. Database CLI initializer (backend/src/db/init.ts)
"""

import os
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DIRECTORIES = [
    "backend/src/db",
    "backend/src/routes",
    "backend/src/services",
    "backend/src/utils",
    "backend/data",
    "backend/backups",
    "Homework",
    "uploads/notes",
    "uploads/exercises",
    "uploads/chat",
    "frontend/public",
    "frontend/src/components/layout",
    "frontend/src/components/common",
    "frontend/src/context",
    "frontend/src/pages",
    "frontend/src/services",
    "frontend/src/types",
]

FILES: dict[str, str] = {}

# ==============================================================================
# 1. .gitignore & .env.example
# ==============================================================================
FILES[".gitignore"] = r"""node_modules/
backend/node_modules/
frontend/node_modules/
.env
backend/.env
frontend/.env
dist/
backend/dist/
frontend/dist/
backend/data/*.sqlite
backend/data/*.sqlite-tmp
backend/backups/*.sqlite
Homework/*
!Homework/.gitkeep
uploads/*
!uploads/.gitkeep
npm-debug.log*
.DS_Store
Thumbs.db
"""

FILES[".env.example"] = r"""# ============================================================================
# AI SSC BOARD EXAM COMMAND CENTER - ENVIRONMENT CONFIGURATION
# ============================================================================
GEMINI_API_KEY=YOUR_GEMINI_API_KEY_HERE
GEMINI_MODEL=gemini-2.5-flash
BACKEND_PORT=5000
FRONTEND_PORT=3000
STUDENT_NAME=Naitik Shyam Bobade
ACTIVE_CLASS=semiClass10
BOARD_EXAM_DATE=2027-03-01T10:30:00
DAILY_HOMEWORK_DEADLINE=22:00
"""

# ==============================================================================
# 2. Root, Backend & Frontend package.json + Configs
# ==============================================================================
FILES["package.json"] = r"""{
  "name": "ai-ssc-board-exam-command-center",
  "version": "1.0.0",
  "private": true,
  "description": "Personal AI-Powered Class 10 Maharashtra SSC Board Examination Command Center",
  "scripts": {
    "install:all": "npm install --prefix backend && npm install --prefix frontend",
    "dev:backend": "npm run dev --prefix backend",
    "dev:frontend": "npm run dev --prefix frontend",
    "db:init": "npm run db:init --prefix backend",
    "build": "npm run build --prefix frontend && npm run build --prefix backend"
  }
}
"""

FILES["backend/package.json"] = r"""{
  "name": "ssc-command-center-backend",
  "version": "1.0.0",
  "private": true,
  "type": "commonjs",
  "scripts": {
    "dev": "tsx watch src/server.ts",
    "start": "tsx src/server.ts",
    "db:init": "tsx src/db/init.ts",
    "build": "tsc"
  },
  "dependencies": {
    "@google/generative-ai": "^0.21.0",
    "cors": "^2.8.5",
    "dotenv": "^16.4.5",
    "express": "^4.21.1",
    "multer": "^1.4.5-lts.1",
    "node-cron": "^3.0.3",
    "sql.js": "^1.12.0",
    "uuid": "^10.0.0"
  },
  "devDependencies": {
    "@types/cors": "^2.8.17",
    "@types/express": "^5.0.0",
    "@types/multer": "^1.4.12",
    "@types/node": "^22.9.0",
    "@types/node-cron": "^3.0.11",
    "@types/uuid": "^10.0.0",
    "tsx": "^4.19.2",
    "typescript": "^5.6.3"
  }
}
"""

FILES["backend/tsconfig.json"] = r"""{
  "compilerOptions": {
    "target": "ES2022",
    "module": "CommonJS",
    "moduleResolution": "Node",
    "rootDir": "./src",
    "outDir": "./dist",
    "esModuleInterop": true,
    "forceConsistentCasingInFileNames": true,
    "strict": false,
    "skipLibCheck": true,
    "resolveJsonModule": true
  },
  "include": ["src/**/*"],
  "exclude": ["node_modules", "dist"]
}
"""

FILES["frontend/package.json"] = r"""{
  "name": "ssc-command-center-frontend",
  "version": "1.0.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite --port 3000 --host",
    "build": "vite build",
    "preview": "vite preview --port 3000"
  },
  "dependencies": {
    "clsx": "^2.1.1",
    "framer-motion": "^11.11.11",
    "lucide-react": "^0.454.0",
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "react-router-dom": "^6.27.0",
    "recharts": "^2.13.3",
    "tailwind-merge": "^2.5.4"
  },
  "devDependencies": {
    "@types/react": "^18.3.12",
    "@types/react-dom": "^18.3.1",
    "@vitejs/plugin-react": "^4.3.3",
    "autoprefixer": "^10.4.20",
    "postcss": "^8.4.47",
    "tailwindcss": "^3.4.14",
    "typescript": "^5.6.3",
    "vite": "^5.4.10"
  }
}
"""

FILES["frontend/tsconfig.json"] = r"""{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": false
  },
  "include": ["src"]
}
"""

FILES["frontend/vite.config.ts"] = r"""import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    strictPort: true,
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
      },
      '/homework-files': {
        target: 'http://localhost:5000',
        changeOrigin: true,
      },
      '/uploads': {
        target: 'http://localhost:5000',
        changeOrigin: true,
      },
    },
  },
});
"""

FILES["frontend/tailwind.config.js"] = r"""/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        app: {
          bg: '#F6F8FC',
          surface: '#FFFFFF',
          text: '#172033',
          muted: '#758197',
          blue: '#356DF3',
          blueLight: '#5A8CFF',
          success: '#16A477',
          warning: '#E9A23B',
          danger: '#E45B64',
          border: '#E7EBF2',
          darkBg: '#101522',
          darkSurface: '#171F30',
          darkSecondary: '#202B40',
          darkBorder: '#2A364F',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['JetBrains Mono', 'Consolas', 'monospace'],
      },
    },
  },
  plugins: [],
};
"""

FILES["frontend/postcss.config.js"] = r"""export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
};
"""

FILES["frontend/index.html"] = r"""<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>SSC COMMAND CENTER | AI Board Preparation</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet" />
  </head>
  <body class="bg-[#F6F8FC] dark:bg-[#101522] text-[#172033] dark:text-slate-100 antialiased selection:bg-[#356DF3] selection:text-white">
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
"""

FILES["frontend/src/index.css"] = r"""@tailwind base;
@tailwind components;
@tailwind utilities;

::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
::-webkit-scrollbar-thumb {
  background: rgba(117, 129, 151, 0.3);
  border-radius: 9999px;
}
::-webkit-scrollbar-thumb:hover {
  background: rgba(53, 109, 243, 0.6);
}
"""

# ==============================================================================
# 3. WINDOWS BATCH LAUNCHERS (INSTALL.bat, START.bat, STOP.bat) & README.md
# ==============================================================================
FILES["INSTALL.bat"] = r"""@echo off
title AI SSC BOARD EXAM COMMAND CENTER - INSTALLER
color 0B
cd /d "%~dp0"

echo ============================================================================
echo          AI SSC BOARD EXAM COMMAND CENTER - SYSTEM INSTALLATION
echo ============================================================================
echo.

echo [1/6] Checking Node.js installation...
where node >nul 2>nul
if %errorlevel% neq 0 (
    color 0C
    echo [ERROR] Node.js is NOT installed. Please install Node.js LTS from https://nodejs.org/
    pause
    exit /b 1
)

echo [2/6] Checking npm installation...
where npm >nul 2>nul
if %errorlevel% neq 0 (
    color 0C
    echo [ERROR] npm is NOT available.
    pause
    exit /b 1
)

echo [3/6] Creating local folders for Homework, Uploads, and SQLite Database...
if not exist "Homework" mkdir "Homework"
if not exist "uploads\notes" mkdir "uploads\notes"
if not exist "uploads\exercises" mkdir "uploads\exercises"
if not exist "uploads\chat" mkdir "uploads\chat"
if not exist "backend\data" mkdir "backend\data"
if not exist "backend\backups" mkdir "backend\backups"

echo [4/6] Checking .env configuration...
if not exist ".env" (
    copy /Y ".env.example" ".env" >nul
    echo       Created .env from .env.example.
)

echo [5/6] Installing Backend and Frontend packages...
cd /d "%~dp0backend"
call npm install --no-audit --no-fund
if %errorlevel% neq 0 (
    color 0C
    echo [ERROR] Backend npm install failed.
    pause
    exit /b 1
)

cd /d "%~dp0frontend"
call npm install --no-audit --no-fund
if %errorlevel% neq 0 (
    color 0C
    echo [ERROR] Frontend npm install failed.
    pause
    exit /b 1
)

echo [6/6] Initializing SQLite Database with semiClass8, semiClass9, and semiClass10 Syllabus...
cd /d "%~dp0backend"
call npm run db:init
if %errorlevel% neq 0 (
    color 0C
    echo [ERROR] Database initialization failed.
    pause
    exit /b 1
)

cd /d "%~dp0"
color 0A
echo.
echo ============================================================================
echo   INSTALLATION COMPLETED SUCCESSFULLY!
echo   Double-click START.bat to launch http://localhost:3000
echo ============================================================================
pause
"""

FILES["START.bat"] = r"""@echo off
title AI SSC BOARD EXAM COMMAND CENTER - LAUNCHER
color 0B
cd /d "%~dp0"

if not exist "backend\node_modules" call INSTALL.bat
if not exist "frontend\node_modules" call INSTALL.bat
if not exist ".env" copy /Y ".env.example" ".env" >nul

set BACKEND_RUNNING=0
set FRONTEND_RUNNING=0

netstat -ano | findstr ":5000 " | findstr "LISTENING" >nul 2>nul
if %errorlevel% equ 0 set BACKEND_RUNNING=1

netstat -ano | findstr ":3000 " | findstr "LISTENING" >nul 2>nul
if %errorlevel% equ 0 set FRONTEND_RUNNING=1

if "%BACKEND_RUNNING%"=="0" (
    echo [STARTING] Backend API Server on port 5000...
    start "SSC Backend Server (5000)" /min cmd /c "cd /d "%~dp0backend" && npm run start"
) else (
    echo [STATUS] Backend server already active on port 5000.
)

if "%FRONTEND_RUNNING%"=="0" (
    echo [STARTING] Desktop UI Server on port 3000...
    start "SSC Frontend UI (3000)" /min cmd /c "cd /d "%~dp0frontend" && npm run dev"
) else (
    echo [STATUS] Frontend server already active on port 3000.
)

echo [WAIT] Waiting for http://localhost:3000 to respond...
set /a ATTEMPTS=0
:WAIT_LOOP
set /a ATTEMPTS+=1
powershell -NoProfile -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:3000' -UseBasicParsing -TimeoutSec 2; exit 0 } catch { exit 1 }" >nul 2>nul
if %errorlevel% equ 0 goto READY
if %ATTEMPTS% geq 25 goto READY
timeout /t 1 /nobreak >nul
goto WAIT_LOOP

:READY
echo [READY] Opening http://localhost:3000 in default browser...
start "" "http://localhost:3000"
timeout /t 4
"""

FILES["STOP.bat"] = r"""@echo off
title AI SSC BOARD EXAM COMMAND CENTER - SHUTDOWN
color 0E
echo Stopping Frontend (Port 3000) and Backend (Port 5000)...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":3000 " ^| findstr "LISTENING"') do taskkill /F /T /PID %%a >nul 2>nul
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":5000 " ^| findstr "LISTENING"') do taskkill /F /T /PID %%a >nul 2>nul
echo All servers stopped safely.
timeout /t 2
"""

FILES["README.md"] = r"""# AI SSC BOARD EXAM COMMAND CENTER

### Build & Run Steps
1. Run the 4 Python build scripts in order (`build_part1.py`, `build_part2.py`, `build_part3.py`, `build_part4.py`).
2. Add your `GEMINI_API_KEY` in `.env` (or configure it inside the web app under **Settings -> AI Settings**).
3. Double-click **`INSTALL.bat`** once to install packages and seed your exact `semiClass8`, `semiClass9`, and `semiClass10` syllabus.
4. Double-click **`START.bat`** anytime to launch the Command Center at `http://localhost:3000`.
5. Double-click **`STOP.bat`** to shut down the servers.
"""

# ==============================================================================
# 4. SQLITE DATABASE ENGINE & 25-TABLE SCHEMA (backend/src/db/database.ts)
# ==============================================================================
FILES["backend/src/db/database.ts"] = r"""import fs from 'fs';
import path from 'path';
import initSqlJs, { Database as SqlJsDatabase } from 'sql.js';

const DATA_DIR = path.resolve(__dirname, '../../data');
const BACKUP_DIR = path.resolve(__dirname, '../../backups');
export const DB_PATH = path.join(DATA_DIR, 'ssc_command_center.sqlite');

if (!fs.existsSync(DATA_DIR)) fs.mkdirSync(DATA_DIR, { recursive: true });
if (!fs.existsSync(BACKUP_DIR)) fs.mkdirSync(BACKUP_DIR, { recursive: true });

let sqlDb: SqlJsDatabase | null = null;

export function saveDatabaseToDisk(): void {
  if (!sqlDb) return;
  const buffer = Buffer.from(sqlDb.export());
  const tempPath = `${DB_PATH}.tmp`;
  fs.writeFileSync(tempPath, buffer);
  fs.renameSync(tempPath, DB_PATH);
}

export class PreparedStatement {
  constructor(private dbInstance: SqlJsDatabase, private sql: string) {}

  private normalizeParams(params: any[]): any[] {
    if (params.length === 1 && Array.isArray(params[0])) return params[0];
    return params.map((p) => (p === undefined ? null : p));
  }

  all(...params: any[]): any[] {
    const stmt = this.dbInstance.prepare(this.sql);
    const bound = this.normalizeParams(params);
    if (bound.length > 0) stmt.bind(bound);
    const rows: any[] = [];
    while (stmt.step()) rows.push(stmt.getAsObject());
    stmt.free();
    return rows;
  }

  get(...params: any[]): any | undefined {
    const rows = this.all(...params);
    return rows.length > 0 ? rows[0] : undefined;
  }

  run(...params: any[]): { changes: number; lastInsertRowid: number } {
    const bound = this.normalizeParams(params);
    this.dbInstance.run(this.sql, bound);
    const res = this.dbInstance.exec('SELECT changes(), last_insert_rowid()');
    const changes = Number(res[0]?.values?.[0]?.[0] || 0);
    const lastInsertRowid = Number(res[0]?.values?.[0]?.[1] || 0);
    saveDatabaseToDisk();
    return { changes, lastInsertRowid };
  }
}

export class DatabaseWrapper {
  prepare(sql: string): PreparedStatement {
    if (!sqlDb) throw new Error('Database not initialized.');
    return new PreparedStatement(sqlDb, sql);
  }

  exec(sql: string): void {
    if (!sqlDb) throw new Error('Database not initialized.');
    sqlDb.exec(sql);
    saveDatabaseToDisk();
  }

  createBackup(label = 'manual'): string {
    saveDatabaseToDisk();
    const ts = new Date().toISOString().replace(/[:.]/g, '-');
    const filename = `ssc_backup_${label}_${ts}.sqlite`;
    fs.copyFileSync(DB_PATH, path.join(BACKUP_DIR, filename));
    return filename;
  }

  listBackups(): Array<{ filename: string; sizeBytes: number; createdAt: string }> {
    if (!fs.existsSync(BACKUP_DIR)) return [];
    return fs
      .readdirSync(BACKUP_DIR)
      .filter((f) => f.endsWith('.sqlite'))
      .map((filename) => {
        const stat = fs.statSync(path.join(BACKUP_DIR, filename));
        return { filename, sizeBytes: stat.size, createdAt: stat.mtime.toISOString() };
      })
      .sort((a, b) => b.createdAt.localeCompare(a.createdAt));
  }

  restoreBackup(filename: string): boolean {
    const source = path.join(BACKUP_DIR, path.basename(filename));
    if (!fs.existsSync(source)) return false;
    fs.copyFileSync(source, DB_PATH);
    return true;
  }
}

export const db = new DatabaseWrapper();

export async function initializeDatabase(): Promise<DatabaseWrapper> {
  if (sqlDb) return db;
  const SQL = await initSqlJs();
  if (fs.existsSync(DB_PATH)) {
    sqlDb = new SQL.Database(fs.readFileSync(DB_PATH));
  } else {
    sqlDb = new SQL.Database();
  }

  sqlDb.exec(`
    CREATE TABLE IF NOT EXISTS student_profile (
      id INTEGER PRIMARY KEY CHECK (id = 1),
      name TEXT NOT NULL DEFAULT 'Naitik Shyam Bobade',
      class_name TEXT NOT NULL DEFAULT 'semiClass10',
      board TEXT NOT NULL DEFAULT 'Maharashtra State Board (SSC)',
      medium TEXT NOT NULL DEFAULT 'Marathi / Semi-English',
      school_name TEXT NOT NULL DEFAULT 'Dr. Radhakrishnan Vidyalaya, Sawalapur',
      school_start_time TEXT NOT NULL DEFAULT '10:30',
      school_end_time TEXT NOT NULL DEFAULT '17:30',
      academic_year TEXT NOT NULL DEFAULT '2026-2027',
      target_percentage REAL NOT NULL DEFAULT 95.0,
      target_marks INTEGER NOT NULL DEFAULT 475,
      exam_date TEXT NOT NULL DEFAULT '2027-03-01T10:30:00',
      daily_study_hours REAL NOT NULL DEFAULT 4.5,
      preferred_study_time TEXT NOT NULL DEFAULT 'Morning & Evening (06:30-09:30, 19:00-22:00)',
      avatar_url TEXT DEFAULT '',
      updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS subjects (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      class_level TEXT NOT NULL DEFAULT 'semiClass10',
      code TEXT NOT NULL UNIQUE,
      name TEXT NOT NULL,
      category TEXT NOT NULL DEFAULT 'Core',
      icon TEXT NOT NULL DEFAULT 'BookOpen',
      color TEXT NOT NULL DEFAULT '#356DF3',
      total_marks INTEGER NOT NULL DEFAULT 100,
      board_paper_marks INTEGER NOT NULL DEFAULT 80,
      internal_marks INTEGER NOT NULL DEFAULT 20,
      display_order INTEGER NOT NULL DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS chapters (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      subject_id INTEGER NOT NULL,
      class_level TEXT NOT NULL DEFAULT 'semiClass10',
      chapter_number INTEGER NOT NULL,
      title TEXT NOT NULL,
      pdf_filename TEXT NOT NULL DEFAULT '',
      weightage_marks INTEGER NOT NULL DEFAULT 6,
      importance TEXT NOT NULL DEFAULT 'High',
      status TEXT NOT NULL DEFAULT 'Not Started',
      completion_percentage INTEGER NOT NULL DEFAULT 0,
      notes_uploaded INTEGER NOT NULL DEFAULT 0,
      exercise_completed INTEGER NOT NULL DEFAULT 0,
      test_completed INTEGER NOT NULL DEFAULT 0,
      revision_count INTEGER NOT NULL DEFAULT 0,
      confidence_level INTEGER NOT NULL DEFAULT 3,
      last_studied_date TEXT,
      next_revision_date TEXT,
      summary_notes TEXT DEFAULT '',
      updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (subject_id) REFERENCES subjects(id)
    );

    CREATE TABLE IF NOT EXISTS syllabus_materials (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      subject_id INTEGER NOT NULL DEFAULT 1,
      chapter_id INTEGER NOT NULL,
      material_type TEXT NOT NULL DEFAULT 'Notes',
      title TEXT NOT NULL,
      file_path TEXT NOT NULL,
      file_name TEXT NOT NULL DEFAULT '',
      file_size INTEGER NOT NULL DEFAULT 0,
      uploaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS daily_missions (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      mission_date TEXT NOT NULL,
      mission_code TEXT NOT NULL,
      subject_id INTEGER NOT NULL,
      subject_name TEXT NOT NULL,
      chapter_id INTEGER,
      chapter_name TEXT NOT NULL,
      topic TEXT NOT NULL,
      task_description TEXT NOT NULL,
      detailed_instructions TEXT NOT NULL,
      learning_objectives TEXT NOT NULL DEFAULT '[]',
      required_questions TEXT NOT NULL DEFAULT '[]',
      question_count INTEGER NOT NULL DEFAULT 10,
      estimated_minutes INTEGER NOT NULL DEFAULT 45,
      actual_minutes_spent INTEGER NOT NULL DEFAULT 0,
      difficulty TEXT NOT NULL DEFAULT 'Medium',
      priority TEXT NOT NULL DEFAULT 'High',
      deadline TEXT NOT NULL,
      proof_type TEXT NOT NULL DEFAULT 'Handwritten Photo Upload',
      status TEXT NOT NULL DEFAULT 'Pending',
      is_recovery INTEGER NOT NULL DEFAULT 0,
      marked_for_review INTEGER NOT NULL DEFAULT 0,
      ai_generated INTEGER NOT NULL DEFAULT 1,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS homework_tasks (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      mission_id INTEGER,
      assigned_date TEXT NOT NULL,
      subject_id INTEGER NOT NULL,
      subject_name TEXT NOT NULL,
      chapter_id INTEGER,
      chapter_name TEXT NOT NULL,
      title TEXT NOT NULL,
      instructions TEXT NOT NULL,
      questions_json TEXT NOT NULL DEFAULT '[]',
      expected_pages INTEGER NOT NULL DEFAULT 2,
      deadline TEXT NOT NULL,
      submission_status TEXT NOT NULL DEFAULT 'Not Submitted',
      verification_status TEXT NOT NULL DEFAULT 'Not Submitted',
      completion_estimate INTEGER NOT NULL DEFAULT 0,
      is_recovery INTEGER NOT NULL DEFAULT 0,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS homework_submissions (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      homework_id INTEGER NOT NULL,
      mission_id INTEGER,
      submitted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      student_notes TEXT DEFAULT '',
      page_count INTEGER NOT NULL DEFAULT 1,
      verification_status TEXT NOT NULL DEFAULT 'AI Verification Pending',
      manual_override_status TEXT,
      xp_awarded INTEGER NOT NULL DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS uploaded_images (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      submission_id INTEGER NOT NULL,
      homework_id INTEGER NOT NULL,
      file_name TEXT NOT NULL,
      relative_path TEXT NOT NULL,
      mime_type TEXT NOT NULL DEFAULT 'image/jpeg',
      file_size INTEGER NOT NULL DEFAULT 0,
      uploaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS ai_verifications (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      submission_id INTEGER NOT NULL,
      homework_id INTEGER NOT NULL,
      verification_status TEXT NOT NULL,
      is_relevant INTEGER NOT NULL DEFAULT 1,
      is_clear_image INTEGER NOT NULL DEFAULT 1,
      completion_percentage INTEGER NOT NULL DEFAULT 0,
      unanswered_questions TEXT NOT NULL DEFAULT '[]',
      identified_mistakes TEXT NOT NULL DEFAULT '[]',
      constructive_feedback TEXT NOT NULL DEFAULT '',
      recommended_corrections TEXT NOT NULL DEFAULT '[]',
      raw_ai_response TEXT DEFAULT '',
      manually_reviewed INTEGER NOT NULL DEFAULT 0,
      verified_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS weekly_examinations (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      exam_type TEXT NOT NULL DEFAULT 'Weekly Examination',
      title TEXT NOT NULL,
      scheduled_date TEXT NOT NULL,
      subjects_json TEXT NOT NULL DEFAULT '[]',
      chapters_json TEXT NOT NULL DEFAULT '[]',
      total_marks INTEGER NOT NULL DEFAULT 40,
      duration_minutes INTEGER NOT NULL DEFAULT 60,
      difficulty TEXT NOT NULL DEFAULT 'Board Standard',
      status TEXT NOT NULL DEFAULT 'Available',
      started_at TEXT,
      submitted_at TEXT,
      instructions TEXT NOT NULL DEFAULT '',
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS examination_questions (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      exam_id INTEGER NOT NULL,
      question_number INTEGER NOT NULL,
      subject_name TEXT NOT NULL,
      chapter_name TEXT NOT NULL,
      question_type TEXT NOT NULL DEFAULT 'MCQ',
      question_text TEXT NOT NULL,
      options_json TEXT NOT NULL DEFAULT '[]',
      correct_answer TEXT NOT NULL,
      marks INTEGER NOT NULL DEFAULT 2,
      explanation TEXT NOT NULL DEFAULT '',
      difficulty TEXT NOT NULL DEFAULT 'Medium'
    );

    CREATE TABLE IF NOT EXISTS student_answers (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      exam_id INTEGER NOT NULL,
      question_id INTEGER NOT NULL,
      student_answer TEXT NOT NULL DEFAULT '',
      marked_for_review INTEGER NOT NULL DEFAULT 0,
      marks_obtained REAL NOT NULL DEFAULT 0,
      is_correct INTEGER NOT NULL DEFAULT 0,
      needs_manual_review INTEGER NOT NULL DEFAULT 0,
      ai_feedback TEXT NOT NULL DEFAULT '',
      updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      UNIQUE(exam_id, question_id)
    );

    CREATE TABLE IF NOT EXISTS test_results (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      exam_id INTEGER NOT NULL UNIQUE,
      total_marks INTEGER NOT NULL,
      obtained_marks REAL NOT NULL,
      percentage REAL NOT NULL,
      correct_count INTEGER NOT NULL DEFAULT 0,
      incorrect_count INTEGER NOT NULL DEFAULT 0,
      unanswered_count INTEGER NOT NULL DEFAULT 0,
      time_taken_minutes INTEGER NOT NULL DEFAULT 0,
      subject_breakdown_json TEXT NOT NULL DEFAULT '[]',
      weak_concepts_json TEXT NOT NULL DEFAULT '[]',
      improvement_plan_json TEXT NOT NULL DEFAULT '[]',
      ai_summary_report TEXT NOT NULL DEFAULT '',
      evaluated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS study_sessions (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      session_date TEXT NOT NULL,
      subject_id INTEGER,
      subject_name TEXT NOT NULL,
      chapter_id INTEGER,
      chapter_name TEXT NOT NULL,
      study_goal TEXT NOT NULL,
      duration_minutes INTEGER NOT NULL DEFAULT 25,
      break_minutes INTEGER NOT NULL DEFAULT 5,
      status TEXT NOT NULL DEFAULT 'Completed',
      session_notes TEXT DEFAULT '',
      started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      ended_at TEXT
    );

    CREATE TABLE IF NOT EXISTS streaks (
      id INTEGER PRIMARY KEY CHECK (id = 1),
      current_streak INTEGER NOT NULL DEFAULT 1,
      longest_streak INTEGER NOT NULL DEFAULT 1,
      total_active_days INTEGER NOT NULL DEFAULT 1,
      last_completed_date TEXT,
      streak_freeze_available INTEGER NOT NULL DEFAULT 1,
      updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS daily_activity (
      activity_date TEXT PRIMARY KEY,
      missions_assigned INTEGER NOT NULL DEFAULT 0,
      missions_completed INTEGER NOT NULL DEFAULT 0,
      homework_verified INTEGER NOT NULL DEFAULT 0,
      study_minutes INTEGER NOT NULL DEFAULT 0,
      xp_earned INTEGER NOT NULL DEFAULT 0,
      streak_maintained INTEGER NOT NULL DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS xp_ledger (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      event_date TEXT NOT NULL,
      source_type TEXT NOT NULL,
      description TEXT NOT NULL,
      xp_amount INTEGER NOT NULL,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS achievements (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      code TEXT NOT NULL UNIQUE,
      title TEXT NOT NULL,
      description TEXT NOT NULL,
      category TEXT NOT NULL,
      icon TEXT NOT NULL,
      xp_reward INTEGER NOT NULL DEFAULT 100,
      condition_text TEXT NOT NULL,
      is_unlocked INTEGER NOT NULL DEFAULT 0,
      unlocked_at TEXT
    );

    CREATE TABLE IF NOT EXISTS notifications (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      category TEXT NOT NULL DEFAULT 'System',
      title TEXT NOT NULL,
      message TEXT NOT NULL,
      action_route TEXT DEFAULT '/dashboard',
      is_read INTEGER NOT NULL DEFAULT 0,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS recovery_missions (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      assigned_date TEXT NOT NULL,
      recovery_level INTEGER NOT NULL DEFAULT 1,
      missed_homework_ids TEXT NOT NULL DEFAULT '[]',
      title TEXT NOT NULL,
      description TEXT NOT NULL,
      quiz_questions_json TEXT NOT NULL DEFAULT '[]',
      quiz_score INTEGER,
      pending_recovery_minutes INTEGER NOT NULL DEFAULT 30,
      recovery_points INTEGER NOT NULL DEFAULT 50,
      completion_percentage INTEGER NOT NULL DEFAULT 0,
      status TEXT NOT NULL DEFAULT 'Pending',
      completed_at TEXT,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS application_settings (
      setting_key TEXT PRIMARY KEY,
      setting_value TEXT NOT NULL,
      updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS study_planner_tasks (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      plan_date TEXT NOT NULL,
      start_time TEXT NOT NULL,
      end_time TEXT NOT NULL,
      subject_name TEXT NOT NULL,
      chapter_name TEXT NOT NULL,
      activity_type TEXT NOT NULL DEFAULT 'Study',
      title TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'Scheduled',
      is_ai_recommended INTEGER NOT NULL DEFAULT 0,
      original_date TEXT,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS question_bank (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      subject_id INTEGER NOT NULL DEFAULT 1,
      subject_name TEXT NOT NULL,
      chapter_id INTEGER,
      chapter_name TEXT NOT NULL,
      question_type TEXT NOT NULL DEFAULT 'Short Answer',
      question_text TEXT NOT NULL,
      options_json TEXT NOT NULL DEFAULT '[]',
      answer_text TEXT NOT NULL,
      explanation TEXT NOT NULL DEFAULT '',
      marks INTEGER NOT NULL DEFAULT 2,
      difficulty TEXT NOT NULL DEFAULT 'Medium',
      is_important INTEGER NOT NULL DEFAULT 0,
      is_bookmarked INTEGER NOT NULL DEFAULT 0,
      is_incorrect_history INTEGER NOT NULL DEFAULT 0,
      practice_count INTEGER NOT NULL DEFAULT 0,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS ai_conversations (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT NOT NULL,
      subject_tag TEXT NOT NULL DEFAULT 'General SSC',
      is_saved INTEGER NOT NULL DEFAULT 0,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS ai_messages (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      conversation_id INTEGER NOT NULL,
      role TEXT NOT NULL,
      content TEXT NOT NULL,
      attachment_path TEXT DEFAULT '',
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS revision_schedule (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      subject_id INTEGER NOT NULL,
      subject_name TEXT NOT NULL,
      chapter_id INTEGER NOT NULL,
      chapter_name TEXT NOT NULL,
      last_studied_date TEXT NOT NULL,
      next_revision_date TEXT NOT NULL,
      importance TEXT NOT NULL DEFAULT 'High',
      confidence_level INTEGER NOT NULL DEFAULT 3,
      key_formulas_json TEXT NOT NULL DEFAULT '[]',
      flashcards_json TEXT NOT NULL DEFAULT '[]',
      status TEXT NOT NULL DEFAULT 'Scheduled',
      completed_at TEXT
    );

    CREATE TABLE IF NOT EXISTS history_logs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      event_date TEXT NOT NULL,
      category TEXT NOT NULL,
      title TEXT NOT NULL,
      details TEXT NOT NULL,
      reference_id INTEGER,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
  `);

  saveDatabaseToDisk();
  return db;
}
"""

# ==============================================================================
# 5. EXACT SYLLABUS SEED (semiClass8, semiClass9, semiClass10)
# ==============================================================================
FILES["backend/src/db/seed.ts"] = r"""import { db, initializeDatabase } from './database';

export interface ChapterSeed {
  title: string;
  pdf: string;
}

export interface SubjectSeed {
  name: string;
  chapters: ChapterSeed[];
}

export const SYLLABUS_BY_CLASS: Record<string, SubjectSeed[]> = {
  semiClass8: [
    {
      name: "1. Marathi",
      chapters: [
        { title: "१. भारत देश महान (गीत)", pdf: "8mar_1.pdf" },
        { title: "२. माझ्या देशावर माझे प्रेम आहे", pdf: "8mar_2.pdf" },
        { title: "३. लाखाच्या...कोटीच्या गप्पा", pdf: "8mar_3.pdf" },
        { title: "४. नव्या युगाचे गाणे (कविता)", pdf: "8mar_4.pdf" },
        { title: "५. सुरांची जादूगिरी", pdf: "8mar_5.pdf" },
        { title: "६. असा रंगारी श्रावण (कविता)", pdf: "8mar_6.pdf" },
        { title: "७. अण्णा भाऊंची भेट", pdf: "8mar_7.pdf" },
        { title: "८. धाडसी कॅप्टन : राधिका मेनन", pdf: "8mar_8.pdf" },
        { title: "९. विद्याप्रशंसा (कविता)", pdf: "8mar_9.pdf" },
        { title: "१०. लिओनार्दो दा विंची (स्थूलवाचन)", pdf: "8mar_sthul_1.pdf" },
        { title: "११. स्वामी विवेकानंदांची भारतयात्रा", pdf: "8mar_11.pdf" },
        { title: "१२. गोधडी (कविता)", pdf: "8mar_12.pdf" },
        { title: "१३. पाड्यावरचा चहा", pdf: "8mar_13.pdf" },
        { title: "१४. फुलपाखरे", pdf: "8mar_14.pdf" },
        { title: "१५. आळाशी (कविता)", pdf: "8mar_15.pdf" },
        { title: "१६. चोच आणि चारा", pdf: "8mar_16.pdf" },
        { title: "१७. अन्नजाल (कविता)", pdf: "8mar_17.pdf" },
        { title: "१८. जलदिंडी", pdf: "8mar_18.pdf" },
        { title: "१९. गे मायभू (कविता)", pdf: "8mar_19.pdf" },
        { title: "२०. शब्दकोश (स्थूलवाचन)", pdf: "8mar_sthul_2.pdf" },
        { title: "२१. संतवाणी (अ) संत तुकाराम (आ) संत सावता माळी", pdf: "8mar_21.pdf" },
      ],
    },
    {
      name: "2. English",
      chapters: [
        { title: "1.1 Be the Best", pdf: "8eng_1.1.pdf" },
        { title: "1.2 Androcles, and the Lion", pdf: "8eng_1.2.pdf" },
        { title: "1.3 Trees are the Kindest Things I Know", pdf: "8eng_1.3.pdf" },
        { title: "1.4 Miss Slippery", pdf: "8eng_1.4.pdf" },
        { title: "2.1 Try Again", pdf: "8eng_2.1.pdf" },
        { title: "2.2 The House builder", pdf: "8eng_2.2.pdf" },
        { title: "2.3 The Little River", pdf: "8eng_2.3.pdf" },
        { title: "2.4 Excuses ! (A Skit)", pdf: "8eng_2.4.pdf" },
        { title: "2.5 A Heroine of the Sea", pdf: "8eng_2.5.pdf" },
        { title: '3.1 "Why?"', pdf: "8eng_3.1.pdf" },
        { title: "3.2 The Song of Songs", pdf: "8eng_3.2.pdf" },
        { title: "3.3 Truth", pdf: "8eng_3.3.pdf" },
        { title: "3.4 The Two Gentlemen of Verona", pdf: "8eng_3.4.pdf" },
        { title: "4.1 The Vet", pdf: "8eng_4.1.pdf" },
        { title: "4.2 P. V. Sindhu - An Icon of Success", pdf: "8eng_4.2.pdf" },
        { title: "4.3 Golden Chain", pdf: "8eng_4.3.pdf" },
        { title: "4.4 The Unsinkable Ship", pdf: "8eng_4.4.pdf" },
        { title: "4.5 Festivals of North East India", pdf: "8eng_4.5.pdf" },
      ],
    },
    {
      name: "3. Hindi",
      chapters: [
        { title: "१. हे मातृभूमि !", pdf: "8hin_1.1.pdf" },
        { title: "२. वारिस कौन ?", pdf: "8hin_1.2.pdf" },
        { title: "३. नाखून क्यों बढ़ते हैं ?", pdf: "8hin_1.3.pdf" },
        { title: "४. गाँव-शहर", pdf: "8hin_1.4.pdf" },
        { title: "५. मधुबन", pdf: "8hin_1.5.pdf" },
        { title: "६. जरा प्यार से बोलना सीख लीजे", pdf: "8hin_1.6.pdf" },
        { title: "७. मेरे रजा साहब", pdf: "8hin_1.7.pdf" },
        { title: "८. पूर्ण विश्राम", pdf: "8hin_1.8.pdf" },
        { title: "९. अनमोल वाणी", pdf: "8hin_1.9.pdf" },
        { title: "१. धरती का आँगन महके", pdf: "8hin_2.1.pdf" },
        { title: "२. दो लघुकथाएँ", pdf: "8hin_2.2.pdf" },
        { title: "३. लकड़हारा और वन", pdf: "8hin_2.3.pdf" },
        { title: "४. सौहार्द-सौमनस्य", pdf: "8hin_2.4.pdf" },
        { title: "५. खेती से आई तब्दीलियाँ", pdf: "8hin_2.5.pdf" },
        { title: "६. अंधायुग", pdf: "8hin_2.6.pdf" },
        { title: "७. स्वराज्य मेरा जन्मसिद्ध अधिकार है", pdf: "8hin_2.7.pdf" },
        { title: "८. मेरा विद्रोह", pdf: "8hin_2.8.pdf" },
        { title: "९. नहीं कुछ इससे बढ़कर", pdf: "8hin_2.9.pdf" },
      ],
    },
    {
      name: "4. Math",
      chapters: [
        { title: "1. Rational and Irrational numbers", pdf: "8math_1.pdf" },
        { title: "2. Parallel lines and transversals", pdf: "8math_2.pdf" },
        { title: "3. Indices and Cube root", pdf: "8math_3.pdf" },
        { title: "4. Altitudes and Medians of a triangle", pdf: "8math_4.pdf" },
        { title: "5. Expansion formulae", pdf: "8math_5.pdf" },
        { title: "6. Factorisation of Algebraic expressions", pdf: "8math_6.pdf" },
        { title: "7. Variation", pdf: "8math_7.pdf" },
        { title: "8. Quadrilateral : Constructions and Types", pdf: "8math_8.pdf" },
        { title: "9. Discount and Commission", pdf: "8math_9.pdf" },
        { title: "10. Division of Polynomials", pdf: "8math_10.pdf" },
        { title: "11. Statistics", pdf: "8math_11.pdf" },
        { title: "12. Equations in one variable", pdf: "8math_12.pdf" },
        { title: "13. Congruence of triangles", pdf: "8math_13.pdf" },
        { title: "14. Compound interest", pdf: "8math_14.pdf" },
        { title: "15. Area", pdf: "8math_15.pdf" },
        { title: "16. Surface area and Volume", pdf: "8math_16.pdf" },
        { title: "17. Circle : Chord and Arc", pdf: "8math_17.pdf" },
      ],
    },
    {
      name: "5. Science",
      chapters: [
        { title: "1. Living World and Classification of Microbes", pdf: "8sci_1.pdf" },
        { title: "2. Health and Diseases", pdf: "8sci_2.pdf" },
        { title: "3. Force and Pressure", pdf: "8sci_3.pdf" },
        { title: "4. Current Electricity and Magnetism", pdf: "8sci_4.pdf" },
        { title: "5. Inside the Atom", pdf: "8sci_5.pdf" },
        { title: "6. Composition of Matter", pdf: "8sci_6.pdf" },
        { title: "7. Metals and Nonmetals", pdf: "8sci_7.pdf" },
        { title: "8. Pollution", pdf: "8sci_8.pdf" },
        { title: "9. Disaster Management", pdf: "8sci_9.pdf" },
        { title: "10. Cell and Cell Organelles", pdf: "8sci_10.pdf" },
        { title: "11. Human Body and Organ System", pdf: "8sci_11.pdf" },
        { title: "12. Introduction to Acid and Base", pdf: "8sci_12.pdf" },
        { title: "13. Chemical Change and Chemical Bond", pdf: "8sci_13.pdf" },
        { title: "14. Measurement and Effects of Heat", pdf: "8sci_14.pdf" },
        { title: "15. Sound", pdf: "8sci_15.pdf" },
        { title: "16. Reflection of Light", pdf: "8sci_16.pdf" },
        { title: "17. Man made Materials", pdf: "8sci_17.pdf" },
        { title: "18. Ecosystems", pdf: "8sci_18.pdf" },
        { title: "19. Life Cycle of Stars", pdf: "8sci_19.pdf" },
      ],
    },
    {
      name: "6. Itihas",
      chapters: [
        { title: "१. इतिहासाची साधने", pdf: "8h_1.pdf" },
        { title: "२. युरोप आणि भारत", pdf: "8h_2.pdf" },
        { title: "३. ब्रिटिश सत्तेचे परिणाम", pdf: "8h_3.pdf" },
        { title: "४. १८५७ चा स्वातंत्र्यलढा", pdf: "8h_4.pdf" },
        { title: "५. सामाजिक व धार्मिक प्रबोधन", pdf: "8h_5.pdf" },
        { title: "६. स्वातंत्र्य चळवळीच्या युगास प्रारंभ", pdf: "8h_6.pdf" },
        { title: "७. असहकार चळवळ", pdf: "8h_7.pdf" },
        { title: "८. सविनय कायदेभंग चळवळ", pdf: "8h_8.pdf" },
        { title: "९. स्वातंत्र्यलढ्याचे अंतिम पर्व", pdf: "8h_9.pdf" },
        { title: "१०. सशस्त्र क्रांतिकारी चळवळ", pdf: "8h_10.pdf" },
        { title: "११. समतेचा लढा", pdf: "8h_11.pdf" },
        { title: "१२. स्वातंत्र्यप्राप्ती", pdf: "8h_12.pdf" },
        { title: "१३. स्वातंत्र्यलढ्याची परिपूर्ती", pdf: "8h_13.pdf" },
        { title: "१४. महाराष्ट्र राज्याची निर्मिती", pdf: "8h_14.pdf" },
      ],
    },
    {
      name: "7. Bhugol",
      chapters: [
        { title: "१. स्थानिक वेळ व प्रमाण वेळ", pdf: "8bhu_1.pdf" },
        { title: "२. पृथ्वीचे अंतरंग", pdf: "8bhu_2.pdf" },
        { title: "३. आर्द्रता व ढग", pdf: "8bhu_3.pdf" },
        { title: "४. सागरतळरचना", pdf: "8bhu_4.pdf" },
        { title: "५. सागरी प्रवाह", pdf: "8bhu_5.pdf" },
        { title: "६. भूमी उपयोजन", pdf: "8bhu_6.pdf" },
        { title: "७. लोकसंख्या", pdf: "8bhu_7.pdf" },
        { title: "८. उद्योग", pdf: "8bhu_8.pdf" },
        { title: "९. नकाशाप्रमाण", pdf: "8bhu_9.pdf" },
        { title: "१०. क्षेत्रभेट", pdf: "8bhu_10.pdf" },
      ],
    },
    {
      name: "8. Nagarikshastra",
      chapters: [
        { title: "१. संसदीय शासन पद्धतीची ओळख", pdf: "8nag_1.pdf" },
        { title: "२. भारताची संसद", pdf: "8nag_2.pdf" },
        { title: "३. केंद्रीय कार्यकारी मंडळ", pdf: "8nag_3.pdf" },
        { title: "४. भारतातील न्यायव्यवस्था", pdf: "8nag_4.pdf" },
        { title: "५. राज्यशासन", pdf: "8nag_5.pdf" },
        { title: "६. नोकरशाही", pdf: "8nag_6.pdf" },
      ],
    },
  ],

  semiClass9: [
    {
      name: "1. Marathi",
      chapters: [
        { title: "१. वंद्य 'वन्दे मातरम्' (गीत)", pdf: "9mar_1.pdf" },
        { title: "२. संतवाणी (अ) जैसा वृक्ष नेणे- संत नामदेव (आ) धरीला पंढरीचा चोर-संत जनाबाई", pdf: "9mar_2.pdf" },
        { title: "३. कीर्ती कठीयाचा दृष्टान्त", pdf: "9mar_3.pdf" },
        { title: "४. नात्यांची घट्ट वीण", pdf: "9mar_4.pdf" },
        { title: "५. एक होती समई", pdf: "9mar_5.pdf" },
        { title: "हास्यचित्रांतली मुलं (स्थूलवाचन)", pdf: "9mar_sthul_1.pdf" },
        { title: "६. या झोपडीत माझ्या (कविता)", pdf: "9mar_6.pdf" },
        { title: "७. दुपार", pdf: "9mar_7.pdf" },
        { title: "८. अभियंत्यांचे दैवत-डॉ. विश्वेश्वरय्या", pdf: "9mar_8.pdf" },
        { title: "९. मी वाचवतोय (कविता)", pdf: "9mar_9.pdf" },
        { title: "१०. यंत्रांनी केलं बंड", pdf: "9mar_10.pdf" },
        { title: "इंग्लंडचा हिवाळा (स्थूलवाचन)", pdf: "9mar_sthul_2.pdf" },
        { title: "११. मातीची सावली", pdf: "9mar_11.pdf" },
        { title: "१२. महाराष्ट्रावरूनी टाक ओवाळून काया (पोवाडा)", pdf: "9mar_12.pdf" },
        { title: "१३. थोडं 'आ' भारनियमन करूया", pdf: "9mar_13.pdf" },
        { title: "१४. आदर्शवादी मुळगावकर", pdf: "9mar_14.pdf" },
        { title: "१५. निरोप (कविता)", pdf: "9mar_15.pdf" },
        { title: "'बिग ५' च्या सहवासात (स्थूलवाचन)", pdf: "9mar_sthul_3.pdf" },
        { title: "१६. वनवासी (कविता)", pdf: "9mar_16.pdf" },
        { title: "१७. ऑलिंपिक वर्तुळांचा गोफ", pdf: "9mar_17.pdf" },
        { title: "१८. हसरे दुःख", pdf: "9mar_18.pdf" },
        { title: "१९. प्रीतम", pdf: "9mar_19.pdf" },
        { title: "२०. आपुले जगणे...आपुली ओळख!(कविता)", pdf: "9mar_20.pdf" },
        { title: "विश्वकोश (स्थूलवाचन)", pdf: "9mar_sthul_4.pdf" },
      ],
    },
    {
      name: "2. English",
      chapters: [
        { title: "1.1 Walk a little slower ...", pdf: "9eng_1.1.pdf" },
        { title: "1.2 The Fun they Had", pdf: "9eng_1.2.pdf" },
        { title: "1.3 'Hope' is the thing with feathers -", pdf: "9eng_1.3.pdf" },
        { title: "1.4 The Story of Tea", pdf: "9eng_1.4.pdf" },
        { title: "1.5 The Necklace", pdf: "9eng_1.5.pdf" },
        { title: "2.1 Comparisons", pdf: "9eng_2.1.pdf" },
        { title: "2.2 Helen Keller and Anne Sullivan", pdf: "9eng_2.2.pdf" },
        { title: "2.3 Mark Twain", pdf: "9eng_2.3.pdf" },
        { title: "2.4 Please Listen!", pdf: "9eng_2.4.pdf" },
        { title: "2.5 A Play", pdf: "9eng_2.5.pdf" },
        { title: "3.1 Coromandel Fishers", pdf: "9eng_3.1.pdf" },
        { title: "3.2 The Fall of Troy", pdf: "9eng_3.2.pdf" },
        { title: "3.3 To a Butterfly", pdf: "9eng_3.3.pdf" },
        { title: "3.4 Think Before You Speak!", pdf: "9eng_3.4.pdf" },
        { title: "3.5 Great Scientists", pdf: "9eng_3.5.pdf" },
        { title: "4.1 What is Success?", pdf: "9eng_4.1.pdf" },
        { title: "4.2 Reading Works of Art", pdf: "9eng_4.2.pdf" },
        { title: "4.3 Silver", pdf: "9eng_4.3.pdf" },
        { title: "4.4 The Tempest", pdf: "9eng_4.4.pdf" },
        { title: "4.5 The Last Lesson", pdf: "9eng_4.5.pdf" },
      ],
    },
    {
      name: "3. Hindi",
      chapters: [
        { title: "१. चाँदनी रात", pdf: "9hin_1.1.pdf" },
        { title: "२. बिल्ली का बिलुंगड़ा", pdf: "9hin_1.2.pdf" },
        { title: "३. कबीर (पूरक पठन)", pdf: "9hin_1.3.pdf" },
        { title: "४. किताबें", pdf: "9hin_1.4.pdf" },
        { title: "५. जूलिया", pdf: "9hin_1.5.pdf" },
        { title: "६. ऐ सखि ! (पूरक पठन)", pdf: "9hin_1.6.pdf" },
        { title: "७. डॉक्टर का अपहरण", pdf: "9hin_1.7.pdf" },
        { title: "८. वीरभूमि पर कुछ दिन", pdf: "9hin_1.8.pdf" },
        { title: "९. वरदान माँगूँगा नहीं", pdf: "9hin_1.9.pdf" },
        { title: "१०. रात का चौकीदार (पूरक पठन)", pdf: "9hin_1.10.pdf" },
        { title: "११. निर्माणों के पावन युग में", pdf: "9hin_1.11.pdf" },
        { title: "१. कह कविराय", pdf: "9hin_2.1.pdf" },
        { title: "२. जंगल (पूरक पठन)", pdf: "9hin_2.2.pdf" },
        { title: "३. इनाम", pdf: "9hin_2.3.pdf" },
        { title: "४. सिंधु का जल", pdf: "9hin_2.4.pdf" },
        { title: "५. अतीत के पत्र", pdf: "9hin_2.5.pdf" },
        { title: "६. निसर्ग वैभव (पूरक पठन)", pdf: "9hin_2.6.pdf" },
        { title: "७. शिष्टाचार", pdf: "9hin_2.7.pdf" },
        { title: "८. उड़ान", pdf: "9hin_2.8.pdf" },
        { title: "९. मेरे पिता जी (पूरक पठन)", pdf: "9hin_2.9.pdf" },
        { title: "१०. अपराजेय", pdf: "9hin_2.10.pdf" },
        { title: "११. स्वतंत्रता गान", pdf: "9hin_2.11.pdf" },
      ],
    },
    {
      name: "4. Math Part-1",
      chapters: [
        { title: "1. Sets", pdf: "9alg_1.pdf" },
        { title: "2. Real Numbers", pdf: "9alg_2.pdf" },
        { title: "3. Polynomials", pdf: "9alg_3.pdf" },
        { title: "4. Ratio and Proportion", pdf: "9alg_4.pdf" },
        { title: "5. Linear Equations in Two Variables", pdf: "9alg_5.pdf" },
        { title: "6. Financial Planning", pdf: "9alg_6.pdf" },
        { title: "7. Statistics", pdf: "9alg_7.pdf" },
      ],
    },
    {
      name: "5. Math Part-2",
      chapters: [
        { title: "1. Basic Concepts in Geometry", pdf: "9geo_1.pdf" },
        { title: "2. Parallel Lines", pdf: "9geo_2.pdf" },
        { title: "3. Triangles", pdf: "9geo_3.pdf" },
        { title: "4. Constructions of Triangles", pdf: "9geo_4.pdf" },
        { title: "5. Quadrilaterals", pdf: "9geo_5.pdf" },
        { title: "6. Circle", pdf: "9geo_6.pdf" },
        { title: "7. Co-ordinate Geometry", pdf: "9geo_7.pdf" },
        { title: "8. Trigonometry", pdf: "9geo_8.pdf" },
        { title: "9. Surface Area and Volume", pdf: "9geo_9.pdf" },
      ],
    },
    {
      name: "6. Science",
      chapters: [
        { title: "1. Laws of Motion", pdf: "9sci_1.pdf" },
        { title: "2. Work and Energy", pdf: "9sci_2.pdf" },
        { title: "3. Current Electricity", pdf: "9sci_3.pdf" },
        { title: "4. Measurement of Matter", pdf: "9sci_4.pdf" },
        { title: "5. Acids, Bases and Salts", pdf: "9sci_5.pdf" },
        { title: "6. Classification of Plants", pdf: "9sci_6.pdf" },
        { title: "7. Energy Flow in an Ecosystem", pdf: "9sci_7.pdf" },
        { title: "8. Useful and Harmful Microbes", pdf: "9sci_8.pdf" },
        { title: "9. Environmental Management", pdf: "9sci_9.pdf" },
        { title: "10. Information Communication Technology (ICT)", pdf: "9sci_10.pdf" },
        { title: "11. Reflection of Light", pdf: "9sci_11.pdf" },
        { title: "12. Study of Sound", pdf: "9sci_12.pdf" },
        { title: "13. Carbon : An important element", pdf: "9sci_13.pdf" },
        { title: "14. Substances in Common Use", pdf: "9sci_14.pdf" },
        { title: "15. Life Processes in Living Organisms", pdf: "9sci_15.pdf" },
        { title: "16. Heredity and Variation", pdf: "9sci_16.pdf" },
        { title: "17. Introduction to Biotechnology", pdf: "9sci_17.pdf" },
        { title: "18. Observing Space : Telescopes", pdf: "9sci_18.pdf" },
      ],
    },
    {
      name: "7. Itihas",
      chapters: [
        { title: "१. इतिहासाची साधने", pdf: "9h_1.pdf" },
        { title: "२. भारत : १९६० नंतरच्या घडामोडी", pdf: "9h_2.pdf" },
        { title: "३. भारतापुढील अंतर्गत आव्हाने", pdf: "9h_3.pdf" },
        { title: "४. आर्थिक विकास", pdf: "9h_4.pdf" },
        { title: "५. शैक्षणिक वाटचाल", pdf: "9h_5.pdf" },
        { title: "६. महिला व अन्य दुर्बल घटकांचे सक्षमीकरण", pdf: "9h_6.pdf" },
        { title: "७. विज्ञान व तंत्रज्ञान", pdf: "9h_7.pdf" },
        { title: "८. उद्योग व व्यापार", pdf: "9h_8.pdf" },
        { title: "९. बदलते जीवन : भाग १", pdf: "9h_9.pdf" },
        { title: "१०. बदलते जीवन : भाग २", pdf: "9h_10.pdf" },
      ],
    },
    {
      name: "8. Bhugol",
      chapters: [
        { title: "१. वितरणाचे नकाशे", pdf: "9bhu_1.pdf" },
        { title: "२. अंतर्गत हालचाली", pdf: "9bhu_2.pdf" },
        { title: "३. बाह्यप्रक्रिया भाग-१", pdf: "9bhu_3.pdf" },
        { title: "४. बाह्यप्रक्रिया भाग-२", pdf: "9bhu_4.pdf" },
        { title: "५. वृष्टी", pdf: "9bhu_5.pdf" },
        { title: "६. सागरजलाचे गुणधर्म", pdf: "9bhu_6.pdf" },
        { title: "७. आंतरराष्ट्रीय वाररेषा", pdf: "9bhu_7.pdf" },
        { title: "८. अर्थशास्त्राशी परिचय", pdf: "9bhu_8.pdf" },
        { title: "९. व्यापार", pdf: "9bhu_9.pdf" },
        { title: "१०. नागरीकरण", pdf: "9bhu_10.pdf" },
        { title: "११. वाहतूक व संदेशवहन", pdf: "9bhu_11.pdf" },
        { title: "१२. पर्यटन", pdf: "9bhu_12.pdf" },
      ],
    },
    {
      name: "9. Rajyashastra",
      chapters: [
        { title: "१. महायुद्धोत्तर राजकीय घडामोडी", pdf: "9raj_1.pdf" },
        { title: "२. भारताच्या परराष्ट्र धोरणाची वाटचाल", pdf: "9raj_2.pdf" },
        { title: "३. भारताची सुरक्षा व्यवस्था", pdf: "9raj_3.pdf" },
        { title: "४. संयुक्त राष्ट्रे", pdf: "9raj_4.pdf" },
        { title: "५. भारत व अन्य देश", pdf: "9raj_5.pdf" },
        { title: "६. आंतरराष्ट्रीय समस्या", pdf: "9raj_6.pdf" },
      ],
    },
  ],

  semiClass10: [
    {
      name: "1. Marathi",
      chapters: [
        { title: "१. जय जय हे भारत देशा (गीत)", pdf: "10mar_1.pdf" },
        { title: "२. बोलतो मराठी...", pdf: "10mar_2.pdf" },
        { title: "३. आजी : कुटुंबाचं आगळ", pdf: "10mar_3.pdf" },
        { title: "४. उत्तमलक्षण (संतकाव्य)", pdf: "10mar_4.pdf" },
        { title: "५. वसंतहृदय चैत्र", pdf: "10mar_5.pdf" },
        { title: "बालसाहित्यिका : गिरिजा कीर (स्थूलवाचन)", pdf: "10mar_sthul_1.pdf" },
        { title: "६. वस्तू (कविता)", pdf: "10mar_6.pdf" },
        { title: "७. गवताचे पाते", pdf: "10mar_7.pdf" },
        { title: "८. वाट पाहताना", pdf: "10mar_8.pdf" },
        { title: "९. आश्वासक चित्र (कविता)", pdf: "10mar_9.pdf" },
        { title: "१०. आप्पांचे पत्र", pdf: "10mar_10.pdf" },
        { title: "मनक्या पेरेन लागा (स्थूलवाचन)", pdf: "10mar_sthul_2.pdf" },
        { title: "११. गोष्ट अरुणिमाची", pdf: "10mar_11.pdf" },
        { title: "१२. भरतवाक्य (कविता)", pdf: "10mar_12.pdf" },
        { title: "१३. कर्ते सुधारक कर्वे", pdf: "10mar_13.pdf" },
        { title: "१४. काळे केस", pdf: "10mar_14.pdf" },
        { title: "१५. खोद आणखी थोडेसे (कविता)", pdf: "10mar_15.pdf" },
        { title: "वीरांगना (स्थूलवाचन)", pdf: "10mar_sthul_3.pdf" },
        { title: "१६. आकाशी झेप घे रे (कविता)", pdf: "10mar_16.pdf" },
        { title: "१७. सोनाली", pdf: "10mar_17.pdf" },
        { title: "१८. निर्णय", pdf: "10mar_18.pdf" },
        { title: "१९. तू झालास मूक समाजाचा नायक (कविता)", pdf: "10mar_19.pdf" },
        { title: "२०. सर्व विश्वचि व्हावे सुखी", pdf: "10mar_20.pdf" },
        { title: "व्युत्पत्ती कोश (स्थूलवाचन)", pdf: "10mar_sthul_4.pdf" },
      ],
    },
    {
      name: "2. English",
      chapters: [
        { title: "1.1 A Teenager's Prayer", pdf: "10eng_1.1.pdf" },
        { title: "1.2 An Encounter of a Special Kind", pdf: "10eng_1.2.pdf" },
        { title: "1.3 Basketful of Moonlight", pdf: "10eng_1.3.pdf" },
        { title: "1.4 Be SMART...!", pdf: "10eng_1.4.pdf" },
        { title: "1.5 His First Flight", pdf: "10eng_1.5.pdf" },
        { title: "2.1 You Start Dying Slowly ...", pdf: "10eng_2.1.pdf" },
        { title: "2.2 The Boy who Broke The Bank", pdf: "10eng_2.2.pdf" },
        { title: "2.3 The Twins", pdf: "10eng_2.3.pdf" },
        { title: "2.4 An Epitome of Courage", pdf: "10eng_2.4.pdf" },
        { title: "2.5 Book Review - Swami and Friends", pdf: "10eng_2.5.pdf" },
        { title: "2.6 World Heritage", pdf: "10eng_2.6.pdf" },
        { title: "3.1 If ...", pdf: "10eng_3.1.pdf" },
        { title: "3.2 A Lesson in Life from a Beggar", pdf: "10eng_3.2.pdf" },
        { title: "3.3 Stopping by Woods on a Snowy Evening", pdf: "10eng_3.3.pdf" },
        { title: "3.4 Let's March!", pdf: "10eng_3.4.pdf" },
        { title: "3.5 The Alchemy of Nature", pdf: "10eng_3.5.pdf" },
        { title: "4.1 The World is Mine", pdf: "10eng_4.1.pdf" },
        { title: "4.2 Bholi", pdf: "10eng_4.2.pdf" },
        { title: "4.3 O Captain! My Captain!", pdf: "10eng_4.3.pdf" },
        { title: "4.4 Unbeatable Super Mom - Mary Kom", pdf: "10eng_4.4.pdf" },
        { title: "4.5 Joan of Arc", pdf: "10eng_4.5.pdf" },
        { title: "4.6 A Brave Heart Dedicated to Science and Humanity", pdf: "10eng_4.6.pdf" },
      ],
    },
    {
      name: "3. Hindi",
      chapters: [
        { title: "१. भारत महिमा", pdf: "10hin_1.1.pdf" },
        { title: "२. लक्ष्मी", pdf: "10hin_1.2.pdf" },
        { title: "३. वाह रे ! हमदर्द", pdf: "10hin_1.3.pdf" },
        { title: "४. मन (पूरक पठन)", pdf: "10hin_1.4.pdf" },
        { title: "५. गोवा : जैसा मैंने देखा", pdf: "10hin_1.5.pdf" },
        { title: "६. गिरिधर नागर", pdf: "10hin_1.6.pdf" },
        { title: "७. खुला आकाश (पूरक पठन)", pdf: "10hin_1.7.pdf" },
        { title: "८. गजल", pdf: "10hin_1.8.pdf" },
        { title: "९. रीढ़ की हड्डी", pdf: "10hin_1.9.pdf" },
        { title: "१०. ठेस (पूरक पठन)", pdf: "10hin_1.10.pdf" },
        { title: "११. कृषक का गान", pdf: "10hin_1.11.pdf" },
        { title: "१. बरषहिं जलद", pdf: "10hin_2.1.pdf" },
        { title: "२. दो लघुकथाएँ (पूरक पठन)", pdf: "10hin_2.2.pdf" },
        { title: "३. श्रम साधना", pdf: "10hin_2.3.pdf" },
        { title: "४. छापा", pdf: "10hin_2.4.pdf" },
        { title: "५. ईमानदारी की प्रतिमूर्ति", pdf: "10hin_2.5.pdf" },
        { title: "६. हम इस धरती की संतति हैं (पूरक पठन)", pdf: "10hin_2.6.pdf" },
        { title: "७. महिला आश्रम", pdf: "10hin_2.7.pdf" },
        { title: "८. अपनी गंध नहीं बेचूँगा", pdf: "10hin_2.8.pdf" },
        { title: "९. जब तक जिंदा रहूँ, लिखता रहूँ", pdf: "10hin_2.9.pdf" },
        { title: "१०. बूढ़ी काकी (पूरक पठन)", pdf: "10hin_2.10.pdf" },
        { title: "११. समता की ओर", pdf: "10hin_2.11.pdf" },
      ],
    },
    {
      name: "4. Math Part-1",
      chapters: [
        { title: "1. Linear Equations in Two Variables", pdf: "10alg_1.pdf" },
        { title: "2. Quadratic Equations", pdf: "10alg_2.pdf" },
        { title: "3. Arithmetic Progression", pdf: "10alg_3.pdf" },
        { title: "4. Financial Planning", pdf: "10alg_4.pdf" },
        { title: "5. Probability", pdf: "10alg_5.pdf" },
        { title: "6. Statistics", pdf: "10alg_6.pdf" },
      ],
    },
    {
      name: "5. Math Part-2",
      chapters: [
        { title: "1. Similarity", pdf: "10geo_1.pdf" },
        { title: "2. Pythagoras Theorem", pdf: "10geo_2.pdf" },
        { title: "3. Circle", pdf: "10geo_3.pdf" },
        { title: "4. Geometric Constructions", pdf: "10geo_4.pdf" },
        { title: "5. Co-ordinate Geometry", pdf: "10geo_5.pdf" },
        { title: "6. Trigonometry", pdf: "10geo_6.pdf" },
        { title: "7. Mensuration", pdf: "10geo_7.pdf" },
      ],
    },
    {
      name: "6. Science Part-1",
      chapters: [
        { title: "1. Gravitation", pdf: "10s1_1.pdf" },
        { title: "2. Periodic Classification of Element", pdf: "10s1_2.pdf" },
        { title: "3. Chemical reactions and equations", pdf: "10s1_3.pdf" },
        { title: "4. Effects of electric current", pdf: "10s1_4.pdf" },
        { title: "5. Heat", pdf: "10s1_5.pdf" },
        { title: "6. Refraction of light", pdf: "10s1_6.pdf" },
        { title: "7. Lenses", pdf: "10s1_7.pdf" },
        { title: "8. Metallurgy", pdf: "10s1_8.pdf" },
        { title: "9. Carbon compounds", pdf: "10s1_9.pdf" },
        { title: "10. Space Missions", pdf: "10s1_10.pdf" },
      ],
    },
    {
      name: "7. Science Part-2",
      chapters: [
        { title: "1. Heredity and Evolution", pdf: "10s2_1.pdf" },
        { title: "2. Life Processes in Living Organisms Part -1", pdf: "10s2_2.pdf" },
        { title: "3. Life Processes in Living Organisms Part - 2", pdf: "10s2_3.pdf" },
        { title: "4. Environmental management", pdf: "10s2_4.pdf" },
        { title: "5. Towards Green Energy", pdf: "10s2_5.pdf" },
        { title: "6. Animal Classification", pdf: "10s2_6.pdf" },
        { title: "7. Introduction to Microbiology", pdf: "10s2_7.pdf" },
        { title: "8. Cell Biology and Biotechnology", pdf: "10s2_8.pdf" },
        { title: "9. Social health", pdf: "10s2_9.pdf" },
        { title: "10. Disaster Management", pdf: "10s2_10.pdf" },
      ],
    },
    {
      name: "8. Itihas",
      chapters: [
        { title: "१. इतिहासलेखन : पाश्चात्त्य परंपरा", pdf: "10h_1.pdf" },
        { title: "२. इतिहासलेखन : भारतीय परंपरा", pdf: "10h_2.pdf" },
        { title: "३. उपयोजित इतिहास", pdf: "10h_3.pdf" },
        { title: "४. भारतीय कलांचा इतिहास", pdf: "10h_4.pdf" },
        { title: "५. प्रसारमाध्यमे आणि इतिहास", pdf: "10h_5.pdf" },
        { title: "६. मनोरंजनाची माध्यमे आणि इतिहास", pdf: "10h_6.pdf" },
        { title: "७. खेळ आणि इतिहास", pdf: "10h_7.pdf" },
        { title: "८. पर्यटन आणि इतिहास", pdf: "10h_8.pdf" },
        { title: "९. ऐतिहासिक ठेव्यांचे जतन", pdf: "10h_9.pdf" },
      ],
    },
    {
      name: "9. Bhugol",
      chapters: [
        { title: "१. क्षेत्रभेट", pdf: "10bhu_1.pdf" },
        { title: "२. स्थान-विस्तार", pdf: "10bhu_2.pdf" },
        { title: "३. प्राकृतिक रचना व जलप्रणाली", pdf: "10bhu_3.pdf" },
        { title: "४. हवामान", pdf: "10bhu_4.pdf" },
        { title: "५. नैसर्गिक वनस्पती व प्राणी", pdf: "10bhu_5.pdf" },
        { title: "६. लोकसंख्या", pdf: "10bhu_6.pdf" },
        { title: "७. मानवी वस्ती", pdf: "10bhu_7.pdf" },
        { title: "८. अर्थव्यवस्था आणि व्यवसाय", pdf: "10bhu_8.pdf" },
        { title: "९. पर्यटन, वाहतूक आणि संदेशवहन", pdf: "10bhu_9.pdf" },
      ],
    },
    {
      name: "10. Rajyashastra",
      chapters: [
        { title: "१. संविधानाची वाटचाल", pdf: "10raj_1.pdf" },
        { title: "२. निवडणूक प्रक्रिया", pdf: "10raj_2.pdf" },
        { title: "३. राजकीय पक्ष", pdf: "10raj_3.pdf" },
        { title: "४. सामाजिक व राजकीय चळवळी", pdf: "10raj_4.pdf" },
        { title: "५. भारतीय लोकशाहीसमोरील आव्हाने", pdf: "10raj_5.pdf" },
      ],
    },
  ],
};

const PALETTE = ['#356DF3', '#5A8CFF', '#16A477', '#6366F1', '#8B5CF6', '#10B981', '#E9A23B', '#EC4899', '#0EA5E9', '#F97316'];

export async function seedDatabase(): Promise<void> {
  await initializeDatabase();

  const existingProfile = db.prepare('SELECT id FROM student_profile WHERE id = 1').get();
  if (!existingProfile) {
    db.prepare(`
      INSERT INTO student_profile (
        id, name, class_name, board, medium, school_name,
        school_start_time, school_end_time, academic_year,
        target_percentage, target_marks, exam_date, daily_study_hours
      ) VALUES (1, ?, 'semiClass10', 'Maharashtra State Board (SSC)', 'Marathi / Semi-English',
        'Dr. Radhakrishnan Vidyalaya, Sawalapur', '10:30', '17:30', '2026-2027',
        95.0, 475, ?, 4.5)
    `).run(process.env.STUDENT_NAME || 'Naitik Shyam Bobade', process.env.BOARD_EXAM_DATE || '2027-03-01T10:30:00');
  }

  const existingStreak = db.prepare('SELECT id FROM streaks WHERE id = 1').get();
  if (!existingStreak) {
    const today = new Date().toISOString().split('T')[0];
    db.prepare('INSERT INTO streaks (id, current_streak, longest_streak, total_active_days, last_completed_date) VALUES (1, 1, 1, 1, ?)').run(today);
  }

  const subjectCount = db.prepare('SELECT COUNT(*) as c FROM subjects').get() as { c: number };
  if (!subjectCount || subjectCount.c === 0) {
    for (const [classLevel, subjects] of Object.entries(SYLLABUS_BY_CLASS)) {
      subjects.forEach((subj, sIdx) => {
        const code = `${classLevel}_${sIdx + 1}`;
        const color = PALETTE[sIdx % PALETTE.length];
        const res = db.prepare(`
          INSERT INTO subjects (class_level, code, name, category, icon, color, total_marks, board_paper_marks, internal_marks, display_order)
          VALUES (?, ?, ?, 'SSC', 'BookOpen', ?, 100, 80, 20, ?)
        `).run(classLevel, code, subj.name, color, sIdx + 1);

        const subjectId = res.lastInsertRowid;
        subj.chapters.forEach((ch, cIdx) => {
          const isFirst = classLevel === 'semiClass10' && cIdx === 0;
          const isSecond = classLevel === 'semiClass10' && cIdx === 1;
          const status = isFirst ? 'Fully Completed' : isSecond ? 'Learning' : 'Not Started';
          const pct = isFirst ? 100 : isSecond ? 40 : 0;
          const today = new Date().toISOString().split('T')[0];
          const nextRev = new Date(Date.now() + (cIdx + 1) * 86400000 * 2).toISOString().split('T')[0];

          const chInsert = db.prepare(`
            INSERT INTO chapters (
              subject_id, class_level, chapter_number, title, pdf_filename,
              status, completion_percentage, confidence_level, last_studied_date, next_revision_date, summary_notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
          `).run(
            subjectId,
            classLevel,
            cIdx + 1,
            ch.title,
            ch.pdf,
            status,
            pct,
            isFirst ? 4 : 3,
            isFirst || isSecond ? today : null,
            nextRev,
            `Official Textbook PDF: ${ch.pdf} | ${subj.name} — ${ch.title}`
          );

          if (classLevel === 'semiClass10' && cIdx < 2) {
            db.prepare(`
              INSERT INTO revision_schedule (
                subject_id, subject_name, chapter_id, chapter_name,
                last_studied_date, next_revision_date, importance, confidence_level,
                key_formulas_json, flashcards_json, status
              ) VALUES (?, ?, ?, ?, ?, ?, 'High', ?, ?, ?, 'Scheduled')
            `).run(
              subjectId,
              subj.name,
              chInsert.lastInsertRowid,
              ch.title,
              today,
              nextRev,
              isFirst ? 4 : 3,
              JSON.stringify([`Chapter PDF: ${ch.pdf}`, `Core Topic: ${ch.title}`]),
              JSON.stringify([{ front: ch.title, back: `Refer to ${ch.pdf} (${subj.name})` }])
            );
          }
        });
      });
    }
  }

  const achCount = db.prepare('SELECT COUNT(*) as c FROM achievements').get() as { c: number };
  if (!achCount || achCount.c === 0) {
    const badges = [
      ['FIRST_MISSION', 'First Mission Completed', 'Complete your first AI Daily Mission.', 'Missions', 'Rocket', 100, 'Complete 1 Daily Mission'],
      ['STREAK_3', '3-Day Streak', 'Maintain a 3-day consecutive study streak.', 'Consistency', 'Flame', 150, 'Reach a 3-Day Streak'],
      ['STREAK_7', '7-Day Consistency', 'Maintain a 7-day study streak.', 'Consistency', 'Zap', 300, 'Reach a 7-Day Streak'],
      ['PERFECT_HW_WEEK', 'Perfect Homework Week', 'Verify 7 handwritten homework submissions.', 'Homework', 'CheckCircle2', 400, 'Verify 7 Homework Submissions'],
      ['MATH_MASTER', 'Mathematics Master', 'Complete 50% of 4. Math Part-1 and 5. Math Part-2.', 'Subjects', 'Calculator', 500, '50% Math Syllabus Completed'],
      ['SCIENCE_SPECIALIST', 'Science Specialist', 'Complete 50% of 6. Science Part-1 and 7. Science Part-2.', 'Subjects', 'Atom', 500, '50% Science Syllabus Completed'],
      ['REVISION_CHAMPION', 'Revision Champion', 'Complete 10 spaced-repetition revisions.', 'Revision', 'RefreshCw', 350, 'Complete 10 Revisions'],
      ['WEEKLY_WINNER', 'Weekly Test Winner', 'Score 80% or higher in a Weekly Examination.', 'Examinations', 'Trophy', 450, 'Score >= 80% in Weekly Exam'],
      ['STREAK_30', '30-Day Streak', 'Maintain daily consistency for 30 days.', 'Milestones', 'Crown', 1000, 'Reach a 30-Day Streak'],
      ['FULL_SYLLABUS', 'Full Syllabus Completed', 'Reach 100% completion in semiClass10.', 'Milestones', 'Award', 2500, '100% Syllabus Completion'],
    ];
    for (const b of badges) {
      db.prepare(`
        INSERT INTO achievements (code, title, description, category, icon, xp_reward, condition_text, is_unlocked)
        VALUES (?, ?, ?, ?, ?, ?, ?, 0)
      `).run(...b);
    }
  }

  const defaultSettings: Record<string, string> = {
    theme: 'light',
    active_class: process.env.ACTIVE_CLASS || 'semiClass10',
    gemini_model: process.env.GEMINI_MODEL || 'gemini-2.5-flash',
    homework_deadline: process.env.DAILY_HOMEWORK_DEADLINE || '22:00',
    weekly_test_day: 'Sunday',
    browser_notifications: 'true',
    auto_backup: 'true',
  };
  for (const [k, v] of Object.entries(defaultSettings)) {
    const ex = db.prepare('SELECT setting_key FROM application_settings WHERE setting_key = ?').get(k);
    if (!ex) db.prepare('INSERT INTO application_settings (setting_key, setting_value) VALUES (?, ?)').run(k, v);
  }
}
"""

# ==============================================================================
# 6. DATABASE CLI INITIALIZER (backend/src/db/init.ts)
# ==============================================================================
FILES["backend/src/db/init.ts"] = r"""import dotenv from 'dotenv';
import path from 'path';
import { seedDatabase } from './seed';
import { DB_PATH } from './database';

dotenv.config({ path: path.resolve(__dirname, '../../../.env') });

async function run() {
  console.log('Initializing SQLite Database at:', DB_PATH);
  await seedDatabase();
  console.log('Database seeded with semiClass8, semiClass9, and semiClass10 syllabus.');
}

run().catch((err) => {
  console.error('Database initialization failed:', err);
  process.exit(1);
});
"""

def main():
    print("=" * 76)
    print("  AI SSC BOARD EXAM COMMAND CENTER - PART 1 BUILDER")
    print("=" * 76)

    for folder in DIRECTORIES:
        os.makedirs(os.path.join(BASE_DIR, folder), exist_ok=True)
        print(f"  [DIR]  {folder}")

    for keep_dir in ["Homework", "uploads/notes", "uploads/exercises", "uploads/chat"]:
        keep_file = os.path.join(BASE_DIR, keep_dir, ".gitkeep")
        with open(keep_file, "w", encoding="utf-8") as f:
            f.write("")

    for rel_path, content in FILES.items():
        full_path = os.path.join(BASE_DIR, rel_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content.lstrip("\n"))
        print(f"  [FILE] {rel_path}")

    env_path = os.path.join(BASE_DIR, ".env")
    env_example = os.path.join(BASE_DIR, ".env.example")
    if not os.path.exists(env_path) and os.path.exists(env_example):
        shutil.copyfile(env_example, env_path)
        print("  [ENV]  Created .env from .env.example")

    print("=" * 76)
    print("  PART 1 COMPLETED WITHOUT CUTTING ANY LINE OF CODE!")
    print("  Next: Generate and run build_part2.py (Express Backend & Gemini AI)")
    print("=" * 76)

if __name__ == "__main__":
    main()