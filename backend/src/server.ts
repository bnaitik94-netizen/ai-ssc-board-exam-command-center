import express from 'express';
import cors from 'cors';
import path from 'path';
import fs from 'fs';
import multer from 'multer';
import dotenv from 'dotenv';
import { db, initializeDatabase } from './db/database';
import { seedDatabase } from './db/seed';
import {
  ensureMistakeVaultInitialized,
  notifyDueMistakeRetests,
  recordHomeworkMistakes,
  recordExamMistakes,
  prepareMistakeRetestQuestionAI,
  submitMistakeRetestAttempt,
  getMistakeVaultSummary,
  addDaysToDate,
} from './services/mistakeVault';
import { ensureBoardTimetableInitialized, getEnrichedBoardTimetable, getGapDayScheduleForDate } from './db/timetableSeed';
import {
  verifyHomeworkImagesAI,
  generateExaminationQuestionsAI,
  evaluateExaminationWithAI,
  generateWeeklyAnalyticsReportAI,
  generateAdditionalQuestionsAI,
  askMentorAI,
  testGeminiConnection,
} from './services/gemini';
import {
  todayStr,
  awardXP,
  checkAndUnlockAchievements,
  ensureDailyMissionsForDate,
  evaluateMissedHomeworkAndRecovery,
  runStartupWorkflowCheck,
  startAutomatedScheduler,
} from './services/scheduler';

dotenv.config({ path: path.resolve(__dirname, '../../.env') });

const app = express();
const PORT = Number(process.env.BACKEND_PORT || 5000);
const HOMEWORK_ROOT = path.resolve(__dirname, '../../Homework');
const UPLOADS_ROOT = path.resolve(__dirname, '../../uploads');

if (!fs.existsSync(HOMEWORK_ROOT)) fs.mkdirSync(HOMEWORK_ROOT, { recursive: true });
if (!fs.existsSync(UPLOADS_ROOT)) fs.mkdirSync(UPLOADS_ROOT, { recursive: true });

app.use(cors());
app.use(express.json({ limit: '30mb' }));
app.use('/homework-files', express.static(HOMEWORK_ROOT));
app.use('/uploads', express.static(UPLOADS_ROOT));

// Multer storage for Homework/YYYY-MM-DD/SubjectName/
const homeworkStorage = multer.diskStorage({
  destination: (req, _file, cb) => {
    const hwId = Number(req.params.id || 0);
    const hw = db.prepare('SELECT * FROM homework_tasks WHERE id = ?').get(hwId) as any;
    const dateFolder = hw?.assigned_date || todayStr();
    const safeSubject = String(hw?.subject_name || 'General')
      .replace(/^\d+\.\s*/, '')
      .replace(/[^a-zA-Z0-9_-]/g, '_');
    const targetDir = path.join(HOMEWORK_ROOT, dateFolder, safeSubject);
    fs.mkdirSync(targetDir, { recursive: true });
    cb(null, targetDir);
  },
  filename: (_req, file, cb) => {
    const ext = path.extname(file.originalname).toLowerCase() || '.jpg';
    const uniqueName = `hw_${Date.now()}_${Math.random().toString(36).slice(2, 8)}${ext}`;
    cb(null, uniqueName);
  },
});

const uploadHomework = multer({
  storage: homeworkStorage,
  fileFilter: (_req, file, cb) => {
    const allowed = ['.jpg', '.jpeg', '.png', '.webp'];
    const ext = path.extname(file.originalname).toLowerCase();
    if (allowed.includes(ext) || file.mimetype.startsWith('image/')) {
      cb(null, true);
    } else {
      cb(new Error('Only JPG, JPEG, PNG, and WEBP images are allowed.'));
    }
  },
});

const materialStorage = multer.diskStorage({
  destination: (_req, _file, cb) => {
    const dir = path.join(UPLOADS_ROOT, 'notes');
    fs.mkdirSync(dir, { recursive: true });
    cb(null, dir);
  },
  filename: (_req, file, cb) => {
    const safe = file.originalname.replace(/[^a-zA-Z0-9._-]/g, '_');
    cb(null, `${Date.now()}_${safe}`);
  },
});
const uploadMaterial = multer({ storage: materialStorage });

const chatStorage = multer.diskStorage({
  destination: (_req, _file, cb) => {
    const dir = path.join(UPLOADS_ROOT, 'chat');
    fs.mkdirSync(dir, { recursive: true });
    cb(null, dir);
  },
  filename: (_req, file, cb) => {
    const safe = file.originalname.replace(/[^a-zA-Z0-9._-]/g, '_');
    cb(null, `${Date.now()}_${safe}`);
  },
});
const uploadChatAttachment = multer({ storage: chatStorage });

// ============================================================================
// 1. HEALTH & DASHBOARD
// ============================================================================
app.get('/api/health', (_req, res) => {
  res.json({ status: 'ok', serverTime: new Date().toISOString() });
});

app.get('/api/dashboard', async (_req, res) => {
  try {
    const today = todayStr();
    await ensureDailyMissionsForDate(today, false);
    evaluateMissedHomeworkAndRecovery();

    const profile = db.prepare('SELECT * FROM student_profile WHERE id = 1').get() as any;
    const activeClass =
      (
        db
          .prepare(
            "SELECT setting_value FROM application_settings WHERE setting_key = 'active_class'"
          )
          .get() as any
      )?.setting_value || 'semiClass10';

    const subjects = db
      .prepare('SELECT * FROM subjects WHERE class_level = ? ORDER BY display_order ASC')
      .all(activeClass) as any[];
    const chapters = db
      .prepare('SELECT * FROM chapters WHERE class_level = ?')
      .all(activeClass) as any[];

    const totalChapters = chapters.length;
    const completedChapters = chapters.filter((c) => c.status === 'Fully Completed').length;
    const inProgressChapters = chapters.filter(
      (c) => c.status !== 'Not Started' && c.status !== 'Fully Completed'
    ).length;
    const syllabusPercentage =
      totalChapters > 0 ? Math.round((completedChapters / totalChapters) * 100) : 0;

    const todayMissions = db
      .prepare('SELECT * FROM daily_missions WHERE mission_date = ? ORDER BY id ASC')
      .all(today) as any[];
    const completedToday = todayMissions.filter((m) => m.status === 'Completed').length;
    const todayCompletionPct =
      todayMissions.length > 0 ? Math.round((completedToday / todayMissions.length) * 100) : 0;

    const pendingHomework = db
      .prepare(
        "SELECT * FROM homework_tasks WHERE verification_status != 'Verified Complete' ORDER BY id DESC"
      )
      .all();

    const recentSubmissions = db
      .prepare(`
        SELECT hs.*, ht.title, ht.subject_name, ht.chapter_name
        FROM homework_submissions hs
        JOIN homework_tasks ht ON hs.homework_id = ht.id
        ORDER BY hs.id DESC LIMIT 6
      `)
      .all();

    const streak = db.prepare('SELECT * FROM streaks WHERE id = 1').get();
    const totalStudyMinutes =
      (
        db
          .prepare('SELECT COALESCE(SUM(duration_minutes), 0) as m FROM study_sessions')
          .get() as any
      )?.m || 0;
    const totalXp =
      (db.prepare('SELECT COALESCE(SUM(xp_amount), 0) as x FROM xp_ledger').get() as any)?.x || 0;

    const upcomingExams = db
      .prepare("SELECT * FROM weekly_examinations WHERE status = 'Available' ORDER BY id DESC LIMIT 4")
      .all();
    const latestResult = db
      .prepare('SELECT * FROM test_results ORDER BY id DESC LIMIT 1')
      .get();
    const recoveryMissions = db
      .prepare("SELECT * FROM recovery_missions WHERE status = 'Pending' ORDER BY id DESC")
      .all();

    const subjectProgress = subjects.map((s) => {
      const sChaps = chapters.filter((c) => c.subject_id === s.id);
      const done = sChaps.filter((c) => c.status === 'Fully Completed').length;
      const inProg = sChaps.filter(
        (c) => c.status !== 'Not Started' && c.status !== 'Fully Completed'
      ).length;
      const percentage = sChaps.length > 0 ? Math.round((done / sChaps.length) * 100) : 0;
      return {
        ...s,
        totalChapters: sChaps.length,
        completedChapters: done,
        inProgressChapters: inProg,
        remainingChapters: sChaps.length - done,
        percentage,
      };
    });

    const activity7Days = db
      .prepare('SELECT * FROM daily_activity ORDER BY activity_date DESC LIMIT 7')
      .all()
      .reverse();

    const recentTimeline = db
      .prepare('SELECT * FROM history_logs ORDER BY id DESC LIMIT 8')
      .all();

    const achievementsPreview = db
      .prepare('SELECT * FROM achievements ORDER BY is_unlocked DESC, id ASC LIMIT 6')
      .all();

    const liveClassUrl =
      (
        db
          .prepare(
            "SELECT setting_value FROM application_settings WHERE setting_key = 'live_class_url'"
          )
          .get() as any
      )?.setting_value || '';

    res.json({
      profile,
      activeClass,
      liveClassUrl,
      syllabus: {
        totalChapters,
        completedChapters,
        inProgressChapters,
        remainingChapters: totalChapters - completedChapters,
        syllabusPercentage,
        subjectProgress,
      },
      todayMissions,
      todayCompletionPct,
      pendingHomework,
      recentSubmissions,
      streak,
      totalStudyHours: +(totalStudyMinutes / 60).toFixed(1),
      totalXp,
      upcomingExams,
      latestResult,
      recoveryMissions,
      activity7Days,
      recentTimeline,
      achievementsPreview,
      boardTimetable: getEnrichedBoardTimetable(),
    });
  } catch (err: any) {
    res.status(500).json({ error: err?.message || 'Dashboard error' });
  }
});

// ============================================================================
// 2. SYLLABUS TRACKER ROUTES
// ============================================================================
app.get('/api/syllabus', (req, res) => {
  const activeClass =
    (req.query.classLevel as string) ||
    (
      db
        .prepare(
          "SELECT setting_value FROM application_settings WHERE setting_key = 'active_class'"
        )
        .get() as any
    )?.setting_value ||
    'semiClass10';

  const subjects = db
    .prepare('SELECT * FROM subjects WHERE class_level = ? ORDER BY display_order ASC')
    .all(activeClass) as any[];
  const chapters = db
    .prepare('SELECT * FROM chapters WHERE class_level = ? ORDER BY chapter_number ASC')
    .all(activeClass) as any[];
  const materials = db.prepare('SELECT * FROM syllabus_materials ORDER BY id DESC').all() as any[];

  const enrichedSubjects = subjects.map((s) => {
    const sChaps = chapters
      .filter((c) => c.subject_id === s.id)
      .map((c) => ({
        ...c,
        materials: materials.filter((m) => m.chapter_id === c.id),
      }));
    const completed = sChaps.filter((c) => c.status === 'Fully Completed').length;
    const inProgress = sChaps.filter(
      (c) => c.status !== 'Not Started' && c.status !== 'Fully Completed'
    ).length;
    const percentage = sChaps.length > 0 ? Math.round((completed / sChaps.length) * 100) : 0;
    return {
      ...s,
      chapters: sChaps,
      totalChapters: sChaps.length,
      completedChapters: completed,
      inProgressChapters: inProgress,
      remainingChapters: sChaps.length - completed,
      percentage,
    };
  });

  res.json({ classLevel: activeClass, subjects: enrichedSubjects });
});

app.put('/api/syllabus/class-level', (req, res) => {
  const { classLevel } = req.body;
  if (!['semiClass8', 'semiClass9', 'semiClass10'].includes(classLevel)) {
    return res.status(400).json({ error: 'Invalid classLevel' });
  }
  db.prepare(
    "INSERT INTO application_settings (setting_key, setting_value) VALUES ('active_class', ?) ON CONFLICT(setting_key) DO UPDATE SET setting_value = excluded.setting_value"
  ).run(classLevel);
  db.prepare('UPDATE student_profile SET class_name = ? WHERE id = 1').run(classLevel);
  res.json({ ok: true, classLevel });
});

app.put('/api/syllabus/chapters/:id', (req, res) => {
  const id = Number(req.params.id);
  const {
    status,
    completion_percentage,
    exercise_completed,
    test_completed,
    confidence_level,
    summary_notes,
    title,
  } = req.body;

  const statusPctMap: Record<string, number> = {
    'Not Started': 0,
    Learning: 30,
    Practicing: 60,
    'Revision Completed': 85,
    'Test Completed': 95,
    'Fully Completed': 100,
  };

  const finalPct =
    completion_percentage !== undefined
      ? Number(completion_percentage)
      : status && statusPctMap[status] !== undefined
      ? statusPctMap[status]
      : 50;

  const today = todayStr();
  db.prepare(`
    UPDATE chapters
    SET title = COALESCE(?, title),
        status = COALESCE(?, status),
        completion_percentage = ?,
        exercise_completed = COALESCE(?, exercise_completed),
        test_completed = COALESCE(?, test_completed),
        confidence_level = COALESCE(?, confidence_level),
        summary_notes = COALESCE(?, summary_notes),
        last_studied_date = ?,
        updated_at = CURRENT_TIMESTAMP
    WHERE id = ?
  `).run(
    title,
    status,
    finalPct,
    exercise_completed,
    test_completed,
    confidence_level,
    summary_notes,
    today,
    id
  );

  const updated = db.prepare('SELECT * FROM chapters WHERE id = ?').get(id) as any;
  if (status === 'Fully Completed') {
    awardXP(50, 'Syllabus Progress', `Completed chapter: ${updated?.title}`);
    db.prepare(
      'INSERT INTO history_logs (event_date, category, title, details) VALUES (?, ?, ?, ?)'
    ).run(
      today,
      'Syllabus Changes',
      `Completed Chapter: ${updated?.title}`,
      `Marked as Fully Completed (100%)`
    );
  }
  res.json(updated);
});

app.post('/api/syllabus/chapters', (req, res) => {
  const { subject_id, class_level, title, pdf_filename } = req.body;
  const maxRow = db
    .prepare('SELECT COALESCE(MAX(chapter_number), 0) as m FROM chapters WHERE subject_id = ?')
    .get(subject_id) as { m: number };
  const nextNum = (maxRow?.m || 0) + 1;
  const result = db
    .prepare(`
      INSERT INTO chapters (subject_id, class_level, chapter_number, title, pdf_filename, status, completion_percentage)
      VALUES (?, ?, ?, ?, ?, 'Not Started', 0)
    `)
    .run(subject_id, class_level || 'semiClass10', nextNum, title, pdf_filename || '');
  res.json(db.prepare('SELECT * FROM chapters WHERE id = ?').get(result.lastInsertRowid));
});

app.post('/api/syllabus/chapters/:id/materials', uploadMaterial.single('file'), (req, res) => {
  const chapterId = Number(req.params.id);
  const file = req.file;
  if (!file) return res.status(400).json({ error: 'No file uploaded' });
  const ch = db.prepare('SELECT * FROM chapters WHERE id = ?').get(chapterId) as any;
  const relPath = `/uploads/notes/${file.filename}`;
  db.prepare(`
    INSERT INTO syllabus_materials (subject_id, chapter_id, material_type, title, file_path, file_name, file_size)
    VALUES (?, ?, ?, ?, ?, ?, ?)
  `).run(
    ch?.subject_id || 1,
    chapterId,
    req.body.material_type || 'Notes',
    req.body.title || file.originalname,
    relPath,
    file.originalname,
    file.size
  );
  db.prepare('UPDATE chapters SET notes_uploaded = 1 WHERE id = ?').run(chapterId);
  res.json({ ok: true, file_path: relPath });
});

// ============================================================================
// 3. AI DAILY MISSION ROUTES
// ============================================================================
app.get('/api/missions', async (req, res) => {
  const today = todayStr();
  const dateFilter = (req.query.date as string) || '';
  await ensureDailyMissionsForDate(today, false);

  const missions = dateFilter
    ? db
        .prepare('SELECT * FROM daily_missions WHERE mission_date = ? ORDER BY id DESC')
        .all(dateFilter)
    : db.prepare('SELECT * FROM daily_missions ORDER BY mission_date DESC, id ASC').all();

  res.json({ today, missions });
});

app.post('/api/missions/generate', async (req, res) => {
  const dateStr = req.body?.date || todayStr();
  const missions = await ensureDailyMissionsForDate(dateStr, true);
  res.json({ ok: true, missions });
});

app.put('/api/missions/:id/status', (req, res) => {
  const id = Number(req.params.id);
  const { status, marked_for_review, actual_minutes_spent } = req.body;
  db.prepare(`
    UPDATE daily_missions
    SET status = COALESCE(?, status),
        marked_for_review = COALESCE(?, marked_for_review),
        actual_minutes_spent = COALESCE(?, actual_minutes_spent)
    WHERE id = ?
  `).run(status, marked_for_review, actual_minutes_spent, id);

  const mission = db.prepare('SELECT * FROM daily_missions WHERE id = ?').get(id) as any;
  if (status === 'Completed' && mission) {
    awardXP(40, 'Daily Mission', `Completed ${mission.mission_code}: ${mission.chapter_name}`);
    const today = todayStr();
    const act = db.prepare('SELECT * FROM daily_activity WHERE activity_date = ?').get(today);
    if (act) {
      db.prepare(
        'UPDATE daily_activity SET missions_completed = missions_completed + 1 WHERE activity_date = ?'
      ).run(today);
    } else {
      db.prepare(
        'INSERT INTO daily_activity (activity_date, missions_completed) VALUES (?, 1)'
      ).run(today);
    }
  }
  res.json(mission);
});

// ============================================================================
// 4. HOMEWORK IMAGE SUBMISSION, AI VERIFICATION & RECOVERY
// ============================================================================
app.get('/api/homework', (_req, res) => {
  evaluateMissedHomeworkAndRecovery();
  const tasks = db.prepare('SELECT * FROM homework_tasks ORDER BY id DESC').all() as any[];
  const submissions = db
    .prepare('SELECT * FROM homework_submissions ORDER BY id DESC')
    .all() as any[];
  const images = db.prepare('SELECT * FROM uploaded_images ORDER BY id DESC').all() as any[];
  const verifications = (
    db.prepare('SELECT * FROM ai_verifications ORDER BY id DESC').all() as any[]
  ).map((v) => {
    let parsedHw = null;
    try {
      const obj = JSON.parse(v.handwriting_metrics || '{}');
      if (obj && typeof obj.overall_presentation_score === 'number') {
        parsedHw = obj;
      }
    } catch {}
    return { ...v, handwriting_evaluation: parsedHw };
  });
  const recovery = db
    .prepare('SELECT * FROM recovery_missions ORDER BY id DESC')
    .all() as any[];

  const enriched = tasks.map((t) => {
    const taskSubs = submissions
      .filter((s) => s.homework_id === t.id)
      .map((s) => ({
        ...s,
        images: images.filter((img) => img.submission_id === s.id),
        verification: verifications.find((v) => v.submission_id === s.id) || null,
      }));
    return {
      ...t,
      submissions: taskSubs,
      latestVerification: taskSubs[0]?.verification || null,
    };
  });

  res.json({ tasks: enriched, recovery });
});

app.post('/api/homework/:id/submit', uploadHomework.array('images', 10), async (req, res) => {
  try {
    const homeworkId = Number(req.params.id);
    const files = (req.files as Express.Multer.File[]) || [];
    if (files.length === 0) {
      return res
        .status(400)
        .json({ error: 'Please select at least one handwritten homework image (JPG/PNG/WEBP).' });
    }

    const hw = db.prepare('SELECT * FROM homework_tasks WHERE id = ?').get(homeworkId) as any;
    if (!hw) return res.status(404).json({ error: 'Homework task not found.' });

    const subInsert = db
      .prepare(`
        INSERT INTO homework_submissions (homework_id, mission_id, student_notes, page_count, verification_status)
        VALUES (?, ?, ?, ?, 'AI Verification Pending')
      `)
      .run(homeworkId, hw.mission_id || null, req.body.notes || '', files.length);

    const submissionId = subInsert.lastInsertRowid;
    const absPaths: string[] = [];

    files.forEach((f) => {
      absPaths.push(f.path);
      const relPath = path.relative(HOMEWORK_ROOT, f.path).replace(/\\/g, '/');
      db.prepare(`
        INSERT INTO uploaded_images (submission_id, homework_id, file_name, relative_path, mime_type, file_size)
        VALUES (?, ?, ?, ?, ?, ?)
      `).run(
        submissionId,
        homeworkId,
        f.originalname,
        `/homework-files/${relPath}`,
        f.mimetype,
        f.size
      );
    });

    const aiVerification = await verifyHomeworkImagesAI(hw, absPaths);

    db.prepare(`
      INSERT INTO ai_verifications (
        submission_id, homework_id, verification_status, is_relevant, is_clear_image,
        completion_percentage, unanswered_questions, identified_mistakes,
        constructive_feedback, recommended_corrections, handwriting_metrics, raw_ai_response
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `).run(
      submissionId,
      homeworkId,
      aiVerification.verification_status,
      aiVerification.is_relevant ?? 1,
      aiVerification.is_clear_image ?? 1,
      aiVerification.completion_percentage ?? 0,
      JSON.stringify(aiVerification.unanswered_questions || []),
      JSON.stringify(aiVerification.identified_mistakes || []),
      aiVerification.constructive_feedback || '',
      JSON.stringify(aiVerification.recommended_corrections || []),
      JSON.stringify((aiVerification as any).handwriting_evaluation || {}),
      (aiVerification as any).raw_ai_response || ''
    );

    db.prepare(`
      UPDATE homework_tasks
      SET submission_status = 'Submitted',
          verification_status = ?,
          completion_estimate = ?
      WHERE id = ?
    `).run(
      aiVerification.verification_status,
      aiVerification.completion_percentage ?? 0,
      homeworkId
    );

    let xpGiven = 0;
    if (
      aiVerification.verification_status === 'Verified Complete' ||
      (aiVerification.completion_percentage ?? 0) >= 75
    ) {
      xpGiven = 80;
      awardXP(
        xpGiven,
        'Homework Verification',
        `Verified Homework: ${hw.subject_name} - ${hw.chapter_name}`
      );
      if (hw.mission_id) {
        db.prepare("UPDATE daily_missions SET status = 'Completed' WHERE id = ?").run(
          hw.mission_id
        );
      }

      const today = todayStr();
      const streakRow = db.prepare('SELECT * FROM streaks WHERE id = 1').get() as any;
      if (streakRow && streakRow.last_completed_date !== today) {
        const nextStreak = (streakRow.current_streak || 1) + 1;
        const nextLongest = Math.max(nextStreak, streakRow.longest_streak || 1);
        db.prepare(`
          UPDATE streaks
          SET current_streak = ?, longest_streak = ?, total_active_days = total_active_days + 1,
              last_completed_date = ?, updated_at = CURRENT_TIMESTAMP
          WHERE id = 1
        `).run(nextStreak, nextLongest, today);
      }
    }

    db.prepare(
      'UPDATE homework_submissions SET verification_status = ?, xp_awarded = ? WHERE id = ?'
    ).run(aiVerification.verification_status, xpGiven, submissionId);

    db.prepare(
      'INSERT INTO notifications (category, title, message, action_route) VALUES (?, ?, ?, ?)'
    ).run(
      'Homework',
      `Homework Verification: ${aiVerification.verification_status}`,
      `${hw.subject_name} (${hw.chapter_name}) — Estimated completion: ${aiVerification.completion_percentage}%`,
      '/homework'
    );

    db.prepare(
      'INSERT INTO history_logs (event_date, category, title, details, reference_id) VALUES (?, ?, ?, ?, ?)'
    ).run(
      todayStr(),
      'Homework History',
      `Uploaded Homework (${files.length} page(s)) — ${hw.subject_name}`,
      `${hw.chapter_name}: ${aiVerification.verification_status} (${aiVerification.completion_percentage}%)`,
      homeworkId
    );

    const loggedMistakes = recordHomeworkMistakes(hw, submissionId, aiVerification);
    res.json({ ok: true, submissionId, verification: aiVerification, loggedMistakes });
  } catch (err: any) {
    res.status(500).json({ error: err?.message || 'Homework submission failed' });
  }
});

app.put('/api/homework/:id/manual-verify', (req, res) => {
  const homeworkId = Number(req.params.id);
  const { verification_status, completion_percentage } = req.body;
  const newStatus = verification_status || 'Verified Complete';
  const pct = completion_percentage ?? (newStatus === 'Verified Complete' ? 100 : 50);

  db.prepare(`
    UPDATE homework_tasks
    SET submission_status = 'Submitted', verification_status = ?, completion_estimate = ?
    WHERE id = ?
  `).run(newStatus, pct, homeworkId);

  const latestSub = db
    .prepare('SELECT * FROM homework_submissions WHERE homework_id = ? ORDER BY id DESC LIMIT 1')
    .get(homeworkId) as any;
  if (latestSub) {
    db.prepare(
      'UPDATE homework_submissions SET verification_status = ?, manual_override_status = ? WHERE id = ?'
    ).run(newStatus, newStatus, latestSub.id);
    db.prepare(
      'UPDATE ai_verifications SET verification_status = ?, completion_percentage = ?, manually_reviewed = 1 WHERE submission_id = ?'
    ).run(newStatus, pct, latestSub.id);
  }

  const hw = db.prepare('SELECT * FROM homework_tasks WHERE id = ?').get(homeworkId) as any;
  if (newStatus === 'Verified Complete' && hw) {
    if (hw.mission_id) {
      db.prepare("UPDATE daily_missions SET status = 'Completed' WHERE id = ?").run(hw.mission_id);
    }
    awardXP(60, 'Homework Verified', `Reviewed & Verified: ${hw.chapter_name}`);
  }

  res.json({ ok: true, homework: hw });
});

app.post('/api/recovery/:id/complete', (req, res) => {
  const id = Number(req.params.id);
  const rec = db.prepare('SELECT * FROM recovery_missions WHERE id = ?').get(id) as any;
  if (!rec) return res.status(404).json({ error: 'Recovery mission not found' });

  db.prepare(`
    UPDATE recovery_missions
    SET status = 'Completed', completion_percentage = 100, quiz_score = 100, completed_at = CURRENT_TIMESTAMP
    WHERE id = ?
  `).run(id);

  db.prepare(
    "UPDATE homework_tasks SET submission_status = 'Submitted', verification_status = 'Verified Complete', completion_estimate = 100 WHERE submission_status = 'Missed'"
  ).run();

  awardXP(rec.recovery_points || 50, 'Accountability Recovery', `Completed ${rec.title}`);
  res.json({ ok: true });
});

// ============================================================================
// 5. WEEKLY EXAMINATIONS & MOCK TESTS
// ============================================================================
app.get('/api/examinations', (_req, res) => {
  const exams = db.prepare('SELECT * FROM weekly_examinations ORDER BY id DESC').all() as any[];
  const results = db.prepare('SELECT * FROM test_results ORDER BY id DESC').all() as any[];

  const enriched = exams.map((ex) => ({
    ...ex,
    result: results.find((r) => r.exam_id === ex.id) || null,
  }));

  res.json({ examinations: enriched });
});

app.get('/api/examinations/:id', (req, res) => {
  const examId = Number(req.params.id);
  const exam = db.prepare('SELECT * FROM weekly_examinations WHERE id = ?').get(examId);
  if (!exam) return res.status(404).json({ error: 'Examination not found' });

  const questions = db
    .prepare('SELECT * FROM examination_questions WHERE exam_id = ? ORDER BY question_number ASC')
    .all(examId);
  const savedAnswers = db
    .prepare('SELECT * FROM student_answers WHERE exam_id = ?')
    .all(examId);
  const result = db.prepare('SELECT * FROM test_results WHERE exam_id = ?').get(examId);

  res.json({ exam, questions, savedAnswers, result });
});

app.post('/api/examinations/generate', async (req, res) => {
  const {
    exam_type,
    title,
    subjects,
    chapters,
    total_marks,
    duration_minutes,
    difficulty,
    mcq_count,
    short_count,
    long_count,
  } = req.body;

  const activeClass =
    (
      db
        .prepare(
          "SELECT setting_value FROM application_settings WHERE setting_key = 'active_class'"
        )
        .get() as any
    )?.setting_value || 'semiClass10';

  const completedRows = db
    .prepare(`
      SELECT c.title as chapter_name, s.name as subject_name
      FROM chapters c JOIN subjects s ON c.subject_id = s.id
      WHERE c.class_level = ? AND c.status != 'Not Started'
    `)
    .all(activeClass) as any[];

  const subjList =
    Array.isArray(subjects) && subjects.length > 0
      ? subjects
      : Array.from(new Set(completedRows.map((r) => r.subject_name)));
  const chapList =
    Array.isArray(chapters) && chapters.length > 0
      ? chapters
      : completedRows.map((r) => r.chapter_name);

  const examTitle = title || `${exam_type || 'Mock Test'} — ${todayStr()}`;
  const questions = await generateExaminationQuestionsAI({
    title: examTitle,
    subjects: subjList,
    chapters: chapList,
    totalMarks: Number(total_marks || 40),
    difficulty: difficulty || 'Board Standard',
    mcqCount: mcq_count,
    shortCount: short_count,
    longCount: long_count,
  });

  const computedMarks =
    questions.reduce((acc, q) => acc + Number(q.marks || 2), 0) || Number(total_marks || 40);

  const insert = db
    .prepare(`
      INSERT INTO weekly_examinations (
        exam_type, title, scheduled_date, subjects_json, chapters_json,
        total_marks, duration_minutes, difficulty, status, instructions
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Available', 'Follow Maharashtra SSC Board step-marking guidelines.')
    `)
    .run(
      exam_type || 'Weekly Examination',
      examTitle,
      todayStr(),
      JSON.stringify(subjList),
      JSON.stringify(chapList),
      computedMarks,
      Number(duration_minutes || 60),
      difficulty || 'Board Standard'
    );

  const examId = insert.lastInsertRowid;
  questions.forEach((q, idx) => {
    db.prepare(`
      INSERT INTO examination_questions (
        exam_id, question_number, subject_name, chapter_name, question_type,
        question_text, options_json, correct_answer, marks, explanation, difficulty
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `).run(
      examId,
      idx + 1,
      q.subject_name || subjList[0] || 'General',
      q.chapter_name || chapList[0] || 'Syllabus',
      q.question_type || 'Short Answer',
      q.question_text,
      JSON.stringify(q.options || []),
      q.correct_answer,
      q.marks || 2,
      q.explanation || '',
      q.difficulty || 'Medium'
    );
  });

  res.json({ ok: true, examId });
});

app.post('/api/examinations/:id/save-answer', (req, res) => {
  const examId = Number(req.params.id);
  const { question_id, student_answer, marked_for_review } = req.body;
  db.prepare(`
    INSERT INTO student_answers (exam_id, question_id, student_answer, marked_for_review, updated_at)
    VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
    ON CONFLICT(exam_id, question_id) DO UPDATE SET
      student_answer = excluded.student_answer,
      marked_for_review = excluded.marked_for_review,
      updated_at = CURRENT_TIMESTAMP
  `).run(examId, question_id, student_answer ?? '', marked_for_review ? 1 : 0);
  res.json({ ok: true });
});

app.post('/api/examinations/:id/submit', async (req, res) => {
  const examId = Number(req.params.id);
  const exam = db.prepare('SELECT * FROM weekly_examinations WHERE id = ?').get(examId) as any;
  if (!exam) return res.status(404).json({ error: 'Examination not found' });

  const questions = db
    .prepare('SELECT * FROM examination_questions WHERE exam_id = ? ORDER BY question_number ASC')
    .all(examId) as any[];

  const incomingAnswers = req.body?.answers || {};
  for (const [qIdStr, val] of Object.entries(incomingAnswers)) {
    const qId = Number(qIdStr);
    const ansText = typeof val === 'string' ? val : (val as any)?.student_answer || '';
    db.prepare(`
      INSERT INTO student_answers (exam_id, question_id, student_answer)
      VALUES (?, ?, ?)
      ON CONFLICT(exam_id, question_id) DO UPDATE SET student_answer = excluded.student_answer
    `).run(examId, qId, ansText);
  }

  const storedRows = db
    .prepare('SELECT * FROM student_answers WHERE exam_id = ?')
    .all(examId) as any[];
  const answerMap: Record<number, { student_answer: string; marked_for_review?: number }> = {};
  storedRows.forEach((r) => {
    answerMap[r.question_id] = {
      student_answer: r.student_answer,
      marked_for_review: r.marked_for_review,
    };
  });

  const evaluation = await evaluateExaminationWithAI(exam, questions, answerMap);

  evaluation.gradedQuestions.forEach((gq) => {
    db.prepare(`
      INSERT INTO student_answers (exam_id, question_id, student_answer, marks_obtained, is_correct, needs_manual_review, ai_feedback)
      VALUES (?, ?, ?, ?, ?, ?, ?)
      ON CONFLICT(exam_id, question_id) DO UPDATE SET
        marks_obtained = excluded.marks_obtained,
        is_correct = excluded.is_correct,
        needs_manual_review = excluded.needs_manual_review,
        ai_feedback = excluded.ai_feedback
    `).run(
      examId,
      gq.question_id,
      answerMap[gq.question_id]?.student_answer || '',
      gq.marks_obtained,
      gq.is_correct,
      gq.needs_manual_review,
      gq.ai_feedback
    );
  });

  db.prepare(`
    INSERT INTO test_results (
      exam_id, total_marks, obtained_marks, percentage,
      correct_count, incorrect_count, unanswered_count, time_taken_minutes,
      subject_breakdown_json, weak_concepts_json, improvement_plan_json, ai_summary_report
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(exam_id) DO UPDATE SET
      obtained_marks = excluded.obtained_marks,
      percentage = excluded.percentage,
      correct_count = excluded.correct_count,
      incorrect_count = excluded.incorrect_count,
      unanswered_count = excluded.unanswered_count,
      subject_breakdown_json = excluded.subject_breakdown_json,
      weak_concepts_json = excluded.weak_concepts_json,
      improvement_plan_json = excluded.improvement_plan_json,
      ai_summary_report = excluded.ai_summary_report
  `).run(
    examId,
    evaluation.totalMarks,
    evaluation.obtainedMarks,
    evaluation.percentage,
    evaluation.correctCount,
    evaluation.incorrectCount,
    evaluation.unansweredCount,
    Number(req.body?.time_taken_minutes || 30),
    JSON.stringify(evaluation.subjectBreakdown),
    JSON.stringify(evaluation.weakConcepts),
    JSON.stringify(evaluation.improvementPlan),
    evaluation.aiSummaryReport
  );

  db.prepare(
    "UPDATE weekly_examinations SET status = 'Completed', submitted_at = CURRENT_TIMESTAMP WHERE id = ?"
  ).run(examId);

  awardXP(120, 'Weekly Examination', `Completed ${exam.title} (${evaluation.percentage}%)`);
  db.prepare(
    'INSERT INTO history_logs (event_date, category, title, details, reference_id) VALUES (?, ?, ?, ?, ?)'
  ).run(
    todayStr(),
    'Examination History',
    `Submitted ${exam.title}`,
    `Score: ${evaluation.obtainedMarks}/${evaluation.totalMarks} (${evaluation.percentage}%)`,
    examId
  );

  const loggedExamMistakes = recordExamMistakes(exam, questions, evaluation.gradedQuestions, answerMap);
  res.json({ ok: true, evaluation, loggedExamMistakes });
});

// ============================================================================
// 6. QUESTION BANK ROUTES
// ============================================================================
app.get('/api/question-bank', (_req, res) => {
  const questions = db.prepare('SELECT * FROM question_bank ORDER BY id DESC').all();
  res.json({ questions });
});

app.post('/api/question-bank/generate', async (req, res) => {
  const { subject_name, chapter_name, question_type, difficulty } = req.body;
  const generated = await generateAdditionalQuestionsAI({
    subject_name: subject_name || '4. Math Part-1',
    chapter_name: chapter_name || '1. Linear Equations in Two Variables',
    question_type: question_type || 'Short Answer',
    difficulty: difficulty || 'Medium',
    count: 4,
  });

  generated.forEach((q) => {
    db.prepare(`
      INSERT INTO question_bank (
        subject_name, chapter_name, question_type, question_text,
        options_json, answer_text, explanation, marks, difficulty, is_important
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
    `).run(
      subject_name,
      chapter_name,
      q.question_type || question_type || 'Short Answer',
      q.question_text,
      JSON.stringify(q.options || []),
      q.answer_text,
      q.explanation || '',
      q.marks || 2,
      q.difficulty || difficulty || 'Medium'
    );
  });

  res.json({ ok: true, questions: db.prepare('SELECT * FROM question_bank ORDER BY id DESC').all() });
});

app.put('/api/question-bank/:id/bookmark', (req, res) => {
  const id = Number(req.params.id);
  const row = db.prepare('SELECT * FROM question_bank WHERE id = ?').get(id) as any;
  if (!row) return res.status(404).json({ error: 'Question not found' });
  const nextVal = row.is_bookmarked ? 0 : 1;
  db.prepare('UPDATE question_bank SET is_bookmarked = ? WHERE id = ?').run(nextVal, id);
  res.json({ ok: true, is_bookmarked: nextVal });
});

app.put('/api/question-bank/:id/practice', (req, res) => {
  const id = Number(req.params.id);
  db.prepare('UPDATE question_bank SET practice_count = practice_count + 1 WHERE id = ?').run(id);
  awardXP(10, 'Question Bank', `Practiced board question #${id}`);
  res.json({ ok: true });
});

// ============================================================================
// 7. STUDY PLANNER, CALENDAR & FOCUS SESSIONS
// ============================================================================
app.get('/api/planner', (req, res) => {
  const dateStr = (req.query.date as string) || todayStr();
  const isSunday = new Date(`${dateStr}T00:00:00`).getDay() === 0;
  const gapSchedule = getGapDayScheduleForDate(dateStr);
  const scheduleMode =
    dateStr >= '2027-01-28' && dateStr <= '2027-02-13'
      ? 'MSBSHSE Practical & Oral Assessment Mode'
      : dateStr >= '2027-02-14' && dateStr <= '2027-03-15'
      ? 'Official SSC Exam & Gap-Day Revision Mode'
      : isSunday
      ? 'Sunday Full-Day Power Mode'
      : 'Weekday School + Live Class Mode';

  let tasks = db
    .prepare('SELECT * FROM study_planner_tasks ORDER BY plan_date ASC, start_time ASC')
    .all() as any[];

  if (tasks.filter((t) => t.plan_date === dateStr).length === 0) {
    const starterSchedule =
      gapSchedule ||
      (isSunday
        ? [
            ['07:00', '09:00', '4. Math Part-1 / 5. Math Part-2', 'Sunday Mission 01', 'Sunday Deep Study', 'Sunday Morning Math HOTS & Board Problem Solving'],
            ['09:30', '11:00', 'All Completed Syllabus', 'Weekly Board Examination', 'Examination', 'Sunday Timed Weekly Board Examination (40/80 Marks)'],
            ['11:30', '13:00', '6. Science Part-1 / 7. Science Part-2', 'Sunday Mission 02', 'Sunday Deep Study', 'Sunday Midday Science Diagrams, Equations & Numericals'],
            ['14:30', '16:30', '8. Itihas / 9. Bhugol / 10. Rajyashastra', 'Sunday Mission 03', 'Sunday Deep Study', 'Sunday Afternoon Social Science Map & Long Answers'],
            ['16:30', '17:50', 'Spaced Repetition', 'Revision & Weak Topics', 'Revision', 'Late Afternoon Flashcard & Mistake Review'],
            ['17:50', '18:00', 'Live Class Prep', '5:50 PM Reminder Alert', 'Reminder', '10-Minute Prep Before 6:00 PM Live Online Class'],
            ['18:00', '21:00', 'Live Online Classes', 'Online Tuition & Test Series', 'Live Class', 'Live Online Classes (6:00 PM - 9:00 PM)'],
            ['21:15', '22:15', '1. Marathi / 2. English / 3. Hindi', 'Sunday Mission 04', 'Homework', 'Sunday Night Languages Writing Skills & Homework Photo Upload'],
            ['22:15', '22:30', 'Marathi / English / Hindi', 'HANDWRITING-15M (Photo Required)', 'Handwriting', 'Permanent 15-Minute Board Handwriting Practice & Photo Upload'],
          ]
        : [
            ['06:30', '08:00', '4. Math Part-1 / 5. Math Part-2', 'Morning Mission 01', 'Study', 'Morning Math Problem Solving (Before 10:30 AM School)'],
            ['08:15', '09:30', '6. Science Part-1 / 7. Science Part-2', 'Morning Mission 02', 'Study', 'Morning Science Concepts & Numericals (Before School)'],
            ['10:30', '17:30', 'School Hours', 'Dr. Radhakrishnan Vidyalaya, Sawalapur', 'School', 'Regular School Hours (10:30 AM - 5:30 PM)'],
            ['17:50', '18:00', 'Live Class Prep', '5:50 PM Reminder Alert', 'Reminder', '10-Minute Prep Before 6:00 PM Live Online Class'],
            ['18:00', '21:00', 'Live Online Classes', 'Online Tuition & Board Batch', 'Live Class', 'Live Online Classes (6:00 PM - 9:00 PM)'],
            ['21:15', '22:15', 'Languages & Social Science', 'Night Mission 03', 'Homework', 'Post-Class Night Study & Handwritten Homework Upload'],
            ['22:15', '22:30', 'Marathi / English / Hindi', 'HANDWRITING-15M (Photo Required)', 'Handwriting', 'Permanent 15-Minute Board Handwriting Practice & Photo Upload'],
          ]);

    starterSchedule.forEach((s) => {
      db.prepare(`
        INSERT INTO study_planner_tasks (plan_date, start_time, end_time, subject_name, chapter_name, activity_type, title, is_ai_recommended)
        VALUES (?, ?, ?, ?, ?, ?, ?, 1)
      `).run(dateStr, s[0], s[1], s[2], s[3], s[4], s[5]);
    });
    tasks = db
      .prepare('SELECT * FROM study_planner_tasks ORDER BY plan_date ASC, start_time ASC')
      .all() as any[];
  }
  res.json({ today: dateStr, isSunday, scheduleMode, tasks });
});

app.post('/api/planner', (req, res) => {
  const { plan_date, start_time, end_time, subject_name, chapter_name, activity_type, title } =
    req.body;
  const r = db
    .prepare(`
      INSERT INTO study_planner_tasks (plan_date, start_time, end_time, subject_name, chapter_name, activity_type, title, original_date)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    `)
    .run(
      plan_date || todayStr(),
      start_time || '18:00',
      end_time || '19:00',
      subject_name || '4. Math Part-1',
      chapter_name || 'General',
      activity_type || 'Study',
      title || 'Study Block',
      plan_date || todayStr()
    );
  res.json(db.prepare('SELECT * FROM study_planner_tasks WHERE id = ?').get(r.lastInsertRowid));
});

app.put('/api/planner/:id', (req, res) => {
  const id = Number(req.params.id);
  const { plan_date, start_time, end_time, status, title } = req.body;
  db.prepare(`
    UPDATE study_planner_tasks
    SET plan_date = COALESCE(?, plan_date),
        start_time = COALESCE(?, start_time),
        end_time = COALESCE(?, end_time),
        status = COALESCE(?, status),
        title = COALESCE(?, title)
    WHERE id = ?
  `).run(plan_date, start_time, end_time, status, title, id);
  res.json(db.prepare('SELECT * FROM study_planner_tasks WHERE id = ?').get(id));
});

app.delete('/api/planner/:id', (req, res) => {
  db.prepare('DELETE FROM study_planner_tasks WHERE id = ?').run(Number(req.params.id));
  res.json({ ok: true });
});

app.get('/api/calendar', (_req, res) => {
  const missions = db.prepare('SELECT * FROM daily_missions ORDER BY mission_date DESC').all();
  const homework = db.prepare('SELECT * FROM homework_tasks ORDER BY assigned_date DESC').all();
  const exams = db.prepare('SELECT * FROM weekly_examinations ORDER BY scheduled_date DESC').all();
  const sessions = db.prepare('SELECT * FROM study_sessions ORDER BY session_date DESC').all();
  const revisions = db.prepare('SELECT * FROM revision_schedule ORDER BY next_revision_date ASC').all();
  const boardTimetable = getEnrichedBoardTimetable();
  res.json({ missions, homework, exams, sessions, revisions, boardTimetable });
});

app.get('/api/timetable', (_req, res) => {
  res.json({ timetable: getEnrichedBoardTimetable() });
});

app.put('/api/timetable/:id', (req, res) => {
  const id = Number(req.params.id);
  const { exam_date, end_date, exam_timing, status, notes } = req.body;
  db.prepare(`
    UPDATE board_timetable
    SET exam_date = COALESCE(?, exam_date),
        end_date = COALESCE(?, end_date),
        exam_timing = COALESCE(?, exam_timing),
        status = COALESCE(?, status),
        notes = COALESCE(?, notes)
    WHERE id = ?
  `).run(exam_date, end_date, exam_timing, status, notes, id);
  res.json({ ok: true, timetable: getEnrichedBoardTimetable() });
});

app.get('/api/study-sessions', (_req, res) => {
  const sessions = db.prepare('SELECT * FROM study_sessions ORDER BY id DESC').all();
  res.json({ sessions });
});

app.post('/api/study-sessions', (req, res) => {
  const { subject_name, chapter_name, study_goal, duration_minutes, break_minutes, session_notes } =
    req.body;
  const today = todayStr();
  const mins = Number(duration_minutes || 25);
  const r = db
    .prepare(`
      INSERT INTO study_sessions (session_date, subject_name, chapter_name, study_goal, duration_minutes, break_minutes, session_notes, ended_at)
      VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
    `)
    .run(
      today,
      subject_name || '4. Math Part-1',
      chapter_name || 'General Study',
      study_goal || 'Deep Focus Session',
      mins,
      Number(break_minutes || 5),
      session_notes || ''
    );

  const act = db.prepare('SELECT * FROM daily_activity WHERE activity_date = ?').get(today);
  if (act) {
    db.prepare(
      'UPDATE daily_activity SET study_minutes = study_minutes + ? WHERE activity_date = ?'
    ).run(mins, today);
  } else {
    db.prepare('INSERT INTO daily_activity (activity_date, study_minutes) VALUES (?, ?)').run(
      today,
      mins
    );
  }

  awardXP(Math.max(15, Math.round(mins)), 'Focus Session', `Completed ${mins}m focus session on ${subject_name}`);
  db.prepare(
    'INSERT INTO history_logs (event_date, category, title, details) VALUES (?, ?, ?, ?)'
  ).run(today, 'Study Sessions', `${mins} min Focus Session — ${subject_name}`, `${chapter_name}: ${study_goal}`);

  res.json(db.prepare('SELECT * FROM study_sessions WHERE id = ?').get(r.lastInsertRowid));
});

// ============================================================================
// 8. AI STUDY MENTOR CONVERSATIONS
// ============================================================================
app.get('/api/mentor/conversations', (_req, res) => {
  let convs = db.prepare('SELECT * FROM ai_conversations ORDER BY id DESC').all() as any[];
  if (convs.length === 0) {
    const ins = db
      .prepare("INSERT INTO ai_conversations (title, subject_tag) VALUES ('SSC Board Preparation Mentor', 'All Subjects')")
      .run();
    db.prepare(
      'INSERT INTO ai_messages (conversation_id, role, content) VALUES (?, ?, ?)'
    ).run(
      ins.lastInsertRowid,
      'assistant',
      'नमस्कार नैतिक! Welcome to your personal Maharashtra SSC Class 10 AI Study Mentor. Ask me to explain any chapter from Marathi, English, Hindi, Math Part 1 & 2, Science Part 1 & 2, Itihas, Bhugol, or Rajyashastra, solve numericals step-by-step, or review your weak topics!'
    );
    convs = db.prepare('SELECT * FROM ai_conversations ORDER BY id DESC').all() as any[];
  }
  res.json({ conversations: convs });
});

app.post('/api/mentor/conversations', (req, res) => {
  const { title, subject_tag } = req.body;
  const r = db
    .prepare('INSERT INTO ai_conversations (title, subject_tag) VALUES (?, ?)')
    .run(title || 'New Study Discussion', subject_tag || 'General SSC');
  db.prepare(
    'INSERT INTO ai_messages (conversation_id, role, content) VALUES (?, ?, ?)'
  ).run(
    r.lastInsertRowid,
    'assistant',
    `Started new session: **${title || 'New Study Discussion'}**. How can I help you master this topic today?`
  );
  res.json(db.prepare('SELECT * FROM ai_conversations WHERE id = ?').get(r.lastInsertRowid));
});

app.get('/api/mentor/conversations/:id/messages', (req, res) => {
  const messages = db
    .prepare('SELECT * FROM ai_messages WHERE conversation_id = ? ORDER BY id ASC')
    .all(Number(req.params.id));
  res.json({ messages });
});

app.post(
  '/api/mentor/chat',
  uploadChatAttachment.single('attachment'),
  async (req, res) => {
    const convId = Number(req.body.conversation_id || 1);
    const content = req.body.message || 'Explain this concept.';
    const file = req.file;
    const relAttachment = file ? `/uploads/chat/${file.filename}` : '';

    db.prepare(
      'INSERT INTO ai_messages (conversation_id, role, content, attachment_path) VALUES (?, ?, ?, ?)'
    ).run(convId, 'user', content, relAttachment);

    const history = db
      .prepare('SELECT role, content FROM ai_messages WHERE conversation_id = ? ORDER BY id ASC')
      .all(convId) as Array<{ role: string; content: string }>;

    const reply = await askMentorAI(content, history, file?.path);

    const aiMsg = db
      .prepare('INSERT INTO ai_messages (conversation_id, role, content) VALUES (?, ?, ?)')
      .run(convId, 'assistant', reply);

    db.prepare(
      'INSERT INTO history_logs (event_date, category, title, details) VALUES (?, ?, ?, ?)'
    ).run(todayStr(), 'AI Activity', 'AI Study Mentor Consultation', content.slice(0, 120));

    res.json({
      ok: true,
      message: db.prepare('SELECT * FROM ai_messages WHERE id = ?').get(aiMsg.lastInsertRowid),
    });
  }
);

// ============================================================================
// 9. PERFORMANCE ANALYTICS, WEAKNESS ANALYSIS & REVISION CENTER
// ============================================================================
app.get('/api/analytics', (_req, res) => {
  const activeClass =
    (
      db
        .prepare(
          "SELECT setting_value FROM application_settings WHERE setting_key = 'active_class'"
        )
        .get() as any
    )?.setting_value || 'semiClass10';

  const subjects = db
    .prepare('SELECT * FROM subjects WHERE class_level = ? ORDER BY display_order ASC')
    .all(activeClass) as any[];
  const chapters = db
    .prepare('SELECT * FROM chapters WHERE class_level = ?')
    .all(activeClass) as any[];
  const hwTasks = db.prepare('SELECT * FROM homework_tasks').all() as any[];
  const testResults = db.prepare('SELECT * FROM test_results ORDER BY id ASC').all() as any[];
  const dailyActivity = db
    .prepare('SELECT * FROM daily_activity ORDER BY activity_date ASC LIMIT 30')
    .all();

  const completedChapters = chapters.filter((c) => c.status === 'Fully Completed').length;
  const syllabusCompletion =
    chapters.length > 0 ? Math.round((completedChapters / chapters.length) * 100) : 0;

  const verifiedHw = hwTasks.filter(
    (h) => h.verification_status === 'Verified Complete'
  ).length;
  const homeworkAccuracy =
    hwTasks.length > 0 ? Math.round((verifiedHw / hwTasks.length) * 100) : 100;

  const avgExamPercentage =
    testResults.length > 0
      ? +(
          testResults.reduce((acc, r) => acc + Number(r.percentage || 0), 0) /
          testResults.length
        ).toFixed(1)
      : 82.0;

  const overallPrepScore = Math.round(
    syllabusCompletion * 0.4 + homeworkAccuracy * 0.3 + avgExamPercentage * 0.3
  );

  // Extract /10 Handwriting & Presentation Trend from SQLite ai_verifications
  const verificationRows = db
    .prepare(`
      SELECT av.id, av.verified_at, av.handwriting_metrics, ht.subject_name, ht.assigned_date
      FROM ai_verifications av
      LEFT JOIN homework_tasks ht ON av.homework_id = ht.id
      ORDER BY av.id ASC
    `)
    .all() as any[];

  const handwritingTrend: Array<{
    id: number;
    date: string;
    subject: string;
    overall: number;
    neatness: number;
    shirorekha: number;
    margins: number;
    presentation: number;
  }> = [];

  verificationRows.forEach((row) => {
    try {
      const m = JSON.parse(row.handwriting_metrics || '{}');
      if (m && typeof m.overall_presentation_score === 'number' && m.overall_presentation_score > 0) {
        const rawDate = row.assigned_date || String(row.verified_at || '').slice(0, 10) || 'Recent';
        handwritingTrend.push({
          id: row.id,
          date: rawDate.slice(5),
          subject: row.subject_name || 'Handwriting',
          overall: Number(m.overall_presentation_score),
          neatness: Number(m.neatness_legibility_score || m.overall_presentation_score),
          shirorekha: Number(m.shirorekha_baseline_score || m.overall_presentation_score),
          margins: Number(m.margins_spacing_score || m.overall_presentation_score),
          presentation: Number(m.board_presentation_score || m.overall_presentation_score),
        });
      }
    } catch {
      // ignore malformed metrics
    }
  });

  const avgHandwritingScore =
    handwritingTrend.length > 0
      ? +(
          handwritingTrend.reduce((sum, item) => sum + item.overall, 0) /
          handwritingTrend.length
        ).toFixed(1)
      : null;

  const subjectPerformance = subjects.map((s) => {
    const sChaps = chapters.filter((c) => c.subject_id === s.id);
    const done = sChaps.filter((c) => c.status === 'Fully Completed').length;
    const avgPct =
      sChaps.length > 0
        ? Math.round(
            sChaps.reduce((a, c) => a + Number(c.completion_percentage || 0), 0) /
              sChaps.length
          )
        : 0;
    const weakChaps = sChaps.filter((c) => c.confidence_level <= 2).map((c) => c.title);
    const strongChaps = sChaps
      .filter((c) => c.status === 'Fully Completed' || c.confidence_level >= 4)
      .map((c) => c.title);
    return {
      subject_id: s.id,
      subject_name: s.name,
      color: s.color,
      totalChapters: sChaps.length,
      completedChapters: done,
      syllabusCompletion: avgPct,
      weakChapters: weakChaps,
      strongChapters: strongChaps,
    };
  });

  res.json({
    overallPrepScore,
    syllabusCompletion,
    homeworkAccuracy,
    avgExamPercentage,
    avgHandwritingScore,
    handwritingTrend,
    totalHomework: hwTasks.length,
    verifiedHomework: verifiedHw,
    missedHomework: hwTasks.filter((h) => h.submission_status === 'Missed').length,
    subjectPerformance,
    chapters,
    testResults,
    dailyActivity,
  });
});

app.post('/api/analytics/ai-report', async (req, res) => {
  const report = await generateWeeklyAnalyticsReportAI(req.body || {});
  res.json({ ok: true, report });
});

app.get('/api/mistake-vault', (_req, res) => {
  notifyDueMistakeRetests();
  res.json(getMistakeVaultSummary());
});

app.post('/api/mistake-vault', (req, res) => {
  const { subject_name, chapter_name, mistake_summary, correct_concept } = req.body;
  if (!mistake_summary || !String(mistake_summary).trim()) {
    return res.status(400).json({ error: 'Mistake description is required.' });
  }
  const today = todayStr();
  const retestDate = addDaysToDate(today, 3);
  const r = db
    .prepare(`
      INSERT INTO mistake_vault (
        source_type, subject_name, chapter_name, mistake_summary,
        correct_concept, retest_answer_key, stage, status, logged_date, next_retest_date
      ) VALUES ('Manual Entry', ?, ?, ?, ?, ?, 0, 'Pending 3-Day', ?, ?)
    `)
    .run(
      subject_name || '4. Math Part-1',
      chapter_name || 'General Chapter',
      String(mistake_summary).trim(),
      String(correct_concept || '').trim(),
      String(correct_concept || '').trim(),
      today,
      retestDate
    );
  res.json({ ok: true, mistake: db.prepare('SELECT * FROM mistake_vault WHERE id = ?').get(r.lastInsertRowid) });
});

app.post('/api/mistake-vault/:id/prepare-retest', async (req, res) => {
  try {
    const mistake = await prepareMistakeRetestQuestionAI(Number(req.params.id));
    res.json({ ok: true, mistake });
  } catch (err: any) {
    res.status(404).json({ error: err?.message || 'Mistake not found' });
  }
});

app.post('/api/mistake-vault/:id/submit-retest', async (req, res) => {
  try {
    const result = await submitMistakeRetestAttempt(
      Number(req.params.id),
      req.body?.student_answer || '',
      Boolean(req.body?.self_marked_pass)
    );
    res.json(result);
  } catch (err: any) {
    res.status(400).json({ error: err?.message || 'Re-test grading error' });
  }
});

app.delete('/api/mistake-vault/:id', (req, res) => {
  db.prepare('DELETE FROM mistake_vault WHERE id = ?').run(Number(req.params.id));
  res.json({ ok: true });
});

app.get('/api/weakness', (_req, res) => {
  const activeClass =
    (
      db
        .prepare(
          "SELECT setting_value FROM application_settings WHERE setting_key = 'active_class'"
        )
        .get() as any
    )?.setting_value || 'semiClass10';

  const chapters = db
    .prepare(`
      SELECT c.*, s.name as subject_name
      FROM chapters c JOIN subjects s ON c.subject_id = s.id
      WHERE c.class_level = ?
      ORDER BY c.confidence_level ASC, c.completion_percentage ASC
    `)
    .all(activeClass) as any[];

  const verifications = db
    .prepare('SELECT * FROM ai_verifications ORDER BY id DESC LIMIT 15')
    .all() as any[];

  const weakChapters = chapters.filter(
    (c) => c.confidence_level <= 3 && c.status !== 'Fully Completed'
  );

  res.json({
    weakChapters: weakChapters.slice(0, 20),
    verifications,
  });
});

app.get('/api/revision', (_req, res) => {
  const revisions = db
    .prepare('SELECT * FROM revision_schedule ORDER BY next_revision_date ASC')
    .all();
  res.json({ revisions });
});

app.post('/api/revision/:id/complete', (req, res) => {
  const id = Number(req.params.id);
  const today = todayStr();
  const nextDate = new Date(Date.now() + 7 * 86400000).toISOString().split('T')[0];
  db.prepare(`
    UPDATE revision_schedule
    SET status = 'Completed', last_studied_date = ?, next_revision_date = ?, confidence_level = MIN(5, confidence_level + 1), completed_at = CURRENT_TIMESTAMP
    WHERE id = ?
  `).run(today, nextDate, id);
  awardXP(35, 'Revision Center', `Completed spaced repetition revision #${id}`);
  res.json({ ok: true });
});

// ============================================================================
// 10. GAMIFICATION (STREAKS, XP, ACHIEVEMENTS, LEADERBOARD)
// ============================================================================
app.get('/api/gamification', (_req, res) => {
  checkAndUnlockAchievements();
  const streak = db.prepare('SELECT * FROM streaks WHERE id = 1').get() as any;
  const xpLedger = db.prepare('SELECT * FROM xp_ledger ORDER BY id DESC LIMIT 50').all() as any[];
  const totalXp =
    (db.prepare('SELECT COALESCE(SUM(xp_amount), 0) as x FROM xp_ledger').get() as any)?.x || 0;
  const achievements = db.prepare('SELECT * FROM achievements ORDER BY id ASC').all();
  const heatmap = db
    .prepare('SELECT * FROM daily_activity ORDER BY activity_date ASC LIMIT 120')
    .all();

  const levels = [
    { level: 1, title: 'Beginner', minXp: 0, nextXp: 300 },
    { level: 2, title: 'Consistent Learner', minXp: 300, nextXp: 800 },
    { level: 3, title: 'Focused Student', minXp: 800, nextXp: 1600 },
    { level: 4, title: 'Academic Warrior', minXp: 1600, nextXp: 3000 },
    { level: 5, title: 'SSC Champion', minXp: 3000, nextXp: 5000 },
    { level: 6, title: 'Board Master', minXp: 5000, nextXp: 10000 },
  ];

  const currentLevel =
    [...levels].reverse().find((l) => totalXp >= l.minXp) || levels[0];

  res.json({
    streak,
    totalXp,
    currentLevel,
    levels,
    xpLedger,
    achievements,
    heatmap,
  });
});

// ============================================================================
// 11. HISTORY, NOTIFICATIONS & SETTINGS
// ============================================================================
app.get('/api/history', (_req, res) => {
  const logs = db.prepare('SELECT * FROM history_logs ORDER BY id DESC LIMIT 200').all();
  res.json({ logs });
});

app.get('/api/notifications', (_req, res) => {
  const notifications = db
    .prepare('SELECT * FROM notifications ORDER BY id DESC LIMIT 100')
    .all();
  res.json({ notifications });
});

app.put('/api/notifications/:id/read', (req, res) => {
  db.prepare('UPDATE notifications SET is_read = 1 WHERE id = ?').run(Number(req.params.id));
  res.json({ ok: true });
});

app.put('/api/notifications/read-all', (_req, res) => {
  db.prepare('UPDATE notifications SET is_read = 1').run();
  res.json({ ok: true });
});

app.delete('/api/notifications/:id', (req, res) => {
  db.prepare('DELETE FROM notifications WHERE id = ?').run(Number(req.params.id));
  res.json({ ok: true });
});

app.get('/api/settings', (_req, res) => {
  const profile = db.prepare('SELECT * FROM student_profile WHERE id = 1').get();
  const rows = db.prepare('SELECT * FROM application_settings').all() as Array<{
    setting_key: string;
    setting_value: string;
  }>;
  const settings: Record<string, string> = {};
  rows.forEach((r) => {
    if (r.setting_key === 'gemini_api_key') {
      settings.gemini_api_key_configured = r.setting_value ? 'true' : 'false';
    } else {
      settings[r.setting_key] = r.setting_value;
    }
  });
  const envKeySet =
    process.env.GEMINI_API_KEY &&
    process.env.GEMINI_API_KEY !== 'YOUR_GEMINI_API_KEY_HERE';
  if (envKeySet) settings.gemini_api_key_configured = 'true';

  const backups = db.listBackups();
  res.json({ profile, settings, backups });
});

app.put('/api/settings', (req, res) => {
  const { profile, settings } = req.body;
  if (profile) {
    db.prepare(`
      UPDATE student_profile
      SET name = COALESCE(?, name),
          class_name = COALESCE(?, class_name),
          board = COALESCE(?, board),
          school_name = COALESCE(?, school_name),
          school_start_time = COALESCE(?, school_start_time),
          school_end_time = COALESCE(?, school_end_time),
          target_percentage = COALESCE(?, target_percentage),
          target_marks = COALESCE(?, target_marks),
          exam_date = COALESCE(?, exam_date),
          daily_study_hours = COALESCE(?, daily_study_hours),
          preferred_study_time = COALESCE(?, preferred_study_time),
          updated_at = CURRENT_TIMESTAMP
      WHERE id = 1
    `).run(
      profile.name,
      profile.class_name,
      profile.board,
      profile.school_name,
      profile.school_start_time,
      profile.school_end_time,
      profile.target_percentage,
      profile.target_marks,
      profile.exam_date,
      profile.daily_study_hours,
      profile.preferred_study_time
    );
  }

  if (settings && typeof settings === 'object') {
    for (const [k, v] of Object.entries(settings)) {
      if (v === undefined || v === null) continue;
      if (k === 'gemini_api_key' && String(v).trim() === '') continue;
      db.prepare(`
        INSERT INTO application_settings (setting_key, setting_value, updated_at)
        VALUES (?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(setting_key) DO UPDATE SET
          setting_value = excluded.setting_value,
          updated_at = CURRENT_TIMESTAMP
      `).run(k, String(v));
    }
  }

  res.json({ ok: true });
});

app.post('/api/settings/test-gemini', async (req, res) => {
  if (req.body?.apiKey && String(req.body.apiKey).trim() !== '') {
    db.prepare(`
      INSERT INTO application_settings (setting_key, setting_value, updated_at)
      VALUES ('gemini_api_key', ?, CURRENT_TIMESTAMP)
      ON CONFLICT(setting_key) DO UPDATE SET setting_value = excluded.setting_value
    `).run(String(req.body.apiKey).trim());
  }
  if (req.body?.model) {
    db.prepare(`
      INSERT INTO application_settings (setting_key, setting_value, updated_at)
      VALUES ('gemini_model', ?, CURRENT_TIMESTAMP)
      ON CONFLICT(setting_key) DO UPDATE SET setting_value = excluded.setting_value
    `).run(String(req.body.model).trim());
  }
  const status = await testGeminiConnection();
  res.json(status);
});

app.post('/api/settings/backup', (_req, res) => {
  const filename = db.createBackup('manual');
  res.json({ ok: true, filename, backups: db.listBackups() });
});

app.post('/api/settings/restore', (req, res) => {
  const { filename } = req.body;
  const restored = db.restoreBackup(filename);
  if (!restored) return res.status(404).json({ error: 'Backup file not found' });
  res.json({ ok: true });
});

// ============================================================================
// SERVER INITIALIZATION
// ============================================================================
async function startServer() {
  await initializeDatabase();
  try {
    db.exec("ALTER TABLE ai_verifications ADD COLUMN handwriting_metrics TEXT NOT NULL DEFAULT '{}'");
  } catch {}
  await seedDatabase();
  ensureMistakeVaultInitialized();
  notifyDueMistakeRetests();
  ensureBoardTimetableInitialized();
  await runStartupWorkflowCheck();
  startAutomatedScheduler();

  app.listen(PORT, () => {
    console.log(`====================================================================`);
    console.log(`  SSC COMMAND CENTER BACKEND LIVE AT http://localhost:${PORT}`);
    console.log(`====================================================================`);
  });
}

startServer().catch((err) => {
  console.error('Failed to start backend server:', err);
  process.exit(1);
});
