#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI SSC BOARD EXAM COMMAND CENTER — SCHEDULE CUSTOMIZER (update_schedule.py)
Updates:
1. Morning Mission 01 (06:30 AM - 08:00 AM): Mathematics (Part-1 / Part-2)
2. Morning Mission 02 (08:15 AM - 09:30 AM): Science & Technology (Part-1 / Part-2)
3. School Hours Block (10:30 AM - 05:30 PM): Protected
4. Live Online Classes Block (06:00 PM - 09:00 PM): Protected
5. Night Mission 03 (09:15 PM - 10:15 PM): Languages (Marathi, English, Hindi) & Social Sciences (Itihas, Bhugol, Rajyashastra)
6. Daily Homework Deadline shifted to 22:45 (10:45 PM)
"""

import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ==============================================================================
# 1. UPDATED GEMINI AI MISSION GENERATOR (backend/src/services/gemini.ts)
# ==============================================================================
NEW_DAILY_MISSIONS_FN = r"""export async function generateDailyMissionsAI(dateStr: string): Promise<any[]> {
  const context = buildStudentContext();
  const key = getApiKey();

  const recentChapters = new Set(
    (context.previous_missions as any[]).slice(0, 3).map((m) => m.chapter_name)
  );

  const allCandidates = [
    ...context.in_progress_chapters,
    ...context.uncompleted_chapters,
  ].filter((c) => !recentChapters.has(c.chapter_name));

  const pool =
    allCandidates.length >= 3
      ? allCandidates
      : [...context.in_progress_chapters, ...context.uncompleted_chapters];

  // Split candidate pool into 3 strict time-slot buckets:
  // Slot 1 (06:30 - 08:00 AM): Mathematics
  const mathPool = pool.filter((c) =>
    String(c.subject_name).toLowerCase().includes('math')
  );

  // Slot 2 (08:15 - 09:30 AM): Science
  const sciencePool = pool.filter((c) =>
    String(c.subject_name).toLowerCase().includes('science')
  );

  // Slot 3 (09:15 - 10:15 PM, after 6-9 PM Live Classes): Languages & Social Sciences
  const eveningPool = pool.filter((c) => {
    const s = String(c.subject_name).toLowerCase();
    return !s.includes('math') && !s.includes('science');
  });

  if (key && pool.length > 0) {
    try {
      const genAI = new GoogleGenerativeAI(key);
      const model = genAI.getGenerativeModel({ model: getModelName() });

      const prompt = `You are the Personal AI Study Mentor for ${context.student} preparing for the Maharashtra State Board (${context.class_level}) examination.
Generate 3 unique daily study missions for date: ${dateStr} strictly following the student's daily routine:
- School Hours: 10:30 AM to 05:30 PM
- Live Online Tuition Classes: 06:00 PM to 09:00 PM

STRICT SLOT ASSIGNMENT RULES:
1. MISSION 1 (MORNING SLOT 06:30 AM - 08:00 AM, BEFORE SCHOOL): Must be selected ONLY from Mathematics candidate chapters. Prefix topic with "[Morning 06:30-08:00 AM] ".
2. MISSION 2 (MORNING SLOT 08:15 AM - 09:30 AM, BEFORE SCHOOL): Must be selected ONLY from Science candidate chapters. Prefix topic with "[Morning 08:15-09:30 AM] ".
3. MISSION 3 (NIGHT SLOT 09:15 PM - 10:15 PM, AFTER 6-9 PM LIVE CLASSES): Must be selected ONLY from Languages (Marathi, English, Hindi) or Social Sciences (Itihas, Bhugol, Rajyashastra). Prefix topic with "[Night 09:15-10:15 PM] ".

Candidate Chapters by Slot:
${JSON.stringify(
  {
    morning_slot_1_math: mathPool.slice(0, 6),
    morning_slot_2_science: sciencePool.slice(0, 6),
    night_slot_3_languages_social: eveningPool.slice(0, 10),
    previous_missions: context.previous_missions.slice(0, 6),
  },
  null,
  2
)}

Return ONLY a valid JSON array containing 3 mission objects in this exact schema:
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
      if (Array.isArray(parsed) && parsed.length === 3) {
        return parsed;
      }
    } catch (err) {
      console.warn('Gemini slot mission fallback triggered:', err);
    }
  }

  // Deterministic slot-locked fallback generator
  const daySeed = Number(dateStr.replace(/-/g, '')) || 1;
  const pickFrom = (arr: any[], offset: number) =>
    arr.length > 0 ? arr[(daySeed + offset) % arr.length] : pool[(daySeed + offset) % pool.length];

  const mMath = pickFrom(mathPool, 0);
  const mSci = pickFrom(sciencePool, 1);
  const mEve = pickFrom(eveningPool, 2);

  const slotConfigs = [
    {
      ch: mMath,
      slotTag: '[Morning 06:30–08:00 AM]',
      mins: 60,
      qCount: 10,
      diff: 'Hard',
      prio: 'Critical',
      desc: `Morning Math Block (Before 10:30 AM School): Solve 10 board-pattern problems from ${mMath?.chapter_name}.`,
    },
    {
      ch: mSci,
      slotTag: '[Morning 08:15–09:30 AM]',
      mins: 50,
      qCount: 8,
      diff: 'Hard',
      prio: 'Critical',
      desc: `Morning Science Block (Before 10:30 AM School): Master concepts, equations/diagrams & 8 questions from ${mSci?.chapter_name}.`,
    },
    {
      ch: mEve,
      slotTag: '[Night 09:15–10:15 PM]',
      mins: 45,
      qCount: 6,
      diff: 'Medium',
      prio: 'High',
      desc: `Post-Tuition Night Block (After 6–9 PM Live Class): Complete reading, grammar/brief answers for ${mEve?.chapter_name}.`,
    },
  ];

  return slotConfigs
    .filter((s) => Boolean(s.ch))
    .map((slot) => ({
      subject_id: slot.ch.subject_id,
      subject_name: slot.ch.subject_name,
      chapter_id: slot.ch.id,
      chapter_name: slot.ch.chapter_name,
      topic: `${slot.slotTag} ${slot.ch.chapter_name} (${slot.ch.pdf || 'Textbook'})`,
      task_description: slot.desc,
      detailed_instructions: `Scheduled Slot: ${slot.slotTag}\n1. Open reference PDF (${slot.ch.pdf || 'textbook'}) for "${slot.ch.chapter_name}".\n2. Complete all ${slot.qCount} assigned questions in your notebook.\n3. Upload clear handwritten photos before the 10:45 PM deadline (after your 6:00 PM–9:00 PM live class and Night Mission).`,
      learning_objectives: [
        `Complete ${slot.slotTag} target for ${slot.ch.chapter_name}`,
        `Write clean step-by-step Maharashtra SSC Board answers`,
      ],
      required_questions: [
        `Q1. Write key formulas, definitions, or summary points for ${slot.ch.chapter_name}.`,
        `Q2. Solve 3 two-mark textbook questions from ${slot.ch.chapter_name}.`,
        `Q3. Solve 2 three-mark board application questions from ${slot.ch.chapter_name}.`,
        `Q4. Complete 1 four-mark long-answer/diagram/writing skill question.`,
      ],
      question_count: slot.qCount,
      estimated_minutes: slot.mins,
      difficulty: slot.diff,
      priority: slot.prio,
    }));
}"""


def patch_gemini_service():
    gemini_path = os.path.join(BASE_DIR, "backend/src/services/gemini.ts")
    if not os.path.exists(gemini_path):
        print("[ERROR] backend/src/services/gemini.ts not found. Run build_part2.py first.")
        return

    with open(gemini_path, "r", encoding="utf-8") as f:
        content = f.read()

    pattern = re.compile(
        r"export async function generateDailyMissionsAI\(dateStr: string\): Promise<any\[\]> \{[\s\S]*?\n\}\n\nexport async function verifyHomeworkImagesAI",
        re.MULTILINE,
    )

    if pattern.search(content):
        updated = pattern.sub(
            NEW_DAILY_MISSIONS_FN + "\n\nexport async function verifyHomeworkImagesAI",
            content,
        )
        with open(gemini_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(updated)
        print("  [UPDATED] backend/src/services/gemini.ts (Morning Math/Science + Post-9PM Language/SST)")
    else:
        print("  [WARN] Could not locate generateDailyMissionsAI pattern in gemini.ts")


def patch_server_timetable():
    server_path = os.path.join(BASE_DIR, "backend/src/server.ts")
    if not os.path.exists(server_path):
        print("[ERROR] backend/src/server.ts not found. Run build_part2.py first.")
        return

    with open(server_path, "r", encoding="utf-8") as f:
        content = f.read()

    old_schedule_pattern = re.compile(
        r"const starterSchedule = \[[\s\S]*?\];",
        re.MULTILINE,
    )

    new_schedule = """const starterSchedule = [
      ['06:30', '08:00', '4. Math Part-1', '2. Quadratic Equations', 'Morning Mission 01', 'Morning Math Problem Solving (Before School)'],
      ['08:15', '09:30', '6. Science Part-1', '2. Periodic Classification of Element', 'Morning Mission 02', 'Morning Science Concepts & Numericals (Before School)'],
      ['10:30', '17:30', 'School Hours', 'Dr. Radhakrishnan Vidyalaya, Sawalapur', 'School', 'Regular School Classes (10:30 AM - 5:30 PM)'],
      ['18:00', '21:00', 'Live Online Classes', 'Online Tuition & Board Batch', 'Live Class', 'Live Online Classes (6:00 PM - 9:00 PM)'],
      ['21:15', '22:15', '1. Marathi / 8. Itihas', '२. बोलतो मराठी... / १. इतिहासलेखन', 'Night Mission 03', 'Evening Languages & Social Science + Homework Upload'],
    ];"""

    if old_schedule_pattern.search(content):
        content = old_schedule_pattern.sub(new_schedule, content)

    # Also update default deadline fallback from 22:00 to 22:45
    content = content.replace("|| '22:00'", "|| '22:45'")

    with open(server_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("  [UPDATED] backend/src/server.ts (Timetable with 6:00 PM - 9:00 PM Live Classes & 10:45 PM Deadline)")


def patch_scheduler_and_env():
    sched_path = os.path.join(BASE_DIR, "backend/src/services/scheduler.ts")
    if os.path.exists(sched_path):
        with open(sched_path, "r", encoding="utf-8") as f:
            sc = f.read()
        sc = sc.replace("|| '22:00'", "|| '22:45'")
        # Move nightly deadline check from 22:05 (10:05 PM) to 22:50 (10:50 PM)
        sc = sc.replace("cron.schedule('5 22 * * *'", "cron.schedule('50 22 * * *'")
        with open(sched_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(sc)
        print("  [UPDATED] backend/src/services/scheduler.ts (Nightly deadline cron moved to 10:50 PM)")

    seed_path = os.path.join(BASE_DIR, "backend/src/db/seed.ts")
    if os.path.exists(seed_path):
        with open(seed_path, "r", encoding="utf-8") as f:
            sd = f.read()
        sd = sd.replace("|| '22:00'", "|| '22:45'")
        with open(seed_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(sd)
        print("  [UPDATED] backend/src/db/seed.ts (Default homework deadline set to 22:45)")

    for env_file in [".env", ".env.example"]:
        p = os.path.join(BASE_DIR, env_file)
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                ec = f.read()
            ec = ec.replace("DAILY_HOMEWORK_DEADLINE=22:00", "DAILY_HOMEWORK_DEADLINE=22:45")
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(ec)
            print(f"  [UPDATED] {env_file} (DAILY_HOMEWORK_DEADLINE=22:45)")


def main():
    print("=" * 76)
    print("  APPLYING CUSTOM DAILY SCHEDULE (MORNING MATH/SCI + 6-9 PM LIVE CLASSES)")
    print("=" * 76)
    patch_gemini_service()
    patch_server_timetable()
    patch_scheduler_and_env()
    print("=" * 76)
    print("  SCHEDULE CUSTOMIZATION COMPLETE!")
    print("  1. Open http://localhost:3000/daily-mission and click:")
    print("     'Generate / Add New AI Mission' to see your slot-tagged missions.")
    print("  2. Open http://localhost:3000/planner to view your full daily timetable.")
    print("=" * 76)


if __name__ == "__main__":
    main()