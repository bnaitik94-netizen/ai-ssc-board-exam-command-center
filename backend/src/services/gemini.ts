import fs from 'fs';
import path from 'path';
import dotenv from 'dotenv';
import { GoogleGenerativeAI } from '@google/generative-ai';
import { db } from '../db/database';

dotenv.config({ path: path.resolve(__dirname, '../../../.env') });

export function getApiKey(): string {
  const row = db
    .prepare("SELECT setting_value FROM application_settings WHERE setting_key = 'gemini_api_key'")
    .get() as { setting_value: string } | undefined;
  if (
    row?.setting_value &&
    row.setting_value.trim() !== '' &&
    row.setting_value.trim() !== 'YOUR_GEMINI_API_KEY_HERE'
  ) {
    return row.setting_value.trim();
  }
  const envKey = (process.env.GEMINI_API_KEY || '').trim();
  return envKey !== 'YOUR_GEMINI_API_KEY_HERE' ? envKey : '';
}

export function getModelName(): string {
  const row = db
    .prepare("SELECT setting_value FROM application_settings WHERE setting_key = 'gemini_model'")
    .get() as { setting_value: string } | undefined;
  return row?.setting_value || process.env.GEMINI_MODEL || 'gemini-2.5-flash';
}

export function parseJsonSafe<T>(raw: string, fallback: T): T {
  try {
    const cleaned = raw.replace(/```json/gi, '').replace(/```/g, '').trim();
    return JSON.parse(cleaned) as T;
  } catch {
    const match = raw.match(/[\[{][\s\S]*[\]}]/);
    if (match) {
      try {
        return JSON.parse(match[0]) as T;
      } catch {
        return fallback;
      }
    }
    return fallback;
  }
}

export function buildStudentContext() {
  const profile = db.prepare('SELECT * FROM student_profile WHERE id = 1').get() as any;
  const activeClassRow = db
    .prepare("SELECT setting_value FROM application_settings WHERE setting_key = 'active_class'")
    .get() as { setting_value: string } | undefined;
  const activeClass = activeClassRow?.setting_value || profile?.class_name || 'semiClass10';

  const chapters = db
    .prepare(`
      SELECT c.*, s.name as subject_name
      FROM chapters c
      JOIN subjects s ON c.subject_id = s.id
      WHERE c.class_level = ?
      ORDER BY s.display_order ASC, c.chapter_number ASC
    `)
    .all(activeClass) as any[];

  const completedChapters = chapters
    .filter((c) => c.status === 'Fully Completed')
    .map((c) => ({
      id: c.id,
      subject_id: c.subject_id,
      subject_name: c.subject_name,
      chapter_name: c.title,
      pdf: c.pdf_filename,
    }));

  const inProgressChapters = chapters
    .filter((c) => c.status !== 'Not Started' && c.status !== 'Fully Completed')
    .map((c) => ({
      id: c.id,
      subject_id: c.subject_id,
      subject_name: c.subject_name,
      chapter_name: c.title,
      status: c.status,
      completion_percentage: c.completion_percentage,
      pdf: c.pdf_filename,
    }));

  const uncompletedChapters = chapters
    .filter((c) => c.status === 'Not Started')
    .map((c) => ({
      id: c.id,
      subject_id: c.subject_id,
      subject_name: c.subject_name,
      chapter_name: c.title,
      pdf: c.pdf_filename,
    }));

  const weakChapters = chapters
    .filter((c) => c.confidence_level <= 2)
    .map((c) => `${c.subject_name}: ${c.title}`);

  const previousMissions = db
    .prepare('SELECT mission_date, subject_name, chapter_name, topic, status FROM daily_missions ORDER BY id DESC LIMIT 12')
    .all();

  const pendingHomework = db
    .prepare("SELECT id, subject_name, chapter_name, title, submission_status, verification_status FROM homework_tasks WHERE verification_status != 'Verified Complete' ORDER BY id DESC LIMIT 10")
    .all();

  const testResults = db
    .prepare('SELECT exam_id, total_marks, obtained_marks, percentage, evaluated_at FROM test_results ORDER BY id DESC LIMIT 6')
    .all();

  return {
    student: profile?.name || 'Naitik Shyam Bobade',
    class_level: activeClass,
    board: profile?.board || 'Maharashtra State Board (SSC)',
    exam_date: profile?.exam_date || '2027-03-01T10:30:00',
    school_hours: `${profile?.school_start_time || '10:30'} to ${profile?.school_end_time || '17:30'}`,
    available_study_hours: profile?.daily_study_hours || 4.5,
    completed_chapters: completedChapters,
    in_progress_chapters: inProgressChapters,
    uncompleted_chapters: uncompletedChapters.slice(0, 30),
    weak_subjects: weakChapters,
    previous_missions: previousMissions,
    pending_homework: pendingHomework,
    test_results: testResults,
  };
}

export async function testGeminiConnection(): Promise<{ ok: boolean; model: string; message: string }> {
  const key = getApiKey();
  const modelName = getModelName();
  if (!key) {
    return {
      ok: false,
      model: modelName,
      message: 'Gemini API key is missing. Paste your key in Settings -> AI Settings or in the .env file.',
    };
  }
  try {
    const genAI = new GoogleGenerativeAI(key);
    const model = genAI.getGenerativeModel({ model: modelName });
    const response = await model.generateContent('Reply with the exact word: CONNECTED');
    const text = response.response.text().trim();
    return {
      ok: true,
      model: modelName,
      message: `Gemini API (${modelName}) verified successfully: ${text.slice(0, 40)}`,
    };
  } catch (err: any) {
    return {
      ok: false,
      model: modelName,
      message: err?.message || 'Failed to connect to Google Gemini API. Check your key or quota.',
    };
  }
}

export async function generateDailyMissionsAI(dateStr: string): Promise<any[]> {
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
        detailed_instructions: `Sunday Power Schedule Slot: ${slot.slotTag}
1. Study "${slot.ch.chapter_name}" from reference PDF (${slot.ch.pdf || 'textbook'}).
2. Solve all ${slot.qCount} questions in your notebook.
3. Remember: Live Online Class runs 6:00 PM – 9:00 PM (5:50 PM alert active). Upload homework photos before 10:45 PM.`,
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
      detailed_instructions: `Weekday Slot: ${slot.slotTag}
1. Open reference PDF (${slot.ch.pdf || 'textbook'}) for "${slot.ch.chapter_name}".
2. Solve all ${slot.qCount} questions in your notebook.
3. Upload clear handwritten photos before the 10:45 PM deadline.`,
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
}

export async function verifyHomeworkImagesAI(
  homework: {
    subject_name: string;
    chapter_name: string;
    title: string;
    instructions: string;
    questions_json?: string;
  },
  imageAbsolutePaths: string[]
) {
  const key = getApiKey();
  const defaultHandwritingEval = {
    overall_presentation_score: 0,
    neatness_legibility_score: 0,
    shirorekha_baseline_score: 0,
    margins_spacing_score: 0,
    board_presentation_score: 0,
    handwriting_tips: [] as string[],
  };

  if (!key) {
    return {
      verification_status: 'Manual Review Required',
      is_relevant: 1,
      is_clear_image: 1,
      completion_percentage: 80,
      unanswered_questions: [],
      identified_mistakes: [],
      constructive_feedback:
        'Your handwritten homework images have been permanently saved to local storage. Configure your Gemini API key in Settings -> AI Settings for automatic AI handwriting & /10 presentation scoring, or use "Mark Verified Complete" after self-checking.',
      recommended_corrections: [
        'Keep your left margin clean with question numbers outside the margin.',
        'Maintain straight Shirorekha lines for Marathi/Hindi and uniform spacing for English.',
      ],
      handwriting_evaluation: {
        overall_presentation_score: 7.5,
        neatness_legibility_score: 7.5,
        shirorekha_baseline_score: 7.5,
        margins_spacing_score: 7.5,
        board_presentation_score: 7.5,
        handwriting_tips: [
          'Configure Gemini API key in Settings to unlock live vision-based /10 handwriting grading.',
        ],
      },
    };
  }

  try {
    const genAI = new GoogleGenerativeAI(key);
    const model = genAI.getGenerativeModel({ model: getModelName() });

    const imageParts = imageAbsolutePaths.map((filePath) => {
      const ext = path.extname(filePath).toLowerCase();
      const mimeType =
        ext === '.png' ? 'image/png' : ext === '.webp' ? 'image/webp' : 'image/jpeg';
      const base64Data = fs.readFileSync(filePath).toString('base64');
      return {
        inlineData: {
          data: base64Data,
          mimeType,
        },
      };
    });

    const isHandwritingDrill =
      String(homework.chapter_name).toLowerCase().includes('handwriting') ||
      String(homework.title).toLowerCase().includes('handwriting');

    const prompt = `You are a strict, supportive Maharashtra SSC Class 10 Board Examiner inspecting handwritten homework photos.

Assigned Homework Details:
- Subject: ${homework.subject_name}
- Chapter: ${homework.chapter_name}
- Assignment Title: ${homework.title}
- Is 15-Minute Dedicated Handwriting Drill: ${isHandwritingDrill ? 'YES' : 'NO'}
- Instructions: ${homework.instructions}
- Required Questions: ${homework.questions_json || 'See instructions'}

Inspection Rules:
1. Inspect the visible handwriting and mathematical/scientific/language answers in the uploaded image(s).
2. Do NOT mark "Verified Complete" if the image is blurry, blank, dark, or unrelated to the subject/chapter.
3. Estimate the honest completion percentage (0 to 100).
4. Specifically evaluate the student's handwriting and Maharashtra SSC Board paper presentation out of 10 across four criteria:
   - neatness_legibility_score (0-10): Letter clarity, consistent size/slant, and clean corrections without messy scribbling.
   - shirorekha_baseline_score (0-10): Straight, continuous top Shirorekha alignment for Devanagari (Marathi/Hindi) words, or steady baseline alignment for English/Mathematics.
   - margins_spacing_score (0-10): Proper left/right margin discipline, question numbers placed cleanly in the left margin, and uniform spacing between words and lines.
   - board_presentation_score (0-10): Underlined headings/keywords, structured bullet points, boxed final answers (for Math/Science), and overall examiner readability.
   - overall_presentation_score (0-10): Overall weighted handwriting & presentation score out of 10.
5. Provide 2-3 specific, practical handwriting improvement tips based on what is actually visible on the page.

Return ONLY valid JSON matching this exact structure:
{
  "verification_status": "Verified Complete" | "Partially Complete" | "Needs Correction" | "Manual Review Required",
  "is_relevant": 1 | 0,
  "is_clear_image": 1 | 0,
  "completion_percentage": number,
  "unanswered_questions": ["string"],
  "identified_mistakes": ["string"],
  "constructive_feedback": "string",
  "recommended_corrections": ["string"],
  "handwriting_evaluation": {
    "overall_presentation_score": number,
    "neatness_legibility_score": number,
    "shirorekha_baseline_score": number,
    "margins_spacing_score": number,
    "board_presentation_score": number,
    "handwriting_tips": ["string", "string"]
  }
}`;

    const result = await model.generateContent([prompt, ...imageParts]);
    const rawText = result.response.text();
    const parsed = parseJsonSafe<any>(rawText, {
      verification_status: 'Manual Review Required',
      is_relevant: 1,
      is_clear_image: 1,
      completion_percentage: 75,
      unanswered_questions: [],
      identified_mistakes: [],
      constructive_feedback: rawText.slice(0, 500),
      recommended_corrections: [],
      handwriting_evaluation: defaultHandwritingEval,
    });

    if (!parsed.handwriting_evaluation) {
      parsed.handwriting_evaluation = defaultHandwritingEval;
    }

    return { ...parsed, raw_ai_response: rawText };
  } catch (err: any) {
    return {
      verification_status: 'Manual Review Required',
      is_relevant: 1,
      is_clear_image: 1,
      completion_percentage: 70,
      unanswered_questions: [],
      identified_mistakes: [],
      constructive_feedback: `Gemini image verification encountered an API error (${err?.message || 'Unknown error'}). Your images are safely saved; you can retry verification or review manually.`,
      recommended_corrections: [],
      handwriting_evaluation: defaultHandwritingEval,
    };
  }
}

export async function generateExaminationQuestionsAI(params: {
  title: string;
  subjects: string[];
  chapters: string[];
  totalMarks: number;
  difficulty: string;
  mcqCount?: number;
  shortCount?: number;
  longCount?: number;
}): Promise<any[]> {
  const key = getApiKey();
  const mcqCount = params.mcqCount ?? 5;
  const shortCount = params.shortCount ?? 5;
  const longCount = params.longCount ?? 3;

  if (key) {
    try {
      const genAI = new GoogleGenerativeAI(key);
      const model = genAI.getGenerativeModel({ model: getModelName() });

      const prompt = `You are a Maharashtra State Board (MSBSHSE) Class 10 Question Paper Setter.
Create a realistic board-pattern examination:
- Title: ${params.title}
- Subjects Covered: ${params.subjects.join(', ')}
- Chapters Covered: ${params.chapters.join(', ')}
- Total Marks: ${params.totalMarks}
- Difficulty: ${params.difficulty}
- Question Breakdown: Approx ${mcqCount} MCQs (1-2 marks each), ${shortCount} Short Answer/Numerical questions (2-3 marks each), and ${longCount} Long Answer/Application questions (4-5 marks each).

Note: Use Marathi script for Marathi/Itihas/Bhugol/Rajyashastra questions, Hindi script for Hindi questions, and English for English/Math/Science. Do not claim these are leaked official board questions.

Return ONLY a valid JSON array of question objects:
[
  {
    "subject_name": "string",
    "chapter_name": "string",
    "question_type": "MCQ" | "Short Answer" | "Long Answer" | "Numerical",
    "question_text": "string",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct_answer": "string",
    "marks": number,
    "explanation": "string",
    "difficulty": "Easy" | "Medium" | "Hard"
  }
]`;

      const res = await model.generateContent(prompt);
      const parsed = parseJsonSafe<any[]>(res.response.text(), []);
      if (Array.isArray(parsed) && parsed.length > 0) {
        return parsed;
      }
    } catch (err) {
      console.warn('Gemini generateExaminationQuestionsAI fallback:', err);
    }
  }

  // Syllabus-based fallback questions from Question Bank + completed chapters
  const dbQuestions = db
    .prepare('SELECT * FROM question_bank ORDER BY is_important DESC, id ASC LIMIT 12')
    .all() as any[];

  if (dbQuestions.length > 0) {
    return dbQuestions.map((q) => ({
      subject_name: q.subject_name,
      chapter_name: q.chapter_name,
      question_type: q.question_type,
      question_text: q.question_text,
      options: parseJsonSafe<string[]>(q.options_json, []),
      correct_answer: q.answer_text,
      marks: q.marks || 2,
      explanation: q.explanation,
      difficulty: q.difficulty || 'Medium',
    }));
  }

  return [
    {
      subject_name: params.subjects[0] || '4. Math Part-1',
      chapter_name: params.chapters[0] || '1. Linear Equations in Two Variables',
      question_type: 'MCQ',
      question_text: 'For simultaneous equations in variables x and y, if Dx = 49, Dy = -63, D = 7, then what is x?',
      options: ['7', '-7', '1/7', '-1/7'],
      correct_answer: '7',
      marks: 2,
      explanation: 'By Cramer’s Rule, x = Dx / D = 49 / 7 = 7.',
      difficulty: 'Easy',
    },
    {
      subject_name: params.subjects[1] || '6. Science Part-1',
      chapter_name: params.chapters[1] || '1. Gravitation',
      question_type: 'Short Answer',
      question_text: 'Explain why the value of acceleration due to gravity (g) is greater at the poles than at the equator.',
      options: [],
      correct_answer: 'The Earth is flattened at the poles and bulges at the equator. Since polar radius Rp < equatorial radius Re and g = GM/R², the value of g is higher at the poles.',
      marks: 3,
      explanation: 'State formula g = GM/R² and compare polar vs equatorial radius.',
      difficulty: 'Medium',
    },
  ];
}

export async function evaluateExaminationWithAI(
  exam: any,
  questions: any[],
  studentAnswers: Record<number, { student_answer: string; marked_for_review?: number }>
) {
  const key = getApiKey();
  const gradedQuestions: Array<{
    question_id: number;
    marks_obtained: number;
    is_correct: number;
    needs_manual_review: number;
    ai_feedback: string;
  }> = [];

  let obtainedMarks = 0;
  let correctCount = 0;
  let incorrectCount = 0;
  let unansweredCount = 0;
  const subjectMap: Record<string, { total: number; obtained: number }> = {};

  for (const q of questions) {
    const ansObj = studentAnswers[q.id];
    const rawAns = (ansObj?.student_answer || '').trim();
    const qMarks = Number(q.marks || 2);

    if (!subjectMap[q.subject_name]) {
      subjectMap[q.subject_name] = { total: 0, obtained: 0 };
    }
    subjectMap[q.subject_name].total += qMarks;

    if (!rawAns) {
      unansweredCount++;
      gradedQuestions.push({
        question_id: q.id,
        marks_obtained: 0,
        is_correct: 0,
        needs_manual_review: 0,
        ai_feedback: `Unanswered. Correct Answer: ${q.correct_answer}`,
      });
      continue;
    }

    if (q.question_type === 'MCQ') {
      const isRight =
        rawAns.toLowerCase() === String(q.correct_answer).trim().toLowerCase();
      const awarded = isRight ? qMarks : 0;
      if (isRight) correctCount++;
      else incorrectCount++;
      obtainedMarks += awarded;
      subjectMap[q.subject_name].obtained += awarded;
      gradedQuestions.push({
        question_id: q.id,
        marks_obtained: awarded,
        is_correct: isRight ? 1 : 0,
        needs_manual_review: 0,
        ai_feedback: isRight
          ? `Correct! ${q.explanation}`
          : `Incorrect. Expected "${q.correct_answer}". ${q.explanation}`,
      });
    } else {
      // Descriptive / Numerical heuristic + optional AI refinement
      const keywords = String(q.correct_answer)
        .toLowerCase()
        .split(/\s+/)
        .filter((w) => w.length > 3);
      const matched = keywords.filter((kw) => rawAns.toLowerCase().includes(kw));
      const ratio = keywords.length > 0 ? matched.length / keywords.length : 0.6;
      const awarded =
        ratio >= 0.55
          ? qMarks
          : ratio >= 0.25
          ? Math.max(0.5, +(qMarks * 0.5).toFixed(1))
          : 0;
      const isRight = awarded >= qMarks * 0.5;
      if (isRight) correctCount++;
      else incorrectCount++;
      obtainedMarks += awarded;
      subjectMap[q.subject_name].obtained += awarded;
      gradedQuestions.push({
        question_id: q.id,
        marks_obtained: awarded,
        is_correct: isRight ? 1 : 0,
        needs_manual_review: ratio > 0.15 && ratio < 0.55 ? 1 : 0,
        ai_feedback: `Awarded ${awarded}/${qMarks} marks. Model Solution: ${q.correct_answer}`,
      });
    }
  }

  const totalMarks = questions.reduce((acc, q) => acc + Number(q.marks || 2), 0) || exam.total_marks || 40;
  const percentage = totalMarks > 0 ? +((obtainedMarks / totalMarks) * 100).toFixed(1) : 0;

  const subjectBreakdown = Object.entries(subjectMap).map(([subject, vals]) => ({
    subject,
    total: vals.total,
    obtained: +vals.obtained.toFixed(1),
    percentage: vals.total > 0 ? Math.round((vals.obtained / vals.total) * 100) : 0,
  }));

  const weakConcepts = questions
    .filter((q) => {
      const g = gradedQuestions.find((gq) => gq.question_id === q.id);
      return !g || g.marks_obtained < Number(q.marks || 2) * 0.6;
    })
    .map((q) => `${q.subject_name} — ${q.chapter_name}`);

  let aiSummaryReport = `You scored ${obtainedMarks}/${totalMarks} (${percentage}%). ${
    percentage >= 80
      ? 'Excellent board-level performance! Keep revising formulas and writing formats.'
      : 'Focus on the flagged weak chapters and practice step-by-step board solutions.'
  }`;

  if (key) {
    try {
      const genAI = new GoogleGenerativeAI(key);
      const model = genAI.getGenerativeModel({ model: getModelName() });
      const res = await model.generateContent(
        `Provide a concise 3-sentence Maharashtra SSC Board Examiner feedback summary for a student who scored ${obtainedMarks}/${totalMarks} (${percentage}%). Subject breakdown: ${JSON.stringify(
          subjectBreakdown
        )}. Weak topics: ${weakConcepts.slice(0, 5).join(', ')}.`
      );
      aiSummaryReport = res.response.text().trim();
    } catch {
      // keep default summary
    }
  }

  return {
    totalMarks,
    obtainedMarks: +obtainedMarks.toFixed(1),
    percentage,
    correctCount,
    incorrectCount,
    unansweredCount,
    subjectBreakdown,
    weakConcepts: Array.from(new Set(weakConcepts)),
    improvementPlan: [
      'Revise incorrect and unanswered questions in the Revision Center.',
      'Solve 5 additional practice problems from weak chapters in the Question Bank.',
      'Ensure every descriptive answer includes textbook keywords and labeled diagrams.',
    ],
    aiSummaryReport,
    gradedQuestions,
  };
}

export async function generateWeeklyAnalyticsReportAI(analyticsData: any): Promise<string> {
  const key = getApiKey();
  if (!key) {
    return `Based on your stored progress (${analyticsData.syllabusCompletion}% syllabus completed, ${analyticsData.homeworkAccuracy}% homework verification rate, and ${analyticsData.avgExamPercentage}% average test score), prioritize completing in-progress chapters and maintaining your daily homework submission streak.`;
  }
  try {
    const genAI = new GoogleGenerativeAI(key);
    const model = genAI.getGenerativeModel({ model: getModelName() });
    const prompt = `You are a Maharashtra SSC Class 10 AI Study Mentor. Write a concise, data-driven weekly performance report (4-5 sentences) based strictly on these actual stored metrics:
${JSON.stringify(analyticsData, null, 2)}
Highlight strengths, weak subjects, and 2 actionable next steps for the coming week.`;
    const res = await model.generateContent(prompt);
    return res.response.text().trim();
  } catch {
    return `Your current syllabus completion is ${analyticsData.syllabusCompletion}% with an average exam score of ${analyticsData.avgExamPercentage}%. Dedicate extra revision blocks to your lowest-scoring subjects this week.`;
  }
}

export async function generateAdditionalQuestionsAI(params: {
  subject_name: string;
  chapter_name: string;
  question_type: string;
  difficulty: string;
  count?: number;
}): Promise<any[]> {
  const key = getApiKey();
  const count = params.count || 4;
  if (key) {
    try {
      const genAI = new GoogleGenerativeAI(key);
      const model = genAI.getGenerativeModel({ model: getModelName() });
      const prompt = `Generate ${count} Maharashtra SSC Board style practice questions for:
Subject: ${params.subject_name}
Chapter: ${params.chapter_name}
Question Type: ${params.question_type}
Difficulty: ${params.difficulty}

Return ONLY a valid JSON array:
[
  {
    "question_type": "${params.question_type}",
    "question_text": "string",
    "options": ["A", "B", "C", "D"] (or [] if not MCQ),
    "answer_text": "string",
    "explanation": "string",
    "marks": number,
    "difficulty": "${params.difficulty}"
  }
]`;
      const res = await model.generateContent(prompt);
      const parsed = parseJsonSafe<any[]>(res.response.text(), []);
      if (Array.isArray(parsed) && parsed.length > 0) return parsed;
    } catch (e) {
      console.warn('generateAdditionalQuestionsAI fallback:', e);
    }
  }

  return [
    {
      question_type: params.question_type || 'Short Answer',
      question_text: `[Board Practice] Explain the core concepts and solve a textbook application problem from "${params.chapter_name}" (${params.subject_name}).`,
      options: params.question_type === 'MCQ' ? ['Option A', 'Option B', 'Option C', 'Option D'] : [],
      answer_text: `Refer to textbook section for ${params.chapter_name} and write 3 structured points with formula/diagram.`,
      explanation: 'Maharashtra SSC step-wise marking awards marks for definition, formula/diagram, and final conclusion.',
      marks: params.question_type === 'MCQ' ? 1 : params.question_type === 'Long Answer' ? 4 : 2,
      difficulty: params.difficulty || 'Medium',
    },
  ];
}

export async function askMentorAI(
  userMessage: string,
  history: Array<{ role: string; content: string }>,
  attachmentAbsolutePath?: string
): Promise<string> {
  const key = getApiKey();
  const ctx = buildStudentContext();

  if (!key) {
    return `**[Gemini API Key Required for Live AI Chat]**\nPlease open **Settings -> AI Settings** (or edit \`.env\`) and paste your Google Gemini API key.\n\n**Your Live Study Snapshot:**\n- Active Syllabus: \`${ctx.class_level}\`\n- Completed Chapters: **${ctx.completed_chapters.length}**\n- In-Progress Chapters: **${ctx.in_progress_chapters.length}**\n- Pending Homework Tasks: **${ctx.pending_homework.length}**`;
  }

  try {
    const genAI = new GoogleGenerativeAI(key);
    const model = genAI.getGenerativeModel({ model: getModelName() });

    const parts: any[] = [
      `You are the Personal AI Study Mentor for ${ctx.student} (${ctx.class_level}, ${ctx.board}).
Student Syllabus & Preparation Context:
${JSON.stringify({
  exam_date: ctx.exam_date,
  completed_count: ctx.completed_chapters.length,
  in_progress: ctx.in_progress_chapters.slice(0, 8),
  weak_subjects: ctx.weak_subjects,
  pending_homework: ctx.pending_homework,
})}

Recent Conversation:
${history.slice(-6).map((h) => `${h.role.toUpperCase()}: ${h.content}`).join('\n')}

Student Message: ${userMessage}

Provide a clear, accurate, step-by-step Maharashtra SSC Board explanation. Use Marathi for Marathi/Itihas/Bhugol/Rajyashastra queries, Hindi for Hindi queries, and clear step-by-step working for Mathematics and Science.`,
    ];

    if (attachmentAbsolutePath && fs.existsSync(attachmentAbsolutePath)) {
      const ext = path.extname(attachmentAbsolutePath).toLowerCase();
      const mimeType =
        ext === '.pdf'
          ? 'application/pdf'
          : ext === '.png'
          ? 'image/png'
          : ext === '.webp'
          ? 'image/webp'
          : 'image/jpeg';
      parts.push({
        inlineData: {
          data: fs.readFileSync(attachmentAbsolutePath).toString('base64'),
          mimeType,
        },
      });
    }

    const res = await model.generateContent(parts);
    return res.response.text();
  } catch (err: any) {
    return `AI Mentor encountered an error: ${err?.message || 'Could not reach Gemini API.'}`;
  }
}
