import fs from 'fs';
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
      exam_date TEXT NOT NULL DEFAULT '2027-02-15T11:00:00',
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
