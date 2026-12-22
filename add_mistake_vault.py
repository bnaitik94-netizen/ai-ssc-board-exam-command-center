#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI SSC BOARD EXAM COMMAND CENTER — AUTOMATED MISTAKE VAULT & 3-DAY / 7-DAY RE-TEST LOOP
Run:
    python add_mistake_vault.py

What this script generates/updates without cutting any line of code:
1. backend/src/services/mistakeVault.ts -> New SQLite `mistake_vault` schema, auto-capture hooks for Homework Verification & Weekly Exams, Gemini AI re-test question generator & grader, and 3-day -> 7-day -> Mastered scheduler.
2. backend/src/server.ts                -> Initializes `mistake_vault` on startup, wires auto-logging into `POST /api/homework/:id/submit` and `POST /api/examinations/:id/submit`, and exposes `/api/mistake-vault` CRUD + Re-Test endpoints.
3. frontend/src/services/api.ts         -> Adds Mistake Vault API client methods.
4. frontend/src/pages/MistakeVaultPage.tsx -> Complete desktop Mistake Vault UI with Due Today alerts, 3-Day/7-Day/Mastered filters, Manual Mistake logger, and interactive Hint-Free AI Re-Test Runner modal.
5. frontend/src/components/layout/Sidebar.tsx, Header.tsx & App.tsx -> Registers `/mistake-vault` under INTELLIGENCE navigation.
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ==============================================================================
# 1. NEW BACKEND SERVICE: backend/src/services/mistakeVault.ts
# ==============================================================================
MISTAKE_VAULT_SERVICE_TS = r"""import { GoogleGenerativeAI } from '@google/generative-ai';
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
"""

# ==============================================================================
# 2. NEW FRONTEND PAGE: frontend/src/pages/MistakeVaultPage.tsx
# ==============================================================================
MISTAKE_VAULT_PAGE_TSX = r"""import React, { useState, useEffect } from 'react';
import {
  ShieldAlert,
  CheckCircle2,
  Clock,
  Sparkles,
  Plus,
  Trash2,
  RotateCcw,
  Eye,
  EyeOff,
  X,
  Award,
  AlertCircle,
} from 'lucide-react';
import { api } from '../services/api';
import { useApp } from '../context/AppContext';

interface MistakeItem {
  id: number;
  source_type: string;
  subject_name: string;
  chapter_name: string;
  mistake_summary: string;
  correct_concept: string;
  retest_question: string;
  retest_answer_key: string;
  stage: number;
  status: 'Pending 3-Day' | 'Pending 7-Day' | 'Mastered';
  logged_date: string;
  next_retest_date: string;
  attempts_count: number;
  last_attempt_feedback: string;
  mastered_at: string | null;
}

export const MistakeVaultPage: React.FC = () => {
  const { refreshAll } = useApp();
  const [today, setToday] = useState<string>(new Date().toISOString().split('T')[0]);
  const [items, setItems] = useState<MistakeItem[]>([]);
  const [stats, setStats] = useState({
    total: 0,
    dueTodayCount: 0,
    pending3DayCount: 0,
    pending7DayCount: 0,
    masteredCount: 0,
  });
  const [activeTab, setActiveTab] = useState<string>('All Active');
  const [subjectFilter, setSubjectFilter] = useState<string>('All');

  // Manual Entry Modal
  const [showAddModal, setShowAddModal] = useState<boolean>(false);
  const [newSubject, setNewSubject] = useState<string>('4. Math Part-1');
  const [newChapter, setNewChapter] = useState<string>('2. Quadratic Equations');
  const [newSummary, setNewSummary] = useState<string>('');
  const [newConcept, setNewConcept] = useState<string>('');

  // Interactive Re-Test Modal
  const [activeRetest, setActiveRetest] = useState<MistakeItem | null>(null);
  const [loadingQuestion, setLoadingQuestion] = useState<boolean>(false);
  const [studentAnswer, setStudentAnswer] = useState<string>('');
  const [showHint, setShowHint] = useState<boolean>(false);
  const [submitting, setSubmitting] = useState<boolean>(false);
  const [retestResult, setRetestResult] = useState<{
    passed: boolean;
    score: number;
    feedback: string;
    xpAwarded: number;
    nextStatus: string;
    nextDate: string;
  } | null>(null);

  const loadVault = async () => {
    const res = await api.getMistakeVault();
    setToday(res.today || new Date().toISOString().split('T')[0]);
    setItems(res.items || []);
    setStats(
      res.stats || {
        total: 0,
        dueTodayCount: 0,
        pending3DayCount: 0,
        pending7DayCount: 0,
        masteredCount: 0,
      }
    );
  };

  useEffect(() => {
    loadVault();
  }, []);

  const handleManualAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newSummary.trim()) return;
    await api.addManualMistake({
      subject_name: newSubject,
      chapter_name: newChapter,
      mistake_summary: newSummary.trim(),
      correct_concept: newConcept.trim(),
    });
    setNewSummary('');
    setNewConcept('');
    setShowAddModal(false);
    await loadVault();
    await refreshAll();
  };

  const handleOpenRetest = async (item: MistakeItem) => {
    setActiveRetest(item);
    setStudentAnswer('');
    setShowHint(false);
    setRetestResult(null);
    setLoadingQuestion(true);
    try {
      const updated = await api.prepareMistakeRetest(item.id);
      if (updated?.mistake) {
        setActiveRetest(updated.mistake);
      }
    } finally {
      setLoadingQuestion(false);
    }
  };

  const handleSubmitRetest = async (selfMarkedPass = false) => {
    if (!activeRetest || !studentAnswer.trim()) return;
    setSubmitting(true);
    try {
      const res = await api.submitMistakeRetest(activeRetest.id, {
        student_answer: studentAnswer,
        self_marked_pass: selfMarkedPass,
      });
      setRetestResult({
        passed: res.passed,
        score: res.score,
        feedback: res.feedback,
        xpAwarded: res.xpAwarded,
        nextStatus: res.mistake?.status || '',
        nextDate: res.mistake?.next_retest_date || '',
      });
      await loadVault();
      await refreshAll();
    } catch (err: any) {
      alert(err?.message || 'Re-test submission failed.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id: number) => {
    if (!window.confirm('Remove this mistake entry from your Mistake Vault?')) return;
    await api.deleteMistake(id);
    await loadVault();
  };

  const subjects = ['All', ...Array.from(new Set(items.map((i) => i.subject_name)))];

  const filteredItems = items.filter((item) => {
    const matchSubj = subjectFilter === 'All' || item.subject_name === subjectFilter;
    if (!matchSubj) return false;
    if (activeTab === 'All Active') return item.status !== 'Mastered';
    if (activeTab === 'Due Today') return item.status !== 'Mastered' && item.next_retest_date <= today;
    if (activeTab === '3-Day Re-Test') return item.status === 'Pending 3-Day';
    if (activeTab === '7-Day Re-Test') return item.status === 'Pending 7-Day';
    if (activeTab === 'Mastered') return item.status === 'Mastered';
    return true;
  });

  return (
    <div className="space-y-6">
      {/* Top Header */}
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="text-xs font-bold text-[#E45B64] uppercase tracking-wider flex items-center gap-1.5">
            <ShieldAlert className="w-4 h-4" />
            <span>ZERO-REPEAT ERROR SYSTEM • 3-DAY & 7-DAY RE-TEST LOOP</span>
          </div>
          <h1 className="text-xl font-extrabold text-[#172033] dark:text-white mt-0.5">
            Automated Mistake Vault
          </h1>
          <p className="text-xs text-[#758197] mt-0.5">
            Every mistake flagged in Homework AI Verification or Weekly Examinations is locked here and re-tested at Day 3 and Day 7 until mastered.
          </p>
        </div>

        <button
          onClick={() => setShowAddModal(true)}
          className="px-4 py-2.5 rounded-xl bg-[#356DF3] text-white text-xs font-bold flex items-center gap-1.5 hover:bg-[#356DF3]/90 shadow-sm"
        >
          <Plus className="w-4 h-4" /> Log Offline / Textbook Mistake
        </button>
      </div>

      {/* 4 KPI Summary Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          {
            label: 'Due for Re-Test Today',
            value: stats.dueTodayCount,
            sub: 'Solve cleanly without hints',
            color: 'text-[#E45B64]',
          },
          {
            label: 'Stage 1: 3-Day Re-Test',
            value: stats.pending3DayCount,
            sub: '+30 XP upon passing',
            color: 'text-[#E9A23B]',
          },
          {
            label: 'Stage 2: 7-Day Confirmation',
            value: stats.pending7DayCount,
            sub: '+60 XP final lock-in',
            color: 'text-[#356DF3]',
          },
          {
            label: 'Mastered Concepts',
            value: stats.masteredCount,
            sub: 'Cleared both 3d & 7d checks',
            color: 'text-[#16A477]',
          },
        ].map((card) => (
          <div
            key={card.label}
            className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-4"
          >
            <div className={`text-2xl font-extrabold ${card.color}`}>{card.value}</div>
            <div className="text-xs font-bold text-[#172033] dark:text-white mt-0.5">
              {card.label}
            </div>
            <div className="text-[11px] text-[#758197] mt-0.5">{card.sub}</div>
          </div>
        ))}
      </div>

      {/* Filter Tabs + Subject Dropdown */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2 flex-wrap">
          {['All Active', 'Due Today', '3-Day Re-Test', '7-Day Re-Test', 'Mastered'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition ${
                activeTab === tab
                  ? 'bg-[#356DF3] text-white'
                  : 'bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] text-[#758197]'
              }`}
            >
              {tab}
            </button>
          ))}
        </div>

        <select
          value={subjectFilter}
          onChange={(e) => setSubjectFilter(e.target.value)}
          className="px-3 py-1.5 rounded-xl bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] text-xs font-bold"
        >
          {subjects.map((s) => (
            <option key={s} value={s}>
              {s === 'All' ? 'All Subjects' : s}
            </option>
          ))}
        </select>
      </div>

      {/* Mistakes List */}
      {filteredItems.length === 0 ? (
        <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-10 text-center space-y-2">
          <CheckCircle2 className="w-10 h-10 text-[#16A477] mx-auto" />
          <div className="text-sm font-extrabold text-[#172033] dark:text-white">
            {activeTab === 'Mastered'
              ? 'No mastered mistakes yet — pass both 3-Day and 7-Day re-tests to lock mastery!'
              : 'Zero pending mistakes in this view!'}
          </div>
          <p className="text-xs text-[#758197] max-w-md mx-auto">
            Mistakes from Homework Photo Verification and Weekly Board Examinations will appear here automatically, or click "Log Offline / Textbook Mistake" to add one manually.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {filteredItems.map((item) => {
            const isDue = item.status !== 'Mastered' && item.next_retest_date <= today;
            return (
              <div
                key={item.id}
                className={`bg-white dark:bg-[#171F30] border rounded-2xl p-5 flex flex-col justify-between gap-4 shadow-sm ${
                  isDue
                    ? 'border-[#E45B64]/50 ring-1 ring-[#E45B64]/20'
                    : item.status === 'Mastered'
                    ? 'border-[#16A477]/40'
                    : 'border-[#E7EBF2] dark:border-[#2A364F]'
                }`}
              >
                <div className="space-y-2">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <span className="px-2 py-0.5 rounded-md bg-[#356DF3]/10 text-[#356DF3] font-bold text-[11px]">
                        {item.subject_name}
                      </span>
                      <span className="text-[11px] font-semibold text-[#758197]">
                        {item.source_type}
                      </span>
                    </div>

                    <span
                      className={`px-2.5 py-0.5 rounded-full text-[11px] font-extrabold ${
                        item.status === 'Mastered'
                          ? 'bg-[#16A477]/15 text-[#16A477]'
                          : isDue
                          ? 'bg-[#E45B64] text-white animate-pulse'
                          : item.status === 'Pending 7-Day'
                          ? 'bg-[#356DF3]/15 text-[#356DF3]'
                          : 'bg-[#E9A23B]/15 text-[#E9A23B]'
                      }`}
                    >
                      {isDue ? `DUE NOW (${item.status})` : item.status}
                    </span>
                  </div>

                  <div className="text-xs font-bold text-[#758197]">{item.chapter_name}</div>
                  <div className="text-sm font-bold text-[#172033] dark:text-white leading-snug">
                    {item.mistake_summary}
                  </div>

                  {/* 3-Day -> 7-Day -> Mastered Visual Stepper */}
                  <div className="flex items-center gap-2 pt-2 text-[10px] font-bold">
                    <span
                      className={`px-2 py-0.5 rounded ${
                        item.stage >= 1
                          ? 'bg-[#16A477] text-white'
                          : 'bg-[#E9A23B]/20 text-[#E9A23B]'
                      }`}
                    >
                      1. 3-Day Check {item.stage >= 1 ? '✓' : ''}
                    </span>
                    <span className="text-[#758197]">→</span>
                    <span
                      className={`px-2 py-0.5 rounded ${
                        item.stage >= 2
                          ? 'bg-[#16A477] text-white'
                          : item.stage === 1
                          ? 'bg-[#356DF3]/20 text-[#356DF3]'
                          : 'bg-[#F6F8FC] dark:bg-[#202B40] text-[#758197]'
                      }`}
                    >
                      2. 7-Day Confirmation {item.stage >= 2 ? '✓' : ''}
                    </span>
                    <span className="text-[#758197]">→</span>
                    <span
                      className={`px-2 py-0.5 rounded ${
                        item.stage >= 2
                          ? 'bg-[#16A477] text-white'
                          : 'bg-[#F6F8FC] dark:bg-[#202B40] text-[#758197]'
                      }`}
                    >
                      3. Mastered
                    </span>
                  </div>

                  <div className="flex flex-wrap items-center gap-3 pt-1 text-[11px] font-mono text-[#758197]">
                    <span>Logged: {item.logged_date}</span>
                    {item.status !== 'Mastered' && (
                      <span className={isDue ? 'text-[#E45B64] font-bold' : ''}>
                        • Re-Test Date: {item.next_retest_date}
                      </span>
                    )}
                    <span>• Attempts: {item.attempts_count}</span>
                  </div>
                </div>

                <div className="pt-3 border-t border-[#E7EBF2] dark:border-[#2A364F] flex items-center justify-between gap-2">
                  <button
                    onClick={() => handleOpenRetest(item)}
                    className={`px-4 py-2 rounded-xl text-xs font-bold flex items-center gap-1.5 ${
                      item.status === 'Mastered'
                        ? 'bg-[#F6F8FC] dark:bg-[#202B40] text-[#172033] dark:text-white'
                        : isDue
                        ? 'bg-[#E45B64] text-white hover:bg-[#E45B64]/90'
                        : 'bg-[#356DF3] text-white hover:bg-[#356DF3]/90'
                    }`}
                  >
                    {item.status === 'Mastered' ? (
                      <>
                        <RotateCcw className="w-3.5 h-3.5" /> Practice Again
                      </>
                    ) : (
                      <>
                        <Sparkles className="w-3.5 h-3.5" /> Take{' '}
                        {item.stage === 0 ? '3-Day' : '7-Day'} Re-Test Now
                      </>
                    )}
                  </button>

                  <button
                    onClick={() => handleDelete(item.id)}
                    className="p-2 rounded-lg text-[#758197] hover:text-[#E45B64]"
                    title="Delete entry"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Manual Mistake Logger Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <form
            onSubmit={handleManualAdd}
            className="w-full max-w-lg bg-white dark:bg-[#171F30] rounded-2xl p-6 space-y-4 text-xs shadow-2xl"
          >
            <div className="flex items-center justify-between border-b border-[#E7EBF2] dark:border-[#2A364F] pb-3">
              <h3 className="text-base font-extrabold text-[#172033] dark:text-white">
                Log Mistake to 3-Day / 7-Day Re-Test Vault
              </h3>
              <button type="button" onClick={() => setShowAddModal(false)}>
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block font-bold mb-1">Subject</label>
                <input
                  value={newSubject}
                  onChange={(e) => setNewSubject(e.target.value)}
                  required
                  className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
                />
              </div>
              <div>
                <label className="block font-bold mb-1">Chapter</label>
                <input
                  value={newChapter}
                  onChange={(e) => setNewChapter(e.target.value)}
                  required
                  className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
                />
              </div>
            </div>

            <div>
              <label className="block font-bold mb-1">What Mistake Did You Make?</label>
              <textarea
                value={newSummary}
                onChange={(e) => setNewSummary(e.target.value)}
                required
                rows={3}
                placeholder="e.g., Forgot to flip the sign while applying quadratic formula or missed units in Gravitation numerical..."
                className="w-full p-3 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>

            <div>
              <label className="block font-bold mb-1">Correct Concept / Formula / Solution Key</label>
              <textarea
                value={newConcept}
                onChange={(e) => setNewConcept(e.target.value)}
                rows={3}
                placeholder="Write the correct rule, theorem, or answer steps so Gemini can test you cleanly in 3 days..."
                className="w-full p-3 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setShowAddModal(false)}
                className="px-4 py-2 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] font-bold"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-5 py-2 rounded-xl bg-[#356DF3] text-white font-bold"
              >
                Save & Schedule 3-Day Re-Test
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Interactive Spaced Re-Test Modal */}
      {activeRetest && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="w-full max-w-2xl bg-white dark:bg-[#171F30] rounded-2xl p-6 max-h-[90vh] overflow-y-auto shadow-2xl space-y-4 text-xs">
            <div className="flex items-center justify-between border-b border-[#E7EBF2] dark:border-[#2A364F] pb-3">
              <div>
                <span className="font-bold text-[#356DF3]">
                  {activeRetest.stage === 0
                    ? 'STAGE 1: 3-DAY SPACED RE-TEST'
                    : activeRetest.stage === 1
                    ? 'STAGE 2: 7-DAY FINAL CONFIRMATION RE-TEST'
                    : 'MASTERED CONCEPT PRACTICE'}
                </span>
                <h3 className="text-base font-extrabold text-[#172033] dark:text-white mt-0.5">
                  {activeRetest.subject_name} — {activeRetest.chapter_name}
                </h3>
              </div>
              <button onClick={() => setActiveRetest(null)}>
                <X className="w-5 h-5" />
              </button>
            </div>

            {loadingQuestion ? (
              <div className="p-8 text-center text-[#356DF3] font-bold animate-pulse">
                Generating targeted Maharashtra SSC Re-Test question with Gemini AI...
              </div>
            ) : (
              <>
                <div className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] space-y-2">
                  <div className="font-bold text-[#356DF3]">Re-Test Challenge (Solve Without Hints):</div>
                  <div className="text-sm font-bold text-[#172033] dark:text-white whitespace-pre-line leading-relaxed">
                    {activeRetest.retest_question || activeRetest.mistake_summary}
                  </div>
                </div>

                {/* Collapsible Hint / Original Concept */}
                <div>
                  <button
                    type="button"
                    onClick={() => setShowHint((h) => !h)}
                    className="text-[11px] font-bold text-[#758197] hover:text-[#356DF3] inline-flex items-center gap-1"
                  >
                    {showHint ? <EyeOff className="w-3.5 h-3.5" /> : <Eye className="w-3.5 h-3.5" />}
                    {showHint ? 'Hide Reference Solution' : 'Stuck? Peek at Original Logged Concept'}
                  </button>
                  {showHint && (
                    <div className="mt-2 p-3 rounded-xl bg-[#E9A23B]/10 border border-[#E9A23B]/30 text-[#172033] dark:text-slate-200">
                      <strong>Reference Concept:</strong> {activeRetest.correct_concept || activeRetest.retest_answer_key}
                    </div>
                  )}
                </div>

                <textarea
                  value={studentAnswer}
                  onChange={(e) => setStudentAnswer(e.target.value)}
                  rows={5}
                  placeholder="Write your complete step-by-step solution, formula, or answer cleanly here..."
                  className="w-full p-3.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] font-mono"
                />

                {retestResult && (
                  <div
                    className={`p-4 rounded-xl border space-y-1.5 ${
                      retestResult.passed
                        ? 'bg-[#16A477]/10 border-[#16A477]/30 text-[#16A477]'
                        : 'bg-[#E45B64]/10 border-[#E45B64]/30 text-[#E45B64]'
                    }`}
                  >
                    <div className="font-extrabold text-sm flex items-center gap-2">
                      {retestResult.passed ? (
                        <Award className="w-5 h-5" />
                      ) : (
                        <AlertCircle className="w-5 h-5" />
                      )}
                      <span>
                        {retestResult.passed
                          ? `PASSED (${retestResult.score}%) • +${retestResult.xpAwarded} XP`
                          : `NEEDS RETRY (${retestResult.score}%) • Reset to 3-Day Queue`}
                      </span>
                    </div>
                    <p className="text-xs text-[#172033] dark:text-slate-200">
                      {retestResult.feedback}
                    </p>
                    <div className="text-[11px] font-mono font-bold pt-1">
                      Next Status: {retestResult.nextStatus}
                      {retestResult.nextStatus !== 'Mastered' &&
                        ` • Next Scheduled Re-Test: ${retestResult.nextDate}`}
                    </div>
                  </div>
                )}

                <div className="flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-[#E7EBF2] dark:border-[#2A364F]">
                  <button
                    type="button"
                    disabled={submitting || !studentAnswer.trim()}
                    onClick={() => handleSubmitRetest(true)}
                    className="px-3.5 py-2 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] font-bold text-[#758197] hover:text-[#16A477] disabled:opacity-40"
                  >
                    Mark Self-Verified Pass
                  </button>
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() => setActiveRetest(null)}
                      className="px-4 py-2 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] font-bold"
                    >
                      Close
                    </button>
                    <button
                      type="button"
                      disabled={submitting || !studentAnswer.trim()}
                      onClick={() => handleSubmitRetest(false)}
                      className="px-5 py-2 rounded-xl bg-[#356DF3] text-white font-bold disabled:opacity-40"
                    >
                      {submitting ? 'Grading with Gemini AI...' : 'Submit for AI Grading'}
                    </button>
                  </div>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
"""


def write_new_files():
    svc_path = os.path.join(BASE_DIR, "backend/src/services/mistakeVault.ts")
    os.makedirs(os.path.dirname(svc_path), exist_ok=True)
    with open(svc_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(MISTAKE_VAULT_SERVICE_TS.lstrip("\n"))
    print("  [FILE]    backend/src/services/mistakeVault.ts")

    page_path = os.path.join(BASE_DIR, "frontend/src/pages/MistakeVaultPage.tsx")
    os.makedirs(os.path.dirname(page_path), exist_ok=True)
    with open(page_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(MISTAKE_VAULT_PAGE_TSX.lstrip("\n"))
    print("  [FILE]    frontend/src/pages/MistakeVaultPage.tsx")


def patch_server():
    server_path = os.path.join(BASE_DIR, "backend/src/server.ts")
    if not os.path.exists(server_path):
        print("  [ERROR]   backend/src/server.ts not found. Run build_part2.py first.")
        return

    with open(server_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Import Mistake Vault helpers
    if "mistakeVault" not in content:
        content = content.replace(
            "import { seedDatabase } from './db/seed';",
            """import { seedDatabase } from './db/seed';
import {
  ensureMistakeVaultInitialized,
  notifyDueMistakeRetests,
  recordHomeworkMistakes,
  recordExamMistakes,
  prepareMistakeRetestQuestionAI,
  submitMistakeRetestAttempt,
  getMistakeVaultSummary,
  addDaysToDate,
} from './services/mistakeVault';""",
        )

    # 2. Initialize table & due notifications on startup
    if "ensureMistakeVaultInitialized()" not in content:
        content = content.replace(
            "await seedDatabase();",
            "await seedDatabase();\n  ensureMistakeVaultInitialized();\n  notifyDueMistakeRetests();",
        )

    # 3. Auto-capture mistakes inside POST /api/homework/:id/submit
    if "recordHomeworkMistakes(" not in content:
        old_hw_return = "res.json({ ok: true, submissionId, verification: aiVerification });"
        new_hw_return = """const loggedMistakes = recordHomeworkMistakes(hw, submissionId, aiVerification);
    res.json({ ok: true, submissionId, verification: aiVerification, loggedMistakes });"""
        content = content.replace(old_hw_return, new_hw_return, 1)

    # 4. Auto-capture mistakes inside POST /api/examinations/:id/submit
    if "recordExamMistakes(" not in content:
        old_exam_return = "res.json({ ok: true, evaluation });"
        new_exam_return = """const loggedExamMistakes = recordExamMistakes(exam, questions, evaluation.gradedQuestions, answerMap);
  res.json({ ok: true, evaluation, loggedExamMistakes });"""
        content = content.replace(old_exam_return, new_exam_return, 1)

    # 5. Register /api/mistake-vault API endpoints
    if "app.get('/api/mistake-vault'" not in content:
        anchor = "app.get('/api/weakness', (_req, res) => {"
        routes_snippet = """app.get('/api/mistake-vault', (_req, res) => {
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

"""
        content = content.replace(anchor, routes_snippet + anchor, 1)

    with open(server_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("  [UPDATED] backend/src/server.ts (Auto-capture hooks + /api/mistake-vault endpoints)")


def patch_frontend_api():
    api_path = os.path.join(BASE_DIR, "frontend/src/services/api.ts")
    if not os.path.exists(api_path):
        print("  [ERROR]   frontend/src/services/api.ts not found.")
        return

    with open(api_path, "r", encoding="utf-8") as f:
        content = f.read()

    if "getMistakeVault" not in content:
        anchor = "  getWeakness: () => request<{ weakChapters: any[]; verifications: any[] }>('/weakness'),"
        addition = """  getWeakness: () => request<{ weakChapters: any[]; verifications: any[] }>('/weakness'),
  getMistakeVault: () => request<any>('/mistake-vault'),
  addManualMistake: (data: {
    subject_name: string;
    chapter_name: string;
    mistake_summary: string;
    correct_concept: string;
  }) => request<any>('/mistake-vault', { method: 'POST', body: JSON.stringify(data) }),
  prepareMistakeRetest: (id: number) =>
    request<{ ok: boolean; mistake: any }>(`/mistake-vault/${id}/prepare-retest`, {
      method: 'POST',
    }),
  submitMistakeRetest: (id: number, data: { student_answer: string; self_marked_pass?: boolean }) =>
    request<any>(`/mistake-vault/${id}/submit-retest`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  deleteMistake: (id: number) =>
    request<{ ok: boolean }>(`/mistake-vault/${id}`, { method: 'DELETE' }),"""
        content = content.replace(anchor, addition, 1)
        with open(api_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("  [UPDATED] frontend/src/services/api.ts (Added Mistake Vault API client methods)")


def patch_navigation_and_routes():
    # 1. Sidebar.tsx
    sidebar_path = os.path.join(BASE_DIR, "frontend/src/components/layout/Sidebar.tsx")
    if os.path.exists(sidebar_path):
        with open(sidebar_path, "r", encoding="utf-8") as f:
            sc = f.read()
        if "/mistake-vault" not in sc:
            if "ShieldAlert" not in sc:
                sc = sc.replace("  AlertTriangle,\n", "  AlertTriangle,\n  ShieldAlert,\n", 1)
            sc = sc.replace(
                "      { name: 'Weakness Analysis', path: '/weakness-analysis', icon: AlertTriangle },",
                "      { name: 'Weakness Analysis', path: '/weakness-analysis', icon: AlertTriangle },\n      { name: 'Mistake Vault', path: '/mistake-vault', icon: ShieldAlert },",
                1,
            )
            with open(sidebar_path, "w", encoding="utf-8", newline="\n") as f:
                f.write(sc)
            print("  [UPDATED] frontend/src/components/layout/Sidebar.tsx (Added Mistake Vault under INTELLIGENCE)")

    # 2. Header.tsx
    header_path = os.path.join(BASE_DIR, "frontend/src/components/layout/Header.tsx")
    if os.path.exists(header_path):
        with open(header_path, "r", encoding="utf-8") as f:
            hc = f.read()
        if "'/mistake-vault'" not in hc:
            hc = hc.replace(
                "  '/weakness-analysis': 'Weakness & Mistake Analysis',",
                "  '/weakness-analysis': 'Weakness & Mistake Analysis',\n  '/mistake-vault': 'Automated Mistake Vault & Re-Test Loop',",
                1,
            )
            with open(header_path, "w", encoding="utf-8", newline="\n") as f:
                f.write(hc)
            print("  [UPDATED] frontend/src/components/layout/Header.tsx (Added Mistake Vault page title)")

    # 3. App.tsx
    app_path = os.path.join(BASE_DIR, "frontend/src/App.tsx")
    if os.path.exists(app_path):
        with open(app_path, "r", encoding="utf-8") as f:
            ac = f.read()
        if "MistakeVaultPage" not in ac:
            ac = ac.replace(
                "import {\n  AiMentorPage,",
                "import { MistakeVaultPage } from './pages/MistakeVaultPage';\nimport {\n  AiMentorPage,",
                1,
            )
            ac = ac.replace(
                '            <Route path="/weakness-analysis" element={<WeaknessAnalysisPage />} />',
                '            <Route path="/weakness-analysis" element={<WeaknessAnalysisPage />} />\n            <Route path="/mistake-vault" element={<MistakeVaultPage />} />',
                1,
            )
            with open(app_path, "w", encoding="utf-8", newline="\n") as f:
                f.write(ac)
            print("  [UPDATED] frontend/src/App.tsx (Registered /mistake-vault route)")


def main():
    print("=" * 76)
    print("  INSTALLING AUTOMATED MISTAKE VAULT & 3-DAY / 7-DAY RE-TEST LOOP")
    print("=" * 76)
    write_new_files()
    patch_server()
    patch_frontend_api()
    patch_navigation_and_routes()
    print("=" * 76)
    print("  MISTAKE VAULT INSTALLATION COMPLETE!")
    print("  1. Restart servers if running (STOP.bat -> START.bat).")
    print("  2. Open http://localhost:3000/mistake-vault (under INTELLIGENCE in Sidebar).")
    print("  3. Any mistake caught in Homework Verification or Weekly Exams is now")
    print("     auto-saved and scheduled for Day +3 and Day +7 confirmation re-tests.")
    print("=" * 76)


if __name__ == "__main__":
    main()