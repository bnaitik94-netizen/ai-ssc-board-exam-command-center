import { GoogleGenerativeAI } from '@google/generative-ai';
import { db } from '../db/database';
import { getApiKey, getModelName, parseJsonSafe } from './gemini';
import { todayStr, awardXP } from './scheduler';

export function addDaysToDate(baseDateStr: string, days: number): string {
  const base = new Date(`${baseDateStr}T00:00:00`);
  base.setDate(base.getDate() + days);
  return base.toISOString().split('T')[0];
}

export function ensureMistakeVaultInitialized(): void {
  db.exec(`
    CREATE TABLE IF NOT EXISTS mistake_vault (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      source_type TEXT NOT NULL DEFAULT 'Manual Entry',
      source_id INTEGER,
      subject_name TEXT NOT NULL,
      chapter_name TEXT NOT NULL,
      mistake_summary TEXT NOT NULL,
      correct_concept TEXT NOT NULL DEFAULT '',
      retest_question TEXT NOT NULL DEFAULT '',
      retest_answer_key TEXT NOT NULL DEFAULT '',
      stage INTEGER NOT NULL DEFAULT 0,
      status TEXT NOT NULL DEFAULT 'Pending 3-Day',
      logged_date TEXT NOT NULL,
      next_retest_date TEXT NOT NULL,
      attempts_count INTEGER NOT NULL DEFAULT 0,
      last_attempt_feedback TEXT NOT NULL DEFAULT '',
      mastered_at TEXT,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );
  `);
}

export function notifyDueMistakeRetests(): void {
  const today = todayStr();
  const dueRows = db
    .prepare(
      "SELECT COUNT(*) as c FROM mistake_vault WHERE status != 'Mastered' AND next_retest_date <= ?"
    )
    .get(today) as { c: number } | undefined;

  const dueCount = dueRows?.c || 0;
  if (dueCount === 0) return;

  const notifTitle = `Mistake Vault Re-Test Due (${today})`;
  const existing = db
    .prepare('SELECT id FROM notifications WHERE title = ?')
    .get(notifTitle);
  if (existing) return;

  db.prepare(
    'INSERT INTO notifications (category, title, message, action_route) VALUES (?, ?, ?, ?)'
  ).run(
    'AI Updates',
    notifTitle,
    `You have ${dueCount} logged mistake(s) due for a 3-Day or 7-Day confirmation re-test today. Solve them cleanly to lock mastery!`,
    '/mistake-vault'
  );
}

export function recordHomeworkMistakes(
  homework: { id: number; subject_name: string; chapter_name: string; title: string },
  submissionId: number,
  aiVerification: {
    identified_mistakes?: string[];
    unanswered_questions?: string[];
    recommended_corrections?: string[];
    constructive_feedback?: string;
  }
): number {
  const today = todayStr();
  const retestDate = addDaysToDate(today, 3);
  const mistakes = Array.isArray(aiVerification.identified_mistakes)
    ? aiVerification.identified_mistakes.filter((m) => String(m || '').trim().length > 3)
    : [];
  const unanswered = Array.isArray(aiVerification.unanswered_questions)
    ? aiVerification.unanswered_questions
        .filter((u) => {
          const text = String(u || '').trim().toLowerCase();
          return text.length > 3 && !text.includes('api key not configured');
        })
        .map((u) => `Unanswered Question: ${u}`)
    : [];

  const corrections = Array.isArray(aiVerification.recommended_corrections)
    ? aiVerification.recommended_corrections
    : [];

  const combined = [...mistakes, ...unanswered];
  let inserted = 0;

  combined.forEach((entry, idx) => {
    const cleanText = String(entry).trim();
    const duplicate = db
      .prepare(
        "SELECT id FROM mistake_vault WHERE source_type = 'Homework Verification' AND source_id = ? AND mistake_summary = ?"
      )
      .get(submissionId, cleanText);
    if (duplicate) return;

    const correctionHint =
      corrections[idx] ||
      aiVerification.constructive_feedback ||
      `Revise ${homework.chapter_name} textbook steps and solve cleanly.`;

    db.prepare(`
      INSERT INTO mistake_vault (
        source_type, source_id, subject_name, chapter_name, mistake_summary,
        correct_concept, retest_question, retest_answer_key,
        stage, status, logged_date, next_retest_date
      ) VALUES ('Homework Verification', ?, ?, ?, ?, ?, '', ?, 0, 'Pending 3-Day', ?, ?)
    `).run(
      submissionId,
      homework.subject_name,
      homework.chapter_name,
      cleanText,
      correctionHint,
      correctionHint,
      today,
      retestDate
    );
    inserted++;
  });

  if (inserted > 0) {
    db.prepare(
      'INSERT INTO notifications (category, title, message, action_route) VALUES (?, ?, ?, ?)'
    ).run(
      'Homework',
      `${inserted} Mistake(s) Logged to Mistake Vault`,
      `Captured from ${homework.subject_name} (${homework.chapter_name}). First 3-Day Re-Test scheduled for ${retestDate}.`,
      '/mistake-vault'
    );
    db.prepare(
      'INSERT INTO history_logs (event_date, category, title, details, reference_id) VALUES (?, ?, ?, ?, ?)'
    ).run(
      today,
      'AI Activity',
      `Auto-Logged ${inserted} Mistake(s) from Homework`,
      `${homework.subject_name} — ${homework.chapter_name} (3-Day Re-Test: ${retestDate})`,
      submissionId
    );
  }

  return inserted;
}

export function recordExamMistakes(
  exam: { id: number; title: string },
  questions: any[],
  gradedQuestions: Array<{
    question_id: number;
    marks_obtained: number;
    is_correct: number;
    ai_feedback: string;
  }>,
  answerMap: Record<number, { student_answer: string }>
): number {
  const today = todayStr();
  const retestDate = addDaysToDate(today, 3);
  let inserted = 0;

  for (const gq of gradedQuestions) {
    if (gq.is_correct === 1) continue;
    const q = questions.find((item) => item.id === gq.question_id);
    if (!q) continue;

    const studentAns = (answerMap[q.id]?.student_answer || '').trim();
    const summary = studentAns
      ? `Exam Error in "${q.question_text}" — Your Answer: "${studentAns}"`
      : `Unanswered in Exam: "${q.question_text}"`;

    const duplicate = db
      .prepare(
        "SELECT id FROM mistake_vault WHERE source_type = 'Weekly Examination' AND source_id = ? AND retest_question = ?"
      )
      .get(exam.id, q.question_text);
    if (duplicate) continue;

    const conceptText = `${q.correct_answer}${q.explanation ? ` — ${q.explanation}` : ''}`;

    db.prepare(`
      INSERT INTO mistake_vault (
        source_type, source_id, subject_name, chapter_name, mistake_summary,
        correct_concept, retest_question, retest_answer_key,
        stage, status, logged_date, next_retest_date
      ) VALUES ('Weekly Examination', ?, ?, ?, ?, ?, ?, ?, 0, 'Pending 3-Day', ?, ?)
    `).run(
      exam.id,
      q.subject_name || 'General SSC',
      q.chapter_name || 'Syllabus',
      summary,
      conceptText,
      q.question_text,
      q.correct_answer,
      today,
      retestDate
    );
    inserted++;
  }

  if (inserted > 0) {
    db.prepare(
      'INSERT INTO notifications (category, title, message, action_route) VALUES (?, ?, ?, ?)'
    ).run(
      'Examinations',
      `${inserted} Exam Error(s) Added to Mistake Vault`,
      `Saved from "${exam.title}". Automated 3-Day Re-Test scheduled for ${retestDate}.`,
      '/mistake-vault'
    );
    db.prepare(
      'INSERT INTO history_logs (event_date, category, title, details, reference_id) VALUES (?, ?, ?, ?, ?)'
    ).run(
      today,
      'Examination History',
      `Auto-Logged ${inserted} Exam Mistake(s) to Vault`,
      `${exam.title} (3-Day Re-Test: ${retestDate})`,
      exam.id
    );
  }

  return inserted;
}

export async function prepareMistakeRetestQuestionAI(mistakeId: number): Promise<any> {
  const mistake = db.prepare('SELECT * FROM mistake_vault WHERE id = ?').get(mistakeId) as any;
  if (!mistake) throw new Error('Mistake record not found.');

  const key = getApiKey();
  const stageLabel =
    mistake.stage === 0 ? '3-Day Spaced Re-Test' : '7-Day Final Confirmation Re-Test';

  if (key) {
    try {
      const genAI = new GoogleGenerativeAI(key);
      const model = genAI.getGenerativeModel({ model: getModelName() });
      const prompt = `You are a Maharashtra State Board (SSC Class 10) Examiner running a "${stageLabel}" for a student's previously logged mistake.
Subject: ${mistake.subject_name}
Chapter: ${mistake.chapter_name}
Previous Mistake: ${mistake.mistake_summary}
Core Concept to Test: ${mistake.correct_concept}

Create ONE fresh, focused board-pattern question (slightly varied from the original if mathematical/numerical, or testing exact recall/application) so the student must solve it cleanly without hints.
Use Marathi script for Marathi/Itihas/Bhugol/Rajyashastra, Hindi script for Hindi, and English for Math/Science/English.

Return ONLY valid JSON:
{
  "retest_question": "string",
  "retest_answer_key": "string (step-by-step model solution)"
}`;
      const res = await model.generateContent(prompt);
      const parsed = parseJsonSafe<{ retest_question?: string; retest_answer_key?: string }>(
        res.response.text(),
        {}
      );
      if (parsed.retest_question && parsed.retest_question.trim().length > 5) {
        db.prepare(
          'UPDATE mistake_vault SET retest_question = ?, retest_answer_key = ? WHERE id = ?'
        ).run(
          parsed.retest_question.trim(),
          (parsed.retest_answer_key || mistake.correct_concept).trim(),
          mistakeId
        );
        return db.prepare('SELECT * FROM mistake_vault WHERE id = ?').get(mistakeId);
      }
    } catch (err) {
      console.warn('Gemini prepareMistakeRetestQuestionAI fallback:', err);
    }
  }

  // Deterministic offline fallback if no API key or existing question is blank
  if (!mistake.retest_question || mistake.retest_question.trim() === '') {
    const fallbackQ = `[${stageLabel}] Solve cleanly without hints for ${mistake.subject_name} (${mistake.chapter_name}): Explain and write the complete step-by-step board answer correcting this error — "${mistake.mistake_summary}"`;
    db.prepare('UPDATE mistake_vault SET retest_question = ? WHERE id = ?').run(
      fallbackQ,
      mistakeId
    );
  }
  return db.prepare('SELECT * FROM mistake_vault WHERE id = ?').get(mistakeId);
}

export async function submitMistakeRetestAttempt(
  mistakeId: number,
  studentAnswer: string,
  selfMarkedPass = false
) {
  const mistake = db.prepare('SELECT * FROM mistake_vault WHERE id = ?').get(mistakeId) as any;
  if (!mistake) throw new Error('Mistake record not found.');

  const trimmed = (studentAnswer || '').trim();
  if (!trimmed) {
    throw new Error('Please write your solution before submitting the re-test.');
  }

  let passed = false;
  let score = 0;
  let feedback = '';

  const key = getApiKey();
  if (key && !selfMarkedPass) {
    try {
      const genAI = new GoogleGenerativeAI(key);
      const model = genAI.getGenerativeModel({ model: getModelName() });
      const prompt = `You are a strict Maharashtra SSC Class 10 Board Examiner grading a Mistake Vault Re-Test.
Subject: ${mistake.subject_name} | Chapter: ${mistake.chapter_name}
Re-Test Question: ${mistake.retest_question || mistake.mistake_summary}
Model Answer / Correct Concept: ${mistake.retest_answer_key || mistake.correct_concept}
Student's Re-Test Answer: ${trimmed}

Grade honestly. Pass the student ONLY if their answer demonstrates genuine mastery of the concept with accurate steps/facts (score >= 70).
Return ONLY valid JSON:
{
  "passed": true | false,
  "score": number (0 to 100),
  "feedback": "string (2-3 concise sentences)"
}`;
      const res = await model.generateContent(prompt);
      const parsed = parseJsonSafe<{ passed?: boolean; score?: number; feedback?: string }>(
        res.response.text(),
        {}
      );
      if (typeof parsed.passed === 'boolean') {
        passed = parsed.passed;
        score = Number(parsed.score ?? (passed ? 85 : 40));
        feedback =
          parsed.feedback ||
          (passed
            ? 'Concept solved accurately! Advancing to the next spaced re-test milestone.'
            : 'Some gaps remain. Review the model answer and retry in 3 days.');
      }
    } catch (err) {
      console.warn('Gemini re-test grading fallback:', err);
    }
  }

  // Heuristic / self-check fallback when offline or if Gemini did not return structured grade
  if (!feedback) {
    if (selfMarkedPass) {
      passed = true;
      score = 90;
      feedback = 'Self-verified re-test passed. Concept advanced in spaced repetition loop.';
    } else {
      const reference = `${mistake.retest_answer_key || ''} ${mistake.correct_concept || ''}`.toLowerCase();
      const keywords = reference
        .split(/\s+/)
        .map((w) => w.replace(/[^a-z0-9\u0900-\u097f]/g, ''))
        .filter((w) => w.length > 3);
      const matched = keywords.filter((kw) => trimmed.toLowerCase().includes(kw));
      const ratio = keywords.length > 0 ? matched.length / Math.min(8, keywords.length) : 0;
      passed = trimmed.length >= 25 && (ratio >= 0.35 || keywords.length === 0);
      score = passed ? 80 : 45;
      feedback = passed
        ? 'Good conceptual accuracy detected against the saved solution key. Advancing stage!'
        : `Your answer missed key points from the model concept: "${mistake.retest_answer_key || mistake.correct_concept}". Re-scheduled for another 3-Day Re-Test.`;
    }
  }

  const today = todayStr();
  let nextStage = mistake.stage;
  let nextStatus = mistake.status;
  let nextRetestDate = mistake.next_retest_date;
  let masteredAt = mistake.mastered_at;
  let xpAwarded = 0;

  if (passed) {
    if (mistake.stage === 0) {
      nextStage = 1;
      nextStatus = 'Pending 7-Day';
      nextRetestDate = addDaysToDate(today, 7);
      xpAwarded = 30;
      awardXP(
        xpAwarded,
        'Mistake Vault (3-Day Pass)',
        `Passed 3-Day Re-Test: ${mistake.subject_name} — ${mistake.chapter_name}`
      );
    } else {
      nextStage = 2;
      nextStatus = 'Mastered';
      nextRetestDate = today;
      masteredAt = new Date().toISOString();
      xpAwarded = 60;
      awardXP(
        xpAwarded,
        'Mistake Vault Mastered',
        `Mastered 7-Day Final Re-Test: ${mistake.subject_name} — ${mistake.chapter_name}`
      );
    }
  } else {
    nextStage = 0;
    nextStatus = 'Pending 3-Day';
    nextRetestDate = addDaysToDate(today, 3);
  }

  db.prepare(`
    UPDATE mistake_vault
    SET stage = ?,
        status = ?,
        next_retest_date = ?,
        attempts_count = attempts_count + 1,
        last_attempt_feedback = ?,
        mastered_at = ?
    WHERE id = ?
  `).run(nextStage, nextStatus, nextRetestDate, feedback, masteredAt, mistakeId);

  db.prepare(
    'INSERT INTO history_logs (event_date, category, title, details, reference_id) VALUES (?, ?, ?, ?, ?)'
  ).run(
    today,
    'AI Activity',
    `Mistake Vault Re-Test ${passed ? 'PASSED' : 'RETRY'} — ${mistake.subject_name}`,
    `${mistake.chapter_name}: ${nextStatus} (Next: ${nextStatus === 'Mastered' ? 'Cleared' : nextRetestDate})`,
    mistakeId
  );

  const updated = db.prepare('SELECT * FROM mistake_vault WHERE id = ?').get(mistakeId);
  return {
    ok: true,
    passed,
    score,
    feedback,
    xpAwarded,
    mistake: updated,
  };
}

export function getMistakeVaultSummary() {
  const today = todayStr();
  const items = db
    .prepare(
      `SELECT * FROM mistake_vault
       ORDER BY CASE WHEN status = 'Mastered' THEN 2 WHEN next_retest_date <= ? THEN 0 ELSE 1 END,
       next_retest_date ASC, id DESC`
    )
    .all(today) as any[];

  const dueToday = items.filter((i) => i.status !== 'Mastered' && i.next_retest_date <= today);
  const pending3Day = items.filter((i) => i.status === 'Pending 3-Day');
  const pending7Day = items.filter((i) => i.status === 'Pending 7-Day');
  const mastered = items.filter((i) => i.status === 'Mastered');

  return {
    today,
    stats: {
      total: items.length,
      dueTodayCount: dueToday.length,
      pending3DayCount: pending3Day.length,
      pending7DayCount: pending7Day.length,
      masteredCount: mastered.length,
    },
    items,
  };
}
