#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI SSC BOARD EXAM COMMAND CENTER — SUNDAY FULL-DAY SCHEDULE & 5:50 PM LIVE CLASS REMINDER
Run:
    python update_sunday_and_liveclass.py

Upgrades without cutting any line of code:
1. backend/src/services/gemini.ts     -> Detects Sunday vs Weekday: generates 4 full-day missions on Sunday (when school is closed) and 3 slot-locked missions on Mon-Sat.
2. backend/src/services/scheduler.ts  -> Adds a daily 5:50 PM (17:50) cron job that triggers a Live Online Class reminder notification, and moves nightly deadline check to 10:50 PM.
3. backend/src/server.ts              -> Automatically builds either the Sunday Full-Day Timetable or the Weekday School+Tuition Timetable in Study Planner.
4. frontend/src/components/layout/Header.tsx -> Adds browser notification trigger at 5:50 PM + live status pill in the top bar between 5:45 PM and 9:00 PM.
5. frontend/src/pages/DashboardPage.tsx      -> Displays a prominent 5:50 PM Live Class Countdown / Active Live Class Banner (6:00 PM - 9:00 PM) and Sunday Power Mode badge.
"""

import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ==============================================================================
# 1. UPGRADE GEMINI MISSION GENERATOR (Weekday 3-Slot vs Sunday 4-Slot Full Day)
# ==============================================================================
NEW_GEMINI_MISSION_FN = r"""export async function generateDailyMissionsAI(dateStr: string): Promise<any[]> {
  const context = buildStudentContext();
  const key = getApiKey();

  const parsedDate = new Date(`${dateStr}T00:00:00`);
  const isSunday = parsedDate.getDay() === 0;

  const recentChapters = new Set(
    (context.previous_missions as any[]).slice(0, 4).map((m) => m.chapter_name)
  );

  const allCandidates = [
    ...context.in_progress_chapters,
    ...context.uncompleted_chapters,
  ].filter((c) => !recentChapters.has(c.chapter_name));

  const pool =
    allCandidates.length >= 4
      ? allCandidates
      : [...context.in_progress_chapters, ...context.uncompleted_chapters];

  const mathPool = pool.filter((c) =>
    String(c.subject_name).toLowerCase().includes('math')
  );
  const sciencePool = pool.filter((c) =>
    String(c.subject_name).toLowerCase().includes('science')
  );
  const socialPool = pool.filter((c) => {
    const s = String(c.subject_name).toLowerCase();
    return s.includes('itihas') || s.includes('bhugol') || s.includes('rajya') || s.includes('history') || s.includes('geo');
  });
  const langPool = pool.filter((c) => {
    const s = String(c.subject_name).toLowerCase();
    return s.includes('marathi') || s.includes('english') || s.includes('hindi');
  });
  const eveningPool = pool.filter((c) => {
    const s = String(c.subject_name).toLowerCase();
    return !s.includes('math') && !s.includes('science');
  });

  const targetCount = isSunday ? 4 : 3;

  if (key && pool.length > 0) {
    try {
      const genAI = new GoogleGenerativeAI(key);
      const model = genAI.getGenerativeModel({ model: getModelName() });

      const scheduleRules = isSunday
        ? `TODAY IS SUNDAY (${dateStr}) — SCHOOL IS CLOSED! The student has a Full-Day Study Schedule plus Live Online Classes from 6:00 PM to 9:00 PM:
1. MISSION 1 [Sunday Morning 07:00–09:00 AM]: Select ONLY from Mathematics. Prefix topic with "[Sunday 07:00-09:00 AM] ".
2. MISSION 2 [Sunday Midday 11:30 AM–01:00 PM, after Weekly Exam]: Select ONLY from Science. Prefix topic with "[Sunday 11:30 AM-01:00 PM] ".
3. MISSION 3 [Sunday Afternoon 02:30–04:30 PM]: Select ONLY from Social Sciences (Itihas, Bhugol, Rajyashastra). Prefix topic with "[Sunday 02:30-04:30 PM] ".
4. MISSION 4 [Sunday Night 09:15–10:15 PM, after 6:00-9:00 PM Live Online Classes]: Select ONLY from Languages (Marathi, English, Hindi). Prefix topic with "[Sunday Night 09:15-10:15 PM] ".`
        : `TODAY IS A SCHOOL DAY (${dateStr}) — School runs 10:30 AM to 5:30 PM and Live Online Classes run 6:00 PM to 9:00 PM:
1. MISSION 1 [Morning 06:30–08:00 AM, Before School]: Select ONLY from Mathematics. Prefix topic with "[Morning 06:30-08:00 AM] ".
2. MISSION 2 [Morning 08:15–09:30 AM, Before School]: Select ONLY from Science. Prefix topic with "[Morning 08:15-09:30 AM] ".
3. MISSION 3 [Night 09:15–10:15 PM, After 6:00-9:00 PM Live Online Classes]: Select ONLY from Languages or Social Sciences. Prefix topic with "[Night 09:15-10:15 PM] ".`;

      const prompt = `You are the Personal AI Study Mentor for ${context.student} preparing for the Maharashtra State Board (${context.class_level}) examination.
Generate ${targetCount} unique daily study missions for date: ${dateStr}.

${scheduleRules}

Candidate Chapters by Bucket:
${JSON.stringify(
  {
    math_candidates: mathPool.slice(0, 6),
    science_candidates: sciencePool.slice(0, 6),
    social_science_candidates: socialPool.slice(0, 6),
    language_candidates: langPool.slice(0, 6),
    previous_missions: context.previous_missions.slice(0, 6),
  },
  null,
  2
)}

Return ONLY a valid JSON array containing ${targetCount} mission objects in this exact schema:
[
  {
    "subject_id": number,
    "subject_name": "string",
    "chapter_id": number,
    "chapter_name": "string",
    "topic": "string",
    "task_description": "string",
    "detailed_instructions": "string",
    "learning_objectives": ["string", "string"],
    "required_questions": ["Q1...", "Q2...", "Q3..."],
    "question_count": number,
    "estimated_minutes": number,
    "difficulty": "Medium" | "Hard",
    "priority": "Critical" | "High"
  }
]`;

      const res = await model.generateContent(prompt);
      const parsed = parseJsonSafe<any[]>(res.response.text(), []);
      if (Array.isArray(parsed) && parsed.length >= 3) {
        return parsed.slice(0, targetCount);
      }
    } catch (err) {
      console.warn('Gemini schedule-aware mission fallback triggered:', err);
    }
  }

  // Deterministic syllabus-accurate fallback for Sunday (4 missions) vs Weekday (3 missions)
  const daySeed = Number(dateStr.replace(/-/g, '')) || 1;
  const pick = (arr: any[], offset: number) =>
    arr.length > 0 ? arr[(daySeed + offset) % arr.length] : pool[(daySeed + offset) % pool.length];

  const mMath = pick(mathPool, 0);
  const mSci = pick(sciencePool, 1);

  if (isSunday) {
    const mSoc = pick(socialPool.length > 0 ? socialPool : eveningPool, 2);
    const mLang = pick(langPool.length > 0 ? langPool : eveningPool, 3);

    const sundaySlots = [
      {
        ch: mMath,
        slotTag: '[Sunday 07:00–09:00 AM]',
        mins: 75,
        qCount: 12,
        diff: 'Hard',
        prio: 'Critical',
        desc: `Sunday Deep Math Block: Solve 12 board & HOTS problems from ${mMath?.chapter_name}.`,
      },
      {
        ch: mSci,
        slotTag: '[Sunday 11:30 AM–01:00 PM]',
        mins: 60,
        qCount: 10,
        diff: 'Hard',
        prio: 'Critical',
        desc: `Sunday Midday Science Block: Complete diagrams, numericals & 10 questions from ${mSci?.chapter_name}.`,
      },
      {
        ch: mSoc,
        slotTag: '[Sunday 02:30–04:30 PM]',
        mins: 60,
        qCount: 8,
        diff: 'Medium',
        prio: 'High',
        desc: `Sunday Afternoon Social Science Block: Answer 8 structured board questions from ${mSoc?.chapter_name}.`,
      },
      {
        ch: mLang,
        slotTag: '[Sunday Night 09:15–10:15 PM]',
        mins: 45,
        qCount: 6,
        diff: 'Medium',
        prio: 'High',
        desc: `Post-Live Class Language Block (After 6–9 PM Tuition): Grammar, appreciation & writing skills for ${mLang?.chapter_name}.`,
      },
    ];

    return sundaySlots
      .filter((s) => Boolean(s.ch))
      .map((slot) => ({
        subject_id: slot.ch.subject_id,
        subject_name: slot.ch.subject_name,
        chapter_id: slot.ch.id,
        chapter_name: slot.ch.chapter_name,
        topic: `${slot.slotTag} ${slot.ch.chapter_name} (${slot.ch.pdf || 'Textbook'})`,
        task_description: slot.desc,
        detailed_instructions: `Sunday Power Schedule Slot: ${slot.slotTag}\n1. Study "${slot.ch.chapter_name}" from reference PDF (${slot.ch.pdf || 'textbook'}).\n2. Solve all ${slot.qCount} questions in your notebook.\n3. Remember: Live Online Class runs 6:00 PM – 9:00 PM (5:50 PM alert active). Upload homework photos before 10:45 PM.`,
        learning_objectives: [
          `Master ${slot.ch.chapter_name} during Sunday full-day prep`,
          `Complete board-level answer writing & diagrams`,
        ],
        required_questions: [
          `Q1. Write key definitions, formulas, or summary points for ${slot.ch.chapter_name}.`,
          `Q2. Solve 4 two-mark textbook exercise questions from ${slot.ch.chapter_name}.`,
          `Q3. Solve 3 three-mark application questions from ${slot.ch.chapter_name}.`,
          `Q4. Solve 1 four-mark long-answer/diagram/writing question.`,
        ],
        question_count: slot.qCount,
        estimated_minutes: slot.mins,
        difficulty: slot.diff,
        priority: slot.prio,
      }));
  }

  // Monday - Saturday (3 Missions around 10:30 AM - 5:30 PM School & 6:00 PM - 9:00 PM Live Class)
  const mEve = pick(eveningPool, 2);
  const weekdaySlots = [
    {
      ch: mMath,
      slotTag: '[Morning 06:30–08:00 AM]',
      mins: 60,
      qCount: 10,
      diff: 'Hard',
      prio: 'Critical',
      desc: `Morning Math Block (Before 10:30 AM School): Solve 10 board problems from ${mMath?.chapter_name}.`,
    },
    {
      ch: mSci,
      slotTag: '[Morning 08:15–09:30 AM]',
      mins: 50,
      qCount: 8,
      diff: 'Hard',
      prio: 'Critical',
      desc: `Morning Science Block (Before 10:30 AM School): Master equations, diagrams & 8 questions from ${mSci?.chapter_name}.`,
    },
    {
      ch: mEve,
      slotTag: '[Night 09:15–10:15 PM]',
      mins: 45,
      qCount: 6,
      diff: 'Medium',
      prio: 'High',
      desc: `Post-Tuition Night Block (After 6–9 PM Live Class): Complete exercises & brief answers for ${mEve?.chapter_name}.`,
    },
  ];

  return weekdaySlots
    .filter((s) => Boolean(s.ch))
    .map((slot) => ({
      subject_id: slot.ch.subject_id,
      subject_name: slot.ch.subject_name,
      chapter_id: slot.ch.id,
      chapter_name: slot.ch.chapter_name,
      topic: `${slot.slotTag} ${slot.ch.chapter_name} (${slot.ch.pdf || 'Textbook'})`,
      task_description: slot.desc,
      detailed_instructions: `Weekday Slot: ${slot.slotTag}\n1. Open reference PDF (${slot.ch.pdf || 'textbook'}) for "${slot.ch.chapter_name}".\n2. Solve all ${slot.qCount} questions in your notebook.\n3. Upload clear handwritten photos before the 10:45 PM deadline.`,
      learning_objectives: [
        `Complete ${slot.slotTag} target for ${slot.ch.chapter_name}`,
        `Write step-by-step Maharashtra SSC Board answers`,
      ],
      required_questions: [
        `Q1. Write key formulas, definitions, or summary points for ${slot.ch.chapter_name}.`,
        `Q2. Solve 3 two-mark textbook questions from ${slot.ch.chapter_name}.`,
        `Q3. Solve 2 three-mark board application questions from ${slot.ch.chapter_name}.`,
        `Q4. Complete 1 four-mark long-answer/writing skill question.`,
      ],
      question_count: slot.qCount,
      estimated_minutes: slot.mins,
      difficulty: slot.diff,
      priority: slot.prio,
    }));
}"""

# ==============================================================================
# 2. COMPLETE UPDATED SCHEDULER WITH 5:50 PM LIVE CLASS REMINDER (scheduler.ts)
# ==============================================================================
UPDATED_SCHEDULER_TS = r"""import cron from 'node-cron';
import { db } from '../db/database';
import {
  generateDailyMissionsAI,
  generateExaminationQuestionsAI,
} from './gemini';

export function todayStr(): string {
  return new Date().toISOString().split('T')[0];
}

export function triggerLiveClassReminder(): void {
  const today = todayStr();
  const title = `5:50 PM Live Class Reminder (${today})`;
  const existing = db
    .prepare('SELECT id FROM notifications WHERE title = ?')
    .get(title);
  if (existing) return;

  db.prepare(
    'INSERT INTO notifications (category, title, message, action_route) VALUES (?, ?, ?, ?)'
  ).run(
    'System',
    title,
    'Your Live Online Class starts in 10 minutes (6:00 PM – 9:00 PM). Wrap up your current task, keep your notebook & pen ready, and join on time! Night Mission unlocks at 9:15 PM.',
    '/planner'
  );

  db.prepare(
    'INSERT INTO history_logs (event_date, category, title, details) VALUES (?, ?, ?, ?)'
  ).run(
    today,
    'Study Sessions',
    '5:50 PM Live Online Class Alert Triggered',
    'Scheduled Live Online Tuition Block: 06:00 PM to 09:00 PM'
  );
}

export function awardXP(amount: number, sourceType: string, description: string): void {
  if (amount <= 0) return;
  const today = todayStr();
  db.prepare(
    'INSERT INTO xp_ledger (event_date, source_type, description, xp_amount) VALUES (?, ?, ?, ?)'
  ).run(today, sourceType, description, amount);

  const act = db.prepare('SELECT * FROM daily_activity WHERE activity_date = ?').get(today);
  if (act) {
    db.prepare('UPDATE daily_activity SET xp_earned = xp_earned + ? WHERE activity_date = ?').run(
      amount,
      today
    );
  } else {
    db.prepare(
      'INSERT INTO daily_activity (activity_date, xp_earned, streak_maintained) VALUES (?, ?, 1)'
    ).run(today, amount);
  }

  checkAndUnlockAchievements();
}

export function checkAndUnlockAchievements(): void {
  const missionsDone =
    (
      db
        .prepare("SELECT COUNT(*) as c FROM daily_missions WHERE status = 'Completed'")
        .get() as any
    )?.c || 0;
  const hwVerified =
    (
      db
        .prepare(
          "SELECT COUNT(*) as c FROM homework_tasks WHERE verification_status = 'Verified Complete'"
        )
        .get() as any
    )?.c || 0;
  const streak =
    (db.prepare('SELECT current_streak FROM streaks WHERE id = 1').get() as any)
      ?.current_streak || 1;
  const revisionsDone =
    (
      db
        .prepare("SELECT COUNT(*) as c FROM revision_schedule WHERE status = 'Completed'")
        .get() as any
    )?.c || 0;
  const bestExam =
    (db.prepare('SELECT MAX(percentage) as p FROM test_results').get() as any)?.p || 0;

  const activeClass =
    (
      db
        .prepare(
          "SELECT setting_value FROM application_settings WHERE setting_key = 'active_class'"
        )
        .get() as any
    )?.setting_value || 'semiClass10';

  const allChapters = db
    .prepare(
      'SELECT c.*, s.name as subject_name FROM chapters c JOIN subjects s ON c.subject_id = s.id WHERE c.class_level = ?'
    )
    .all(activeClass) as any[];

  const mathChaps = allChapters.filter((c) => c.subject_name.toLowerCase().includes('math'));
  const mathDone = mathChaps.filter((c) => c.status === 'Fully Completed').length;
  const mathPct = mathChaps.length > 0 ? (mathDone / mathChaps.length) * 100 : 0;

  const sciChaps = allChapters.filter((c) => c.subject_name.toLowerCase().includes('science'));
  const sciDone = sciChaps.filter((c) => c.status === 'Fully Completed').length;
  const sciPct = sciChaps.length > 0 ? (sciDone / sciChaps.length) * 100 : 0;

  const totalDone = allChapters.filter((c) => c.status === 'Fully Completed').length;
  const fullPct = allChapters.length > 0 ? (totalDone / allChapters.length) * 100 : 0;

  const unlock = (code: string) => {
    const row = db
      .prepare('SELECT * FROM achievements WHERE code = ? AND is_unlocked = 0')
      .get(code) as any;
    if (row) {
      db.prepare(
        'UPDATE achievements SET is_unlocked = 1, unlocked_at = CURRENT_TIMESTAMP WHERE code = ?'
      ).run(code);
      db.prepare(
        'INSERT INTO xp_ledger (event_date, source_type, description, xp_amount) VALUES (?, ?, ?, ?)'
      ).run(todayStr(), 'Achievement', `Unlocked: ${row.title}`, row.xp_reward || 100);
      db.prepare(
        'INSERT INTO notifications (category, title, message, action_route) VALUES (?, ?, ?, ?)'
      ).run(
        'Achievements',
        `Achievement Unlocked: ${row.title}`,
        `Congratulations! You unlocked "${row.title}" and earned +${row.xp_reward} XP.`,
        '/achievements'
      );
      db.prepare(
        'INSERT INTO history_logs (event_date, category, title, details) VALUES (?, ?, ?, ?)'
      ).run(
        todayStr(),
        'Achievement History',
        `Unlocked ${row.title}`,
        `${row.description} (+${row.xp_reward} XP)`
      );
    }
  };

  if (missionsDone >= 1) unlock('FIRST_MISSION');
  if (streak >= 3) unlock('STREAK_3');
  if (streak >= 7) unlock('STREAK_7');
  if (streak >= 30) unlock('STREAK_30');
  if (hwVerified >= 7) unlock('PERFECT_HW_WEEK');
  if (mathPct >= 50) unlock('MATH_MASTER');
  if (sciPct >= 50) unlock('SCIENCE_SPECIALIST');
  if (revisionsDone >= 10) unlock('REVISION_CHAMPION');
  if (bestExam >= 80) unlock('WEEKLY_WINNER');
  if (fullPct >= 100) unlock('FULL_SYLLABUS');
}

export async function ensureDailyMissionsForDate(
  dateStr: string,
  forceRegenerate = false
): Promise<any[]> {
  const existing = db
    .prepare('SELECT * FROM daily_missions WHERE mission_date = ? AND is_recovery = 0')
    .all(dateStr);

  if (existing.length > 0 && !forceRegenerate) {
    return existing;
  }

  const deadlineSetting =
    (
      db
        .prepare(
          "SELECT setting_value FROM application_settings WHERE setting_key = 'homework_deadline'"
        )
        .get() as any
    )?.setting_value || '22:45';

  const generated = await generateDailyMissionsAI(dateStr);
  const existingCount = existing.length;

  generated.forEach((m: any, idx: number) => {
    const code = `MISSION-0${existingCount + idx + 1}`;
    const deadline = `${dateStr} ${deadlineSetting}`;

    const res = db
      .prepare(`
        INSERT INTO daily_missions (
          mission_date, mission_code, subject_id, subject_name, chapter_id, chapter_name,
          topic, task_description, detailed_instructions, learning_objectives, required_questions,
          question_count, estimated_minutes, difficulty, priority, deadline, status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending')
      `)
      .run(
        dateStr,
        code,
        m.subject_id || 1,
        m.subject_name,
        m.chapter_id || 1,
        m.chapter_name,
        m.topic || m.chapter_name,
        m.task_description,
        m.detailed_instructions,
        JSON.stringify(m.learning_objectives || []),
        JSON.stringify(m.required_questions || []),
        m.question_count || 10,
        m.estimated_minutes || 45,
        m.difficulty || 'Medium',
        m.priority || 'High',
        deadline
      );

    const missionId = res.lastInsertRowid;

    db.prepare(`
      INSERT INTO homework_tasks (
        mission_id, assigned_date, subject_id, subject_name, chapter_id, chapter_name,
        title, instructions, questions_json, expected_pages, deadline, submission_status, verification_status
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 2, ?, 'Not Submitted', 'Not Submitted')
    `).run(
      missionId,
      dateStr,
      m.subject_id || 1,
      m.subject_name,
      m.chapter_id || 1,
      m.chapter_name,
      m.task_description,
      m.detailed_instructions,
      JSON.stringify(m.required_questions || []),
      deadline
    );
  });

  const act = db.prepare('SELECT * FROM daily_activity WHERE activity_date = ?').get(dateStr);
  if (!act) {
    db.prepare(
      'INSERT INTO daily_activity (activity_date, missions_assigned) VALUES (?, ?)'
    ).run(dateStr, generated.length);
  }

  const isSunday = new Date(`${dateStr}T00:00:00`).getDay() === 0;
  db.prepare(
    'INSERT INTO notifications (category, title, message, action_route) VALUES (?, ?, ?, ?)'
  ).run(
    'AI Updates',
    isSunday
      ? `Sunday Full-Day Power Missions Ready (${dateStr})`
      : `AI Daily Missions Ready (${dateStr})`,
    `${generated.length} schedule-aligned missions generated (${
      isSunday ? 'Sunday Full-Day Mode + 6-9 PM Live Class' : 'Morning Math/Sci + 6-9 PM Live Class + Night Slot'
    }).`,
    '/daily-mission'
  );

  db.prepare(
    'INSERT INTO history_logs (event_date, category, title, details) VALUES (?, ?, ?, ?)'
  ).run(
    dateStr,
    'Daily Missions',
    `Generated ${generated.length} Missions for ${dateStr}`,
    generated.map((g: any) => `${g.subject_name}: ${g.chapter_name}`).join(' | ')
  );

  return db
    .prepare('SELECT * FROM daily_missions WHERE mission_date = ? ORDER BY id ASC')
    .all(dateStr);
}

export function evaluateMissedHomeworkAndRecovery(): void {
  const today = todayStr();
  const overdueTasks = db
    .prepare(`
      SELECT * FROM homework_tasks
      WHERE assigned_date < ? AND submission_status = 'Not Submitted'
    `)
    .all(today) as any[];

  if (overdueTasks.length > 0) {
    overdueTasks.forEach((task) => {
      db.prepare(
        "UPDATE homework_tasks SET submission_status = 'Missed', verification_status = 'Missed' WHERE id = ?"
      ).run(task.id);
      if (task.mission_id) {
        db.prepare("UPDATE daily_missions SET status = 'Missed' WHERE id = ?").run(
          task.mission_id
        );
      }
    });
  }

  const allMissed = db
    .prepare("SELECT * FROM homework_tasks WHERE submission_status = 'Missed'")
    .all() as any[];

  if (allMissed.length === 0) return;

  const existingPendingRecovery = db
    .prepare("SELECT * FROM recovery_missions WHERE status = 'Pending'")
    .get() as any;

  const level = allMissed.length >= 3 ? 3 : allMissed.length === 2 ? 2 : 1;
  const quizQuestions = allMissed.slice(0, level === 1 ? 5 : 10).map((m, idx) => ({
    qNum: idx + 1,
    question: `Revision Check (${m.subject_name} - ${m.chapter_name}): State the key concept or formula and solve 1 core problem from this missed assignment.`,
  }));

  const title =
    level === 1
      ? 'Level 1 Recovery: 1 Missed Assignment + 5-Question Quiz'
      : level === 2
      ? 'Level 2 Recovery: 2 Missed Assignments + 10-Question Mixed Quiz'
      : 'Level 3 Structured Recovery Plan: Prioritized Multi-Day Concept Recovery';

  const description =
    level === 1
      ? 'Complete your 1 pending homework assignment and finish the 5-question rapid revision check.'
      : level === 2
      ? 'Complete both pending homework assignments and finish the 10-question mixed revision quiz.'
      : `You have ${allMissed.length} missed assignments. Complete the highest-weightage missed tasks across the next 3 days + 1 short 20-minute guided revision session.`;

  if (!existingPendingRecovery) {
    db.prepare(`
      INSERT INTO recovery_missions (
        assigned_date, recovery_level, missed_homework_ids, title, description,
        quiz_questions_json, pending_recovery_minutes, recovery_points, completion_percentage, status
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, 'Pending')
    `).run(
      today,
      level,
      JSON.stringify(allMissed.map((m) => m.id)),
      title,
      description,
      JSON.stringify(quizQuestions),
      level * 25,
      level * 50
    );

    db.prepare(
      'INSERT INTO notifications (category, title, message, action_route) VALUES (?, ?, ?, ?)'
    ).run('Homework', title, description, '/homework');
  }
}

export async function ensureWeekendExamination(): Promise<void> {
  const now = new Date();
  const dayOfWeek = now.getDay(); // 0 = Sunday, 6 = Saturday
  const today = todayStr();

  const existingExams = db
    .prepare('SELECT COUNT(*) as c FROM weekly_examinations')
    .get() as { c: number };

  const shouldCreateStarter = !existingExams || existingExams.c === 0;
  const isWeekend = dayOfWeek === 0 || dayOfWeek === 6;

  if (!shouldCreateStarter && !isWeekend) return;

  const alreadyToday = db
    .prepare('SELECT id FROM weekly_examinations WHERE scheduled_date = ?')
    .get(today);
  if (alreadyToday) return;

  const activeClass =
    (
      db
        .prepare(
          "SELECT setting_value FROM application_settings WHERE setting_key = 'active_class'"
        )
        .get() as any
    )?.setting_value || 'semiClass10';

  const completedChaps = db
    .prepare(`
      SELECT c.title as chapter_name, s.name as subject_name
      FROM chapters c
      JOIN subjects s ON c.subject_id = s.id
      WHERE c.class_level = ? AND c.status IN ('Fully Completed', 'Revision Completed', 'Test Completed', 'Learning')
      ORDER BY s.display_order ASC
    `)
    .all(activeClass) as any[];

  const subjects = Array.from(new Set(completedChaps.map((c) => c.subject_name)));
  const chapters = completedChaps.map((c) => c.chapter_name);

  const examTitle = `Weekly Board Examination — ${today} (All Completed Syllabus)`;
  const questions = await generateExaminationQuestionsAI({
    title: examTitle,
    subjects: subjects.length > 0 ? subjects : ['4. Math Part-1', '6. Science Part-1', '8. Itihas'],
    chapters: chapters.length > 0 ? chapters : ['1. Linear Equations in Two Variables', '1. Gravitation'],
    totalMarks: 40,
    difficulty: 'Board Standard',
  });

  const totalMarks = questions.reduce((sum, q) => sum + Number(q.marks || 2), 0) || 40;

  const examInsert = db
    .prepare(`
      INSERT INTO weekly_examinations (
        exam_type, title, scheduled_date, subjects_json, chapters_json,
        total_marks, duration_minutes, difficulty, status, instructions
      ) VALUES (
        'Weekly Examination', ?, ?, ?, ?, ?, 60, 'Board Standard', 'Available',
        'Attempt all questions according to the Maharashtra SSC Board marking scheme. Answers are auto-saved.'
      )
    `)
    .run(examTitle, today, JSON.stringify(subjects), JSON.stringify(chapters), totalMarks);

  const examId = examInsert.lastInsertRowid;
  questions.forEach((q, idx) => {
    db.prepare(`
      INSERT INTO examination_questions (
        exam_id, question_number, subject_name, chapter_name, question_type,
        question_text, options_json, correct_answer, marks, explanation, difficulty
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `).run(
      examId,
      idx + 1,
      q.subject_name,
      q.chapter_name,
      q.question_type || 'Short Answer',
      q.question_text,
      JSON.stringify(q.options || []),
      q.correct_answer,
      q.marks || 2,
      q.explanation || '',
      q.difficulty || 'Medium'
    );
  });

  db.prepare(
    'INSERT INTO notifications (category, title, message, action_route) VALUES (?, ?, ?, ?)'
  ).run(
    'Examinations',
    'Weekly Board Examination Ready',
    `${examTitle} (${totalMarks} Marks) is scheduled for your 09:30 AM – 11:00 AM Sunday Exam Block.`,
    '/examinations'
  );
}

export async function runStartupWorkflowCheck(): Promise<void> {
  const today = todayStr();
  evaluateMissedHomeworkAndRecovery();
  await ensureDailyMissionsForDate(today, false);
  await ensureWeekendExamination();
  checkAndUnlockAchievements();

  // If server starts between 5:45 PM and 8:55 PM, ensure today's 5:50 PM live class alert is logged
  const hr = new Date().getHours();
  const min = new Date().getMinutes();
  if ((hr === 17 && min >= 45) || (hr >= 18 && hr < 21)) {
    triggerLiveClassReminder();
  }
}

export function startAutomatedScheduler(): void {
  // 1. Every morning at 06:00 AM: Generate daily missions (Sunday 4-mission or Weekday 3-mission)
  cron.schedule('0 6 * * *', async () => {
    try {
      await runStartupWorkflowCheck();
    } catch (e) {
      console.error('Morning cron error:', e);
    }
  });

  // 2. Every evening at 05:50 PM (17:50): Trigger 10-minute Live Online Class Reminder (6:00 PM - 9:00 PM)
  cron.schedule('50 17 * * *', () => {
    try {
      triggerLiveClassReminder();
    } catch (e) {
      console.error('5:50 PM Live Class reminder cron error:', e);
    }
  });

  // 3. Every night at 10:50 PM (22:50): Evaluate 10:45 PM homework deadline & mark missed tasks
  cron.schedule('50 22 * * *', () => {
    try {
      evaluateMissedHomeworkAndRecovery();
    } catch (e) {
      console.error('Deadline cron error:', e);
    }
  });

  // 4. Every Saturday & Sunday at 07:00 AM: Generate comprehensive Weekly Board Exam
  cron.schedule('0 7 * * 0,6', async () => {
    try {
      await ensureWeekendExamination();
    } catch (e) {
      console.error('Weekend exam cron error:', e);
    }
  });
}
"""

# ==============================================================================
# 3. UPDATED HEADER WITH 5:50 PM BROWSER NOTIFICATION & LIVE CLASS PILL
# ==============================================================================
UPDATED_HEADER_TSX = r"""import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate, Link } from 'react-router-dom';
import {
  Search,
  Bell,
  Bot,
  Sun,
  Moon,
  ChevronRight,
  User,
  Settings,
  Database,
  CheckCheck,
  Flame,
  Radio,
} from 'lucide-react';
import { useApp } from '../../context/AppContext';
import { CountdownCard } from '../common/CountdownCard';
import { api } from '../../services/api';

const ROUTE_TITLES: Record<string, string> = {
  '/dashboard': 'Command Center Dashboard',
  '/daily-mission': 'AI Daily Mission',
  '/homework': 'My Homework & AI Verification',
  '/syllabus': 'Maharashtra SSC Syllabus Tracker',
  '/planner': 'AI Study Planner',
  '/calendar': 'Smart Study Calendar',
  '/study-sessions': 'Focus Study Sessions',
  '/examinations': 'Weekly Board Examinations',
  '/mock-tests': 'Custom Mock Tests',
  '/question-bank': 'SSC Question Bank',
  '/ai-mentor': 'Personal AI Study Mentor',
  '/analytics': 'AI Performance Analytics',
  '/weakness-analysis': 'Weakness & Mistake Analysis',
  '/revision': 'Spaced Repetition Revision Center',
  '/streaks': 'Daily Streak & Activity Heatmap',
  '/rewards': 'XP & Level Progression',
  '/achievements': 'Achievements & Badges',
  '/leaderboard': 'Personal Milestone Leaderboard',
  '/history': 'Complete Preparation History',
  '/notifications': 'Notifications Center',
  '/settings': 'Personal & System Settings',
};

export const Header: React.FC = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const {
    theme,
    toggleTheme,
    sidebarCollapsed,
    profile,
    dashboard,
    notifications,
    unreadCount,
    refreshAll,
  } = useApp();

  const [searchQuery, setSearchQuery] = useState('');
  const [notifOpen, setNotifOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const [liveClassState, setLiveClassState] = useState<'none' | 'upcoming' | 'active'>('none');
  const [minsToClass, setMinsToClass] = useState<number>(10);

  const pageTitle = ROUTE_TITLES[location.pathname] || 'SSC Command Center';
  const streakDays = dashboard?.streak?.current_streak || 1;

  // Check time every 20 seconds for 5:50 PM Browser Notification & 6:00-9:00 PM Live Class status
  useEffect(() => {
    if ('Notification' in window && Notification.permission === 'default') {
      Notification.requestPermission().catch(() => {});
    }

    const checkLiveClassTime = () => {
      const now = new Date();
      const h = now.getHours();
      const m = now.getMinutes();
      const todayKey = `ssc_live_alert_${now.toISOString().split('T')[0]}`;

      if (h === 17 && m >= 45) {
        setLiveClassState('upcoming');
        setMinsToClass(60 - m);
        if (m >= 50 && !localStorage.getItem(todayKey)) {
          localStorage.setItem(todayKey, 'shown');
          if ('Notification' in window && Notification.permission === 'granted') {
            new Notification('5:50 PM Reminder: Live Online Class in 10 Mins!', {
              body: 'Your 6:00 PM – 9:00 PM Live Online Tuition Class starts in 10 minutes. Get your notebook ready!',
            });
          }
          refreshAll();
        }
      } else if (h >= 18 && h < 21) {
        setLiveClassState('active');
      } else {
        setLiveClassState('none');
      }
    };

    checkLiveClassTime();
    const interval = setInterval(checkLiveClassTime, 20000);
    return () => clearInterval(interval);
  }, [refreshAll]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;
    navigate(`/syllabus?q=${encodeURIComponent(searchQuery.trim())}`);
  };

  const handleMarkAllRead = async () => {
    await api.markAllNotificationsRead();
    await refreshAll();
  };

  const handleQuickBackup = async () => {
    await api.createBackup();
    setProfileOpen(false);
    alert('SQLite Database backup created successfully in backend/backups!');
  };

  return (
    <header
      className={`fixed top-0 right-0 h-16 z-20 bg-white/95 dark:bg-[#171F30]/95 backdrop-blur border-b border-[#E7EBF2] dark:border-[#2A364F] px-6 flex items-center justify-between transition-all duration-200 ${
        sidebarCollapsed ? 'left-[76px]' : 'left-[256px]'
      }`}
    >
      {/* Left: Breadcrumbs & Current Page */}
      <div className="flex items-center gap-2 text-xs">
        <Link
          to="/dashboard"
          className="text-[#758197] dark:text-slate-400 hover:text-[#356DF3] font-medium"
        >
          SSC Command Center
        </Link>
        <ChevronRight className="w-3.5 h-3.5 text-[#758197]" />
        <span className="font-bold text-sm text-[#172033] dark:text-white">{pageTitle}</span>
      </div>

      {/* Center: Live Class Status Pill OR Quick Search */}
      {liveClassState !== 'none' ? (
        <Link
          to="/planner"
          className={`flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-extrabold animate-pulse ${
            liveClassState === 'upcoming'
              ? 'bg-[#E9A23B]/20 text-[#E9A23B] border border-[#E9A23B]/40'
              : 'bg-[#E45B64]/15 text-[#E45B64] border border-[#E45B64]/30'
          }`}
        >
          <Radio className="w-4 h-4" />
          <span>
            {liveClassState === 'upcoming'
              ? `5:50 PM ALERT: Live Online Class starts in ${minsToClass}m (6:00–9:00 PM)`
              : 'LIVE ONLINE CLASS IN PROGRESS (6:00 PM – 9:00 PM)'}
          </span>
        </Link>
      ) : (
        <form onSubmit={handleSearch} className="hidden xl:flex items-center w-72 relative">
          <Search className="w-4 h-4 text-[#758197] absolute left-3 pointer-events-none" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search chapter, PDF (e.g. 10mar_1)..."
            className="w-full pl-9 pr-3 py-1.5 text-xs rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] text-[#172033] dark:text-white focus:outline-none focus:border-[#356DF3]"
          />
        </form>
      )}

      {/* Right: Countdown Badge, Streak, Notifications, AI Shortcut, Theme, Profile */}
      <div className="flex items-center gap-3">
        <CountdownCard compact />

        <Link
          to="/streaks"
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#E9A23B]/15 text-[#E9A23B] text-xs font-bold"
          title="Current Study Streak"
        >
          <Flame className="w-4 h-4 fill-current" />
          <span>{streakDays}d</span>
        </Link>

        <Link
          to="/ai-mentor"
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#356DF3] text-white text-xs font-semibold hover:bg-[#356DF3]/90 transition"
        >
          <Bot className="w-4 h-4" />
          <span className="hidden lg:inline">Ask AI Mentor</span>
        </Link>

        {/* Notification Bell Dropdown */}
        <div className="relative">
          <button
            onClick={() => {
              setNotifOpen(!notifOpen);
              setProfileOpen(false);
            }}
            className="relative p-2 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] text-[#172033] dark:text-slate-200 hover:border-[#356DF3]"
          >
            <Bell className="w-4 h-4" />
            {unreadCount > 0 && (
              <span className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-[#E45B64] text-white text-[10px] font-bold flex items-center justify-center">
                {unreadCount > 9 ? '9+' : unreadCount}
              </span>
            )}
          </button>

          {notifOpen && (
            <div className="absolute right-0 mt-2 w-80 bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl shadow-xl p-3 z-50">
              <div className="flex items-center justify-between pb-2 mb-2 border-b border-[#E7EBF2] dark:border-[#2A364F]">
                <span className="text-xs font-bold text-[#172033] dark:text-white">
                  Notifications ({unreadCount} unread)
                </span>
                <button
                  onClick={handleMarkAllRead}
                  className="text-[11px] text-[#356DF3] hover:underline flex items-center gap-1"
                >
                  <CheckCheck className="w-3.5 h-3.5" /> Mark all read
                </button>
              </div>
              <div className="max-h-72 overflow-y-auto space-y-2">
                {notifications.slice(0, 6).map((n) => (
                  <div
                    key={n.id}
                    onClick={() => {
                      setNotifOpen(false);
                      navigate(n.action_route || '/notifications');
                    }}
                    className={`p-2.5 rounded-xl cursor-pointer text-xs transition ${
                      n.is_read
                        ? 'bg-[#F6F8FC]/60 dark:bg-[#202B40]/40 text-[#758197]'
                        : 'bg-[#356DF3]/10 dark:bg-[#356DF3]/20 text-[#172033] dark:text-white font-medium'
                    }`}
                  >
                    <div className="font-bold text-xs">{n.title}</div>
                    <div className="text-[11px] mt-0.5 line-clamp-2">{n.message}</div>
                  </div>
                ))}
              </div>
              <Link
                to="/notifications"
                onClick={() => setNotifOpen(false)}
                className="block text-center text-xs font-semibold text-[#356DF3] pt-2 mt-2 border-t border-[#E7EBF2] dark:border-[#2A364F]"
              >
                View All Notifications
              </Link>
            </div>
          )}
        </div>

        {/* Theme Toggle */}
        <button
          onClick={toggleTheme}
          title={theme === 'light' ? 'Switch to Dark Mode' : 'Switch to Light Mode'}
          className="p-2 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] text-[#172033] dark:text-slate-200 hover:border-[#356DF3]"
        >
          {theme === 'light' ? <Moon className="w-4 h-4" /> : <Sun className="w-4 h-4" />}
        </button>

        {/* Profile Dropdown */}
        <div className="relative">
          <button
            onClick={() => {
              setProfileOpen(!profileOpen);
              setNotifOpen(false);
            }}
            className="flex items-center gap-2 pl-2 pr-3 py-1 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
          >
            <div className="w-7 h-7 rounded-full bg-[#356DF3] text-white text-xs font-bold flex items-center justify-center">
              {(profile?.name || 'NB')
                .split(' ')
                .map((n) => n[0])
                .join('')
                .slice(0, 2)}
            </div>
            <span className="text-xs font-bold text-[#172033] dark:text-white hidden md:inline">
              {profile?.name?.split(' ')[0] || 'Naitik'}
            </span>
          </button>

          {profileOpen && (
            <div className="absolute right-0 mt-2 w-56 bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl shadow-xl p-2 z-50 text-xs">
              <div className="px-3 py-2 border-b border-[#E7EBF2] dark:border-[#2A364F]">
                <div className="font-bold text-[#172033] dark:text-white">
                  {profile?.name || 'Naitik Shyam Bobade'}
                </div>
                <div className="text-[11px] text-[#758197]">
                  Target: {profile?.target_percentage || 95}% SSC Board
                </div>
              </div>
              <Link
                to="/settings"
                onClick={() => setProfileOpen(false)}
                className="flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-[#F6F8FC] dark:hover:bg-[#202B40] mt-1"
              >
                <User className="w-4 h-4 text-[#356DF3]" /> My Profile & Class Settings
              </Link>
              <Link
                to="/settings"
                onClick={() => setProfileOpen(false)}
                className="flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-[#F6F8FC] dark:hover:bg-[#202B40]"
              >
                <Settings className="w-4 h-4 text-[#16A477]" /> Gemini AI Settings
              </Link>
              <button
                onClick={handleQuickBackup}
                className="w-full flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-[#F6F8FC] dark:hover:bg-[#202B40] text-left"
              >
                <Database className="w-4 h-4 text-[#E9A23B]" /> Backup SQLite Database
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};
"""


def patch_gemini_file():
    gemini_path = os.path.join(BASE_DIR, "backend/src/services/gemini.ts")
    if not os.path.exists(gemini_path):
        print("[ERROR] backend/src/services/gemini.ts not found.")
        return

    with open(gemini_path, "r", encoding="utf-8") as f:
        content = f.read()

    pattern = re.compile(
        r"export async function generateDailyMissionsAI\(dateStr: string\): Promise<any\[\]> \{[\s\S]*?\n\}\n\nexport async function verifyHomeworkImagesAI",
        re.MULTILINE,
    )
    if pattern.search(content):
        content = pattern.sub(
            NEW_GEMINI_MISSION_FN + "\n\nexport async function verifyHomeworkImagesAI",
            content,
        )
        with open(gemini_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("  [UPDATED] backend/src/services/gemini.ts (Sunday 4-Mission Full-Day + Weekday 3-Mission Generator)")


def patch_scheduler_file():
    sched_path = os.path.join(BASE_DIR, "backend/src/services/scheduler.ts")
    with open(sched_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(UPDATED_SCHEDULER_TS.lstrip("\n"))
    print("  [UPDATED] backend/src/services/scheduler.ts (Added 5:50 PM Live Class Cron + Startup Alert Check)")


def patch_server_planner():
    server_path = os.path.join(BASE_DIR, "backend/src/server.ts")
    if not os.path.exists(server_path):
        print("[ERROR] backend/src/server.ts not found.")
        return

    with open(server_path, "r", encoding="utf-8") as f:
        content = f.read()

    planner_block_pattern = re.compile(
        r"app\.get\('/api/planner', \(req, res\) => \{[\s\S]*?res\.json\(\{ today: dateStr, tasks \}\);\n\}\);",
        re.MULTILINE,
    )

    new_planner_route = r"""app.get('/api/planner', (req, res) => {
  const dateStr = (req.query.date as string) || todayStr();
  const isSunday = new Date(`${dateStr}T00:00:00`).getDay() === 0;
  let tasks = db
    .prepare('SELECT * FROM study_planner_tasks ORDER BY plan_date ASC, start_time ASC')
    .all() as any[];

  if (tasks.filter((t) => t.plan_date === dateStr).length === 0) {
    const starterSchedule = isSunday
      ? [
          ['07:00', '09:00', '4. Math Part-1 / 5. Math Part-2', 'Sunday Mission 01', 'Sunday Deep Study', 'Sunday Morning Math HOTS & Board Problem Solving'],
          ['09:30', '11:00', 'All Completed Syllabus', 'Weekly Board Examination', 'Examination', 'Sunday Timed Weekly Board Examination (40/80 Marks)'],
          ['11:30', '13:00', '6. Science Part-1 / 7. Science Part-2', 'Sunday Mission 02', 'Sunday Deep Study', 'Sunday Midday Science Diagrams, Equations & Numericals'],
          ['14:30', '16:30', '8. Itihas / 9. Bhugol / 10. Rajyashastra', 'Sunday Mission 03', 'Sunday Deep Study', 'Sunday Afternoon Social Science Map & Long Answers'],
          ['16:30', '17:50', 'Spaced Repetition', 'Revision & Weak Topics', 'Revision', 'Late Afternoon Flashcard & Mistake Review'],
          ['17:50', '18:00', 'Live Class Prep', '5:50 PM Reminder Alert', 'Reminder', '10-Minute Prep Before 6:00 PM Live Online Class'],
          ['18:00', '21:00', 'Live Online Classes', 'Online Tuition & Test Series', 'Live Class', 'Live Online Classes (6:00 PM - 9:00 PM)'],
          ['21:15', '22:15', '1. Marathi / 2. English / 3. Hindi', 'Sunday Mission 04', 'Homework', 'Sunday Night Languages Writing Skills & Homework Photo Upload'],
        ]
      : [
          ['06:30', '08:00', '4. Math Part-1 / 5. Math Part-2', 'Morning Mission 01', 'Study', 'Morning Math Problem Solving (Before 10:30 AM School)'],
          ['08:15', '09:30', '6. Science Part-1 / 7. Science Part-2', 'Morning Mission 02', 'Study', 'Morning Science Concepts & Numericals (Before School)'],
          ['10:30', '17:30', 'School Hours', 'Dr. Radhakrishnan Vidyalaya, Sawalapur', 'School', 'Regular School Hours (10:30 AM - 5:30 PM)'],
          ['17:50', '18:00', 'Live Class Prep', '5:50 PM Reminder Alert', 'Reminder', '10-Minute Prep Before 6:00 PM Live Online Class'],
          ['18:00', '21:00', 'Live Online Classes', 'Online Tuition & Board Batch', 'Live Class', 'Live Online Classes (6:00 PM - 9:00 PM)'],
          ['21:15', '22:15', 'Languages & Social Science', 'Night Mission 03', 'Homework', 'Post-Class Night Study & Handwritten Homework Upload'],
        ];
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
  res.json({ today: dateStr, isSunday, tasks });
});"""

    if planner_block_pattern.search(content):
        content = planner_block_pattern.sub(new_planner_route, content)
        with open(server_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("  [UPDATED] backend/src/server.ts (Sunday Full-Day Timetable vs Weekday School+Tuition Timetable)")


def patch_header_and_dashboard():
    header_path = os.path.join(BASE_DIR, "frontend/src/components/layout/Header.tsx")
    with open(header_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(UPDATED_HEADER_TSX.lstrip("\n"))
    print("  [UPDATED] frontend/src/components/layout/Header.tsx (5:50 PM Browser Notification & Live Class Pill)")

    dash_path = os.path.join(BASE_DIR, "frontend/src/pages/DashboardPage.tsx")
    if os.path.exists(dash_path):
        with open(dash_path, "r", encoding="utf-8") as f:
            dc = f.read()

        banner_snippet = r"""      {/* Prominent Board Exam Countdown */}
      <CountdownCard />

      {/* Live Online Class (6:00 PM - 9:00 PM) & Sunday Full-Day Schedule Banner */}
      <div className="bg-gradient-to-r from-[#356DF3]/10 via-[#6366F1]/10 to-[#16A477]/10 border border-[#356DF3]/25 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-xl bg-[#356DF3] text-white">
            <Clock className="w-5 h-5" />
          </div>
          <div>
            <div className="text-xs font-extrabold text-[#356DF3] dark:text-[#5A8CFF] uppercase tracking-wider">
              {new Date().getDay() === 0
                ? 'SUNDAY FULL-DAY POWER SCHEDULE ACTIVE (SCHOOL CLOSED)'
                : 'WEEKDAY SCHOOL (10:30–5:30) + LIVE CLASS SCHEDULE ACTIVE'}
            </div>
            <div className="text-xs text-[#172033] dark:text-slate-200 mt-0.5">
              {new Date().getHours() === 17 && new Date().getMinutes() >= 45
                ? '5:50 PM REMINDER: Your Live Online Class (6:00 PM – 9:00 PM) starts in a few minutes! Get your notebook ready.'
                : new Date().getHours() >= 18 && new Date().getHours() < 21
                ? 'LIVE ONLINE CLASS IN PROGRESS (6:00 PM – 9:00 PM) • Night Mission unlocks at 9:15 PM (Deadline: 10:45 PM).'
                : '5:50 PM Live Class Reminder is armed • Live Online Classes: 6:00 PM – 9:00 PM • Night Mission: 9:15 PM – 10:15 PM.'}
            </div>
          </div>
        </div>
        <Link
          to="/planner"
          className="px-3.5 py-2 rounded-xl bg-[#356DF3] text-white text-xs font-bold hover:bg-[#356DF3]/90 shrink-0"
        >
          View Full Timetable
        </Link>
      </div>"""

        if "SUNDAY FULL-DAY POWER SCHEDULE ACTIVE" not in dc:
            dc = dc.replace(
                "      {/* Prominent Board Exam Countdown */}\n      <CountdownCard />",
                banner_snippet,
            )
            with open(dash_path, "w", encoding="utf-8", newline="\n") as f:
                f.write(dc)
            print("  [UPDATED] frontend/src/pages/DashboardPage.tsx (Live Class & Sunday Schedule Banner added)")


def main():
    print("=" * 76)
    print("  INSTALLING SUNDAY FULL-DAY SCHEDULE & 5:50 PM LIVE CLASS REMINDER")
    print("=" * 76)
    patch_gemini_file()
    patch_scheduler_file()
    patch_server_planner()
    patch_header_and_dashboard()
    print("=" * 76)
    print("  UPGRADE COMPLETE!")
    print("  - On Sundays: Generates 4 Full-Day Missions + Weekly Exam Block (No School).")
    print("  - Every Day at 5:50 PM: Triggers a Browser Notification + Dashboard Alert")
    print("    for your 6:00 PM - 9:00 PM Live Online Classes.")
    print("=" * 76)


if __name__ == "__main__":
    main()