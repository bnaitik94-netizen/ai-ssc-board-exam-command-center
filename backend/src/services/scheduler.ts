import cron from 'node-cron';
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
