#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI SSC BOARD EXAM COMMAND CENTER — PART 2 BUILDER (build_part2.py)
Generates without cutting any line of code:
1. backend/src/services/gemini.ts     (Structured Gemini AI Mentor, Mission Generator, Image Verifier, Exam Evaluator)
2. backend/src/services/scheduler.ts  (Automated Morning Workflow, Deadline Checker, Recovery Engine, Weekend Exam Cron)
3. backend/src/server.ts              (Complete Express API Server, Multer Homework Storage, All 25+ Feature Endpoints)
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FILES: dict[str, str] = {}

# ==============================================================================
# 1. GEMINI AI SERVICE (backend/src/services/gemini.ts)
# ==============================================================================
FILES["backend/src/services/gemini.ts"] = r"""import fs from 'fs';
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

  const recentChapters = new Set(
    (context.previous_missions as any[]).slice(0, 3).map((m) => m.chapter_name)
  );

  const candidates = [
    ...context.in_progress_chapters,
    ...context.uncompleted_chapters,
  ].filter((c) => !recentChapters.has(c.chapter_name));

  const pool = candidates.length >= 3 ? candidates : [...context.in_progress_chapters, ...context.uncompleted_chapters];

  if (key && pool.length > 0) {
    try {
      const genAI = new GoogleGenerativeAI(key);
      const model = genAI.getGenerativeModel({ model: getModelName() });

      const prompt = `You are the Personal AI Study Mentor for ${context.student} preparing for the Maharashtra State Board (${context.class_level}) examination.
Generate 3 unique, high-impact daily study missions for date: ${dateStr}.

CRITICAL RULES:
1. Choose ONLY from the student's actual candidate chapters provided below. Never invent chapter names.
2. Never assign the exact same homework as previous_missions.
3. Include a balanced mix of subjects (e.g., Mathematics/Science + Language/Social Science).
4. Provide concrete textbook/board-pattern exercises and clear handwritten submission instructions.

Student Database Context:
${JSON.stringify({
  exam_date: context.exam_date,
  available_study_hours: context.available_study_hours,
  weak_topics: context.weak_subjects,
  previous_missions: context.previous_missions.slice(0, 6),
  candidate_chapters: pool.slice(0, 15),
}, null, 2)}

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
      if (Array.isArray(parsed) && parsed.length > 0) {
        return parsed.slice(0, 3);
      }
    } catch (err) {
      console.warn('Gemini generateDailyMissionsAI error, using syllabus-aware generator:', err);
    }
  }

  // Deterministic syllabus-backed mission builder if offline or API key not yet configured
  const daySeed = Number(dateStr.replace(/-/g, '')) || 1;
  const selected: any[] = [];
  for (let i = 0; i < Math.min(3, pool.length); i++) {
    const idx = (daySeed + i * 3) % pool.length;
    selected.push(pool[idx]);
  }

  return selected.map((ch, idx) => ({
    subject_id: ch.subject_id,
    subject_name: ch.subject_name,
    chapter_id: ch.id,
    chapter_name: ch.chapter_name,
    topic: `${ch.chapter_name} (${ch.pdf || 'Textbook'})`,
    task_description: `Master key concepts and solve ${idx === 0 ? 10 : 8} Maharashtra Board questions from ${ch.chapter_name}.`,
    detailed_instructions: `1. Study chapter "${ch.chapter_name}" from reference PDF (${ch.pdf || 'textbook'}).\n2. Write clean summary points, formulas/definitions in your notebook.\n3. Solve all ${idx === 0 ? 10 : 8} assigned questions below in your own handwriting and upload clear photos before tonight's deadline.`,
    learning_objectives: [
      `Complete conceptual understanding of ${ch.chapter_name}`,
      `Practice step-by-step Maharashtra SSC Board marking scheme answers`,
    ],
    required_questions: [
      `Q1. Write the core definitions, key points, or formulas from ${ch.chapter_name}.`,
      `Q2. Solve 4 short-answer / 2-mark textbook exercise questions from ${ch.chapter_name}.`,
      `Q3. Solve 3 application / 3-mark board-style questions from ${ch.chapter_name}.`,
      `Q4. Complete 1 long-answer / 4-mark question with neat diagram or steps.`,
    ],
    question_count: idx === 0 ? 10 : 8,
    estimated_minutes: idx === 0 ? 45 : 40,
    difficulty: idx === 0 ? 'Hard' : 'Medium',
    priority: idx === 0 ? 'Critical' : 'High',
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
  if (!key) {
    return {
      verification_status: 'Manual Review Required',
      is_relevant: 1,
      is_clear_image: 1,
      completion_percentage: 80,
      unanswered_questions: [],
      identified_mistakes: [],
      constructive_feedback:
        'Your handwritten homework images have been permanently saved to local storage. Configure your Gemini API key in Settings -> AI Settings for automatic AI handwriting inspection, or use the "Mark as Verified" button after self-checking.',
      recommended_corrections: [
        'Double-check your steps, units, and presentation against the textbook exercise solutions.',
      ],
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

    const prompt = `You are a strict, accurate Maharashtra SSC Class 10 Board Examiner inspecting handwritten homework photos.

Assigned Homework Details:
- Subject: ${homework.subject_name}
- Chapter: ${homework.chapter_name}
- Assignment Title: ${homework.title}
- Instructions: ${homework.instructions}
- Required Questions: ${homework.questions_json || 'See instructions'}

Inspection Rules:
1. Inspect the visible handwriting and mathematical/scientific/language answers in the uploaded image(s).
2. Do NOT mark "Verified Complete" if the image is blurry, blank, dark, or unrelated to the subject/chapter.
3. Estimate the honest completion percentage (0 to 100).
4. List any unanswered questions and visible conceptual/calculation/grammar mistakes.
5. Provide encouraging, specific feedback in English (and Marathi/Hindi where appropriate for language subjects).

Return ONLY valid JSON matching this exact structure:
{
  "verification_status": "Verified Complete" | "Partially Complete" | "Needs Correction" | "Manual Review Required",
  "is_relevant": 1 | 0,
  "is_clear_image": 1 | 0,
  "completion_percentage": number,
  "unanswered_questions": ["string"],
  "identified_mistakes": ["string"],
  "constructive_feedback": "string",
  "recommended_corrections": ["string"]
}`;

    const result = await model.generateContent([prompt, ...imageParts]);
    const rawText = result.response.text();
    const parsed = parseJsonSafe(rawText, {
      verification_status: 'Manual Review Required',
      is_relevant: 1,
      is_clear_image: 1,
      completion_percentage: 75,
      unanswered_questions: [],
      identified_mistakes: [],
      constructive_feedback: rawText.slice(0, 500),
      recommended_corrections: [],
    });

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
"""

# ==============================================================================
# 2. AUTOMATED WORKFLOW & SCHEDULER (backend/src/services/scheduler.ts)
# ==============================================================================
FILES["backend/src/services/scheduler.ts"] = r"""import cron from 'node-cron';
import { db } from '../db/database';
import {
  generateDailyMissionsAI,
  generateExaminationQuestionsAI,
} from './gemini';

export function todayStr(): string {
  return new Date().toISOString().split('T')[0];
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
    )?.setting_value || '22:00';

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

  db.prepare(
    'INSERT INTO notifications (category, title, message, action_route) VALUES (?, ?, ?, ?)'
  ).run(
    'AI Updates',
    `AI Daily Missions Ready (${dateStr})`,
    `${generated.length} personalized study missions have been generated from your syllabus.`,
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
    ).run(
      'Homework',
      title,
      description,
      '/homework'
    );
  } else if (existingPendingRecovery.recovery_level !== level) {
    db.prepare(`
      UPDATE recovery_missions
      SET recovery_level = ?, missed_homework_ids = ?, title = ?, description = ?,
          quiz_questions_json = ?, pending_recovery_minutes = ?, recovery_points = ?
      WHERE id = ?
    `).run(
      level,
      JSON.stringify(allMissed.map((m) => m.id)),
      title,
      description,
      JSON.stringify(quizQuestions),
      level * 25,
      level * 50,
      existingPendingRecovery.id
    );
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
    .run(
      examTitle,
      today,
      JSON.stringify(subjects),
      JSON.stringify(chapters),
      totalMarks
    );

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
    `${examTitle} (${totalMarks} Marks) is now available in the Examination Center.`,
    '/examinations'
  );
}

export async function runStartupWorkflowCheck(): Promise<void> {
  const today = todayStr();
  evaluateMissedHomeworkAndRecovery();
  await ensureDailyMissionsForDate(today, false);
  await ensureWeekendExamination();
  checkAndUnlockAchievements();
}

export function startAutomatedScheduler(): void {
  // 1. Every morning at 06:00 AM: Generate daily missions & check recovery
  cron.schedule('0 6 * * *', async () => {
    try {
      await runStartupWorkflowCheck();
    } catch (e) {
      console.error('Morning cron error:', e);
    }
  });

  // 2. Every night at 10:05 PM: Evaluate homework deadline & mark missed tasks
  cron.schedule('5 22 * * *', () => {
    try {
      evaluateMissedHomeworkAndRecovery();
    } catch (e) {
      console.error('Deadline cron error:', e);
    }
  });

  // 3. Every Saturday & Sunday at 07:00 AM: Generate comprehensive Weekly Board Exam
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
# 3. COMPLETE EXPRESS API SERVER (backend/src/server.ts)
# ==============================================================================
FILES["backend/src/server.ts"] = r"""import express from 'express';
import cors from 'cors';
import path from 'path';
import fs from 'fs';
import multer from 'multer';
import dotenv from 'dotenv';
import { db, initializeDatabase } from './db/database';
import { seedDatabase } from './db/seed';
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

    res.json({
      profile,
      activeClass,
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
  const verifications = db
    .prepare('SELECT * FROM ai_verifications ORDER BY id DESC')
    .all() as any[];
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
        constructive_feedback, recommended_corrections, raw_ai_response
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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

    res.json({ ok: true, submissionId, verification: aiVerification });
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

  res.json({ ok: true, evaluation });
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
  let tasks = db
    .prepare('SELECT * FROM study_planner_tasks ORDER BY plan_date ASC, start_time ASC')
    .all() as any[];

  if (tasks.filter((t) => t.plan_date === dateStr).length === 0) {
    const starterSchedule = [
      ['06:30', '08:00', '4. Math Part-1', '2. Quadratic Equations', 'Study', 'Morning Problem Solving Block'],
      ['08:15', '09:30', '6. Science Part-1', '2. Periodic Classification of Element', 'Revision', 'Concept Notes & Diagrams'],
      ['10:30', '17:30', 'School Hours', 'Dr. Radhakrishnan Vidyalaya, Sawalapur', 'School', 'Regular School Classes'],
      ['18:30', '20:00', '1. Marathi', '२. बोलतो मराठी...', 'Homework', 'Complete Daily AI Mission Homework'],
      ['20:30', '21:45', '8. Itihas', '१. इतिहासलेखन : पाश्चात्त्य परंपरा', 'Practice', 'Board PYQ Answer Writing'],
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
  res.json({ today: dateStr, tasks });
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
  res.json({ missions, homework, exams, sessions, revisions });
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
  await seedDatabase();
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
"""

def main():
    print("=" * 76)
    print("  AI SSC BOARD EXAM COMMAND CENTER - PART 2 BUILDER")
    print("=" * 76)

    for rel_path, content in FILES.items():
        full_path = os.path.join(BASE_DIR, rel_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content.lstrip("\n"))
        print(f"  [FILE] {rel_path}")

    print("=" * 76)
    print("  PART 2 COMPLETED WITHOUT CUTTING ANY LINE OF CODE!")
    print("  Next: Generate and run build_part3.py (UI Design System & Core Pages)")
    print("=" * 76)

if __name__ == "__main__":
    main()