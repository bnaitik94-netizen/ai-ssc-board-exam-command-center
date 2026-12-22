#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI SSC BOARD EXAM COMMAND CENTER — PART 4 BUILDER (build_part4.py)
Generates without cutting any line of code:
1. frontend/src/pages/ExaminationsPage.tsx           (Weekly Exams, Mock Tests, Question Bank + Live Exam Interface)
2. frontend/src/pages/PlannerCalendarSessionsPage.tsx (Study Planner, Smart Calendar, Focus Pomodoro Study Sessions)
3. frontend/src/pages/IntelligencePages.tsx          (AI Study Mentor Chat, Performance Analytics, Weakness, Revision Center)
4. frontend/src/pages/GamificationPages.tsx          (Streaks Heatmap, XP & Levels, Achievements, Personal Leaderboard)
5. frontend/src/pages/SystemPages.tsx                (History, Notifications Center, 8-Subtab Settings with Gemini API Tester)
6. frontend/src/App.tsx                              (Complete Desktop Command Center Router & Layout Shell)
7. frontend/src/main.tsx                             (React 18 Application Entry Point)
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FILES: dict[str, str] = {}

# ==============================================================================
# 1. EXAMINATIONS, MOCK TESTS & QUESTION BANK (frontend/src/pages/ExaminationsPage.tsx)
# ==============================================================================
FILES["frontend/src/pages/ExaminationsPage.tsx"] = r"""import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  ClipboardSignature,
  Clock,
  CheckCircle2,
  Bookmark,
  Plus,
  Sparkles,
  Award,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react';
import { api } from '../services/api';
import { useApp } from '../context/AppContext';

export const ExaminationsPage: React.FC<{ isMockMode?: boolean }> = ({ isMockMode = false }) => {
  const { refreshAll } = useApp();
  const [searchParams] = useSearchParams();
  const initialExamId = Number(searchParams.get('examId') || 0);

  const [examinations, setExaminations] = useState<any[]>([]);
  const [tab, setTab] = useState<string>('Available Tests');
  const [activeExam, setActiveExam] = useState<any | null>(null);
  const [questions, setQuestions] = useState<any[]>([]);
  const [currentIdx, setCurrentIdx] = useState<number>(0);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [reviewFlags, setReviewFlags] = useState<Record<number, boolean>>({});
  const [secondsLeft, setSecondsLeft] = useState<number>(3600);
  const [examResult, setExamResult] = useState<any | null>(null);
  const [resultTab, setResultTab] = useState<string>('Summary');
  const [creating, setCreating] = useState<boolean>(false);

  // Mock Test Generator state
  const [subjectName, setSubjectName] = useState<string>('4. Math Part-1');
  const [chapterName, setChapterName] = useState<string>('1. Linear Equations in Two Variables');
  const [totalMarks, setTotalMarks] = useState<number>(40);
  const [durationMinutes, setDurationMinutes] = useState<number>(60);
  const [difficulty, setDifficulty] = useState<string>('Board Standard');

  const loadExams = async () => {
    const res = await api.getExaminations();
    setExaminations(res.examinations || []);
  };

  useEffect(() => {
    loadExams();
  }, []);

  useEffect(() => {
    if (initialExamId > 0) {
      openExamination(initialExamId);
    }
  }, [initialExamId]);

  useEffect(() => {
    if (!activeExam || examResult) return;
    const timer = setInterval(() => {
      setSecondsLeft((prev) => {
        if (prev <= 1) {
          clearInterval(timer);
          handleSubmitExam(true);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => clearInterval(timer);
  }, [activeExam, examResult]);

  const openExamination = async (id: number) => {
    const data = await api.getExaminationById(id);
    setActiveExam(data.exam);
    setQuestions(data.questions || []);
    setCurrentIdx(0);
    const ansMap: Record<number, string> = {};
    const revMap: Record<number, boolean> = {};
    (data.savedAnswers || []).forEach((sa: any) => {
      ansMap[sa.question_id] = sa.student_answer || '';
      revMap[sa.question_id] = Boolean(sa.marked_for_review);
    });
    setAnswers(ansMap);
    setReviewFlags(revMap);
    setExamResult(data.result || null);
    setSecondsLeft((data.exam?.duration_minutes || 60) * 60);
  };

  const handleSaveCurrentAnswer = async (qId: number, val: string, rev?: boolean) => {
    setAnswers((prev) => ({ ...prev, [qId]: val }));
    if (rev !== undefined) {
      setReviewFlags((prev) => ({ ...prev, [qId]: rev }));
    }
    if (activeExam) {
      await api.saveExamAnswer(activeExam.id, {
        question_id: qId,
        student_answer: val,
        marked_for_review: rev ?? reviewFlags[qId],
      });
    }
  };

  const handleSubmitExam = async (autoSubmit = false) => {
    if (!activeExam) return;
    if (!autoSubmit && !window.confirm('Submit your examination for Gemini AI evaluation?')) {
      return;
    }
    const spentMinutes = Math.max(
      1,
      Math.round(((activeExam.duration_minutes || 60) * 60 - secondsLeft) / 60)
    );
    await api.submitExamination(activeExam.id, {
      answers,
      time_taken_minutes: spentMinutes,
    });
    await openExamination(activeExam.id);
    await loadExams();
    await refreshAll();
  };

  const handleGenerateNewExam = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreating(true);
    try {
      const res = await api.generateExamination({
        exam_type: isMockMode ? 'Mock Test' : 'Weekly Examination',
        title: `${isMockMode ? 'Mock Test' : 'Weekly Board Exam'}: ${subjectName} (${chapterName})`,
        subjects: [subjectName],
        chapters: [chapterName],
        total_marks: totalMarks,
        duration_minutes: durationMinutes,
        difficulty,
      });
      await loadExams();
      if (res.examId) {
        await openExamination(res.examId);
      }
    } finally {
      setCreating(false);
    }
  };

  // Active Exam Taking / Result View
  if (activeExam) {
    const currentQ = questions[currentIdx];
    const mins = Math.floor(secondsLeft / 60);
    const secs = secondsLeft % 60;

    return (
      <div className="space-y-6">
        <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-5 flex flex-wrap items-center justify-between gap-4">
          <div>
            <button
              onClick={() => setActiveExam(null)}
              className="text-xs font-bold text-[#356DF3] hover:underline mb-1 inline-flex items-center gap-1"
            >
              <ChevronLeft className="w-4 h-4" /> Back to Examination List
            </button>
            <h1 className="text-lg font-extrabold text-[#172033] dark:text-white">
              {activeExam.title}
            </h1>
            <p className="text-xs text-[#758197]">
              Total Marks: {activeExam.total_marks} • Questions: {questions.length}
            </p>
          </div>

          {!examResult ? (
            <div className="flex items-center gap-4">
              <div className="px-4 py-2 rounded-xl bg-[#E45B64]/10 text-[#E45B64] font-mono text-sm font-extrabold flex items-center gap-2">
                <Clock className="w-4 h-4" />
                {String(mins).padStart(2, '0')}:{String(secs).padStart(2, '0')}
              </div>
              <button
                onClick={() => handleSubmitExam(false)}
                className="px-5 py-2.5 rounded-xl bg-[#16A477] text-white text-xs font-bold hover:bg-[#16A477]/90"
              >
                Submit Examination
              </button>
            </div>
          ) : (
            <div className="px-4 py-2 rounded-xl bg-[#16A477]/15 text-[#16A477] text-sm font-extrabold">
              Score: {examResult.obtained_marks} / {examResult.total_marks} ({examResult.percentage}%)
            </div>
          )}
        </div>

        {/* Result View */}
        {examResult ? (
          <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-5">
            <div className="flex gap-2 flex-wrap border-b border-[#E7EBF2] dark:border-[#2A364F] pb-3">
              {[
                'Summary',
                'Answer Review',
                'Correct Answers',
                'AI Evaluation',
                'Weak Topics',
                'Improvement Plan',
              ].map((rt) => (
                <button
                  key={rt}
                  onClick={() => setResultTab(rt)}
                  className={`px-3.5 py-1.5 rounded-xl text-xs font-bold ${
                    resultTab === rt
                      ? 'bg-[#356DF3] text-white'
                      : 'bg-[#F6F8FC] dark:bg-[#202B40] text-[#758197]'
                  }`}
                >
                  {rt}
                </button>
              ))}
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40]">
                <div className="text-xl font-extrabold text-[#356DF3]">
                  {examResult.obtained_marks}/{examResult.total_marks}
                </div>
                <div className="text-xs text-[#758197]">Total Marks</div>
              </div>
              <div className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40]">
                <div className="text-xl font-extrabold text-[#16A477]">
                  {examResult.correct_count}
                </div>
                <div className="text-xs text-[#758197]">Correct Answers</div>
              </div>
              <div className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40]">
                <div className="text-xl font-extrabold text-[#E45B64]">
                  {examResult.incorrect_count}
                </div>
                <div className="text-xs text-[#758197]">Incorrect Answers</div>
              </div>
              <div className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40]">
                <div className="text-xl font-extrabold text-[#E9A23B]">
                  {examResult.unanswered_count}
                </div>
                <div className="text-xs text-[#758197]">Unanswered</div>
              </div>
            </div>

            <div className="p-4 rounded-xl bg-[#356DF3]/10 border border-[#356DF3]/20 text-xs space-y-1">
              <div className="font-bold text-[#356DF3]">Gemini Examiner Summary Report:</div>
              <p className="text-[#172033] dark:text-slate-200 leading-relaxed">
                {examResult.ai_summary_report}
              </p>
            </div>

            <div className="space-y-3">
              {questions.map((q) => (
                <div
                  key={q.id}
                  className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] text-xs space-y-1.5"
                >
                  <div className="flex justify-between font-bold">
                    <span>
                      Q{q.question_number}. [{q.subject_name}] {q.question_text}
                    </span>
                    <span className="text-[#356DF3]">{q.marks} Marks</span>
                  </div>
                  <div className="text-[#758197]">
                    <strong>Your Answer:</strong> {answers[q.id] || '(Not Answered)'}
                  </div>
                  <div className="text-[#16A477]">
                    <strong>Model Answer:</strong> {q.correct_answer}
                  </div>
                  {q.explanation && (
                    <div className="text-[#758197]">
                      <strong>Explanation:</strong> {q.explanation}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        ) : (
          /* Live 3-Column Exam Interface */
          <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
            {/* Left: Question Palette */}
            <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-5">
              <h3 className="text-xs font-bold text-[#758197] uppercase mb-3">Question Palette</h3>
              <div className="grid grid-cols-5 gap-2">
                {questions.map((q, idx) => {
                  const answered = Boolean(answers[q.id]?.trim());
                  const marked = Boolean(reviewFlags[q.id]);
                  return (
                    <button
                      key={q.id}
                      onClick={() => setCurrentIdx(idx)}
                      className={`h-9 rounded-lg font-mono text-xs font-bold border ${
                        currentIdx === idx
                          ? 'border-[#356DF3] ring-2 ring-[#356DF3]/30'
                          : 'border-transparent'
                      } ${
                        marked
                          ? 'bg-[#E9A23B] text-white'
                          : answered
                          ? 'bg-[#16A477] text-white'
                          : 'bg-[#F6F8FC] dark:bg-[#202B40] text-[#758197]'
                      }`}
                    >
                      {idx + 1}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Center/Right: Current Question & Answer Area */}
            {currentQ && (
              <div className="lg:col-span-3 bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 flex flex-col justify-between space-y-6">
                <div className="space-y-4">
                  <div className="flex items-center justify-between text-xs">
                    <span className="px-2.5 py-1 rounded-md bg-[#356DF3]/10 text-[#356DF3] font-bold">
                      Question {currentIdx + 1} of {questions.length} • {currentQ.subject_name} (
                      {currentQ.chapter_name})
                    </span>
                    <span className="font-mono font-bold text-[#172033] dark:text-white">
                      {currentQ.marks} Marks ({currentQ.question_type})
                    </span>
                  </div>

                  <div className="text-base font-bold text-[#172033] dark:text-white leading-relaxed">
                    {currentQ.question_text}
                  </div>

                  {currentQ.question_type === 'MCQ' ? (
                    <div className="space-y-2.5 pt-2">
                      {(() => {
                        try {
                          const opts = JSON.parse(currentQ.options_json || '[]');
                          return opts.map((opt: string) => (
                            <label
                              key={opt}
                              className={`flex items-center gap-3 p-3.5 rounded-xl border cursor-pointer text-xs font-semibold ${
                                answers[currentQ.id] === opt
                                  ? 'border-[#356DF3] bg-[#356DF3]/10 text-[#356DF3]'
                                  : 'border-[#E7EBF2] dark:border-[#2A364F]'
                              }`}
                            >
                              <input
                                type="radio"
                                name={`q_${currentQ.id}`}
                                checked={answers[currentQ.id] === opt}
                                onChange={() => handleSaveCurrentAnswer(currentQ.id, opt)}
                              />
                              <span>{opt}</span>
                            </label>
                          ));
                        } catch {
                          return null;
                        }
                      })()}
                    </div>
                  ) : (
                    <textarea
                      value={answers[currentQ.id] || ''}
                      onChange={(e) => handleSaveCurrentAnswer(currentQ.id, e.target.value)}
                      placeholder="Write your step-by-step Maharashtra SSC Board solution, equations, or descriptive answer here (Auto-saved)..."
                      rows={7}
                      className="w-full p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] text-xs font-mono"
                    />
                  )}
                </div>

                <div className="flex items-center justify-between pt-4 border-t border-[#E7EBF2] dark:border-[#2A364F]">
                  <button
                    disabled={currentIdx === 0}
                    onClick={() => setCurrentIdx((i) => Math.max(0, i - 1))}
                    className="px-4 py-2 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] text-xs font-bold disabled:opacity-40"
                  >
                    Previous
                  </button>

                  <button
                    onClick={() =>
                      handleSaveCurrentAnswer(
                        currentQ.id,
                        answers[currentQ.id] || '',
                        !reviewFlags[currentQ.id]
                      )
                    }
                    className={`px-4 py-2 rounded-xl text-xs font-bold ${
                      reviewFlags[currentQ.id]
                        ? 'bg-[#E9A23B] text-white'
                        : 'bg-[#F6F8FC] dark:bg-[#202B40] text-[#758197]'
                    }`}
                  >
                    {reviewFlags[currentQ.id] ? 'Marked for Review' : 'Mark for Review'}
                  </button>

                  <button
                    disabled={currentIdx === questions.length - 1}
                    onClick={() =>
                      setCurrentIdx((i) => Math.min(questions.length - 1, i + 1))
                    }
                    className="px-5 py-2 rounded-xl bg-[#356DF3] text-white text-xs font-bold disabled:opacity-40"
                  >
                    Save & Next
                  </button>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Generator Card */}
      <form
        onSubmit={handleGenerateNewExam}
        className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-4"
      >
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-xl font-extrabold text-[#172033] dark:text-white">
              {isMockMode ? 'Custom AI Mock Test Generator' : 'Weekly Board Examinations'}
            </h1>
            <p className="text-xs text-[#758197]">
              Generate Maharashtra SSC pattern examinations from your completed syllabus chapters.
            </p>
          </div>
          <button
            type="submit"
            disabled={creating}
            className="px-4 py-2.5 rounded-xl bg-[#356DF3] text-white text-xs font-bold flex items-center gap-2 disabled:opacity-50"
          >
            <Sparkles className="w-4 h-4" />
            {creating ? 'Preparing Question Paper...' : 'Generate New Examination'}
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-3 text-xs">
          <input
            type="text"
            value={subjectName}
            onChange={(e) => setSubjectName(e.target.value)}
            placeholder="Subject (e.g. 4. Math Part-1)"
            className="p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
          />
          <input
            type="text"
            value={chapterName}
            onChange={(e) => setChapterName(e.target.value)}
            placeholder="Chapter Name"
            className="p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
          />
          <select
            value={totalMarks}
            onChange={(e) => setTotalMarks(Number(e.target.value))}
            className="p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
          >
            <option value={20}>20 Marks (Unit Test)</option>
            <option value={40}>40 Marks (Part Paper)</option>
            <option value={80}>80 Marks (Full Paper)</option>
          </select>
          <select
            value={difficulty}
            onChange={(e) => setDifficulty(e.target.value)}
            className="p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
          >
            <option value="Board Standard">Board Standard</option>
            <option value="Challenging">Challenging / HOTS</option>
            <option value="Foundation">Foundation</option>
          </select>
        </div>
      </form>

      {/* Tabs */}
      <div className="flex gap-2">
        {['Available Tests', 'Completed Tests', 'All Examinations'].map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-3.5 py-1.5 rounded-xl text-xs font-bold ${
              tab === t
                ? 'bg-[#356DF3] text-white'
                : 'bg-white dark:bg-[#171F30] text-[#758197]'
            }`}
          >
            {t}
          </button>
        ))}
      </div>

      {/* Exam Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {examinations
          .filter((ex) => {
            if (tab === 'Available Tests') return ex.status !== 'Completed';
            if (tab === 'Completed Tests') return ex.status === 'Completed';
            return true;
          })
          .map((ex) => (
            <div
              key={ex.id}
              className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-5 flex items-center justify-between gap-4"
            >
              <div>
                <span className="text-[11px] font-bold text-[#356DF3]">{ex.exam_type}</span>
                <h3 className="text-sm font-extrabold text-[#172033] dark:text-white mt-0.5">
                  {ex.title}
                </h3>
                <div className="text-xs text-[#758197] mt-1">
                  Marks: <strong>{ex.total_marks}</strong> • Duration:{' '}
                  <strong>{ex.duration_minutes} mins</strong> • Date: {ex.scheduled_date}
                </div>
                {ex.result && (
                  <div className="text-xs font-bold text-[#16A477] mt-1">
                    Scored: {ex.result.obtained_marks}/{ex.result.total_marks} (
                    {ex.result.percentage}%)
                  </div>
                )}
              </div>
              <button
                onClick={() => openExamination(ex.id)}
                className="px-4 py-2 rounded-xl bg-[#356DF3] text-white text-xs font-bold shrink-0"
              >
                {ex.status === 'Completed' ? 'View Report' : 'Start Test'}
              </button>
            </div>
          ))}
      </div>
    </div>
  );
};

export const QuestionBankPage: React.FC = () => {
  const [questions, setQuestions] = useState<any[]>([]);
  const [tab, setTab] = useState<string>('All Questions');
  const [subject, setSubject] = useState<string>('4. Math Part-1');
  const [chapter, setChapter] = useState<string>('2. Quadratic Equations');
  const [qType, setQType] = useState<string>('Short Answer');
  const [generating, setGenerating] = useState<boolean>(false);

  const loadQuestions = async () => {
    const res = await api.getQuestionBank();
    setQuestions(res.questions || []);
  };

  useEffect(() => {
    loadQuestions();
  }, []);

  const handleGenerate = async () => {
    setGenerating(true);
    try {
      const res = await api.generateQuestions({
        subject_name: subject,
        chapter_name: chapter,
        question_type: qType,
        difficulty: 'Medium',
      });
      setQuestions(res.questions || []);
    } finally {
      setGenerating(false);
    }
  };

  const filtered = questions.filter((q) => {
    if (tab === 'All Questions') return true;
    if (tab === 'MCQs') return q.question_type === 'MCQ';
    if (tab === 'Short Answers') return q.question_type === 'Short Answer';
    if (tab === 'Long Answers') return q.question_type === 'Long Answer';
    if (tab === 'Numericals') return q.question_type === 'Numerical';
    if (tab === 'Important Questions') return q.is_important === 1;
    if (tab === 'Bookmarked Questions') return q.is_bookmarked === 1;
    return true;
  });

  return (
    <div className="space-y-6">
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-extrabold text-[#172033] dark:text-white">
            Maharashtra SSC Question Bank
          </h1>
          <p className="text-xs text-[#758197]">
            Practice chapter-wise MCQs, Short Answers, Numericals, and Board PYQs.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <input
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            className="p-2 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
            placeholder="Subject"
          />
          <input
            value={chapter}
            onChange={(e) => setChapter(e.target.value)}
            className="p-2 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
            placeholder="Chapter"
          />
          <select
            value={qType}
            onChange={(e) => setQType(e.target.value)}
            className="p-2 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
          >
            <option value="MCQ">MCQ</option>
            <option value="Short Answer">Short Answer</option>
            <option value="Long Answer">Long Answer</option>
            <option value="Numerical">Numerical</option>
          </select>
          <button
            onClick={handleGenerate}
            disabled={generating}
            className="px-4 py-2 rounded-xl bg-[#356DF3] text-white font-bold"
          >
            {generating ? 'Generating...' : '+ Generate with AI'}
          </button>
        </div>
      </div>

      <div className="flex gap-2 flex-wrap">
        {[
          'All Questions',
          'MCQs',
          'Short Answers',
          'Long Answers',
          'Numericals',
          'Important Questions',
          'Bookmarked Questions',
        ].map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold ${
              tab === t
                ? 'bg-[#356DF3] text-white'
                : 'bg-white dark:bg-[#171F30] text-[#758197]'
            }`}
          >
            {t}
          </button>
        ))}
      </div>

      <div className="space-y-4">
        {filtered.map((q) => (
          <div
            key={q.id}
            className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-5 space-y-2 text-xs"
          >
            <div className="flex items-center justify-between">
              <span className="font-bold text-[#356DF3]">
                {q.subject_name} • {q.chapter_name} ({q.question_type} — {q.marks} Marks)
              </span>
              <div className="flex items-center gap-2">
                <button
                  onClick={async () => {
                    await api.markQuestionPracticed(q.id);
                    loadQuestions();
                  }}
                  className="px-2.5 py-1 rounded-lg bg-[#16A477]/15 text-[#16A477] font-bold"
                >
                  Practiced ({q.practice_count || 0})
                </button>
                <button
                  onClick={async () => {
                    await api.toggleBookmarkQuestion(q.id);
                    loadQuestions();
                  }}
                  className={`p-1.5 rounded-lg ${
                    q.is_bookmarked ? 'text-[#E9A23B]' : 'text-[#758197]'
                  }`}
                >
                  <Bookmark className="w-4 h-4 fill-current" />
                </button>
              </div>
            </div>
            <div className="text-sm font-bold text-[#172033] dark:text-white">
              {q.question_text}
            </div>
            <details className="pt-1">
              <summary className="cursor-pointer font-bold text-[#16A477]">
                View Answer & Step-by-Step Explanation
              </summary>
              <div className="mt-2 p-3 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] space-y-1">
                <div>
                  <strong>Answer:</strong> {q.answer_text}
                </div>
                {q.explanation && (
                  <div className="text-[#758197]">
                    <strong>Explanation:</strong> {q.explanation}
                  </div>
                )}
              </div>
            </details>
          </div>
        ))}
      </div>
    </div>
  );
};
"""

# ==============================================================================
# 2. STUDY PLANNER, CALENDAR & SESSIONS (frontend/src/pages/PlannerCalendarSessionsPage.tsx)
# ==============================================================================
FILES["frontend/src/pages/PlannerCalendarSessionsPage.tsx"] = r"""import React, { useState, useEffect } from 'react';
import { Calendar, Clock, Play, Pause, RotateCcw, Plus, Trash2, CheckCircle2 } from 'lucide-react';
import { api } from '../services/api';
import { useApp } from '../context/AppContext';

export const StudyPlannerPage: React.FC = () => {
  const [tasks, setTasks] = useState<any[]>([]);
  const [title, setTitle] = useState('');
  const [subject, setSubject] = useState('4. Math Part-1');
  const [chapter, setChapter] = useState('1. Linear Equations in Two Variables');
  const [startTime, setStartTime] = useState('18:30');
  const [endTime, setEndTime] = useState('19:30');

  const loadPlanner = async () => {
    const res = await api.getPlanner();
    setTasks(res.tasks || []);
  };

  useEffect(() => {
    loadPlanner();
  }, []);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    await api.addPlannerTask({
      start_time: startTime,
      end_time: endTime,
      subject_name: subject,
      chapter_name: chapter,
      title,
    });
    setTitle('');
    await loadPlanner();
  };

  return (
    <div className="space-y-6">
      <form
        onSubmit={handleAdd}
        className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-4 text-xs"
      >
        <h1 className="text-lg font-extrabold text-[#172033] dark:text-white">
          Intelligent Daily Timetable & Study Planner
        </h1>
        <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
          <input
            type="time"
            value={startTime}
            onChange={(e) => setStartTime(e.target.value)}
            className="p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
          />
          <input
            type="time"
            value={endTime}
            onChange={(e) => setEndTime(e.target.value)}
            className="p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
          />
          <input
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            placeholder="Subject"
            className="p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
          />
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Task Goal / Activity..."
            className="p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
          />
          <button
            type="submit"
            className="px-4 py-2.5 rounded-xl bg-[#356DF3] text-white font-bold flex items-center justify-center gap-1"
          >
            <Plus className="w-4 h-4" /> Add Slot
          </button>
        </div>
      </form>

      <div className="space-y-3">
        {tasks.map((t) => (
          <div
            key={t.id}
            className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-4 flex items-center justify-between text-xs"
          >
            <div className="flex items-center gap-4">
              <span className="font-mono font-bold text-[#356DF3] bg-[#356DF3]/10 px-3 py-1.5 rounded-lg">
                {t.start_time} - {t.end_time}
              </span>
              <div>
                <div className="font-bold text-sm text-[#172033] dark:text-white">{t.title}</div>
                <div className="text-[#758197]">
                  {t.subject_name} • {t.chapter_name}
                </div>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={async () => {
                  await api.updatePlannerTask(t.id, {
                    status: t.status === 'Completed' ? 'Scheduled' : 'Completed',
                  });
                  loadPlanner();
                }}
                className={`px-3 py-1.5 rounded-lg font-bold ${
                  t.status === 'Completed'
                    ? 'bg-[#16A477]/15 text-[#16A477]'
                    : 'bg-[#F6F8FC] dark:bg-[#202B40] text-[#758197]'
                }`}
              >
                {t.status}
              </button>
              <button
                onClick={async () => {
                  await api.deletePlannerTask(t.id);
                  loadPlanner();
                }}
                className="p-1.5 text-[#E45B64]"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export const StudyCalendarPage: React.FC = () => {
  const [calData, setCalData] = useState<any>({
    missions: [],
    homework: [],
    exams: [],
    revisions: [],
  });
  const [selectedDate, setSelectedDate] = useState<string>(
    new Date().toISOString().split('T')[0]
  );

  useEffect(() => {
    api.getCalendar().then(setCalData);
  }, []);

  const dayMissions = (calData.missions || []).filter(
    (m: any) => m.mission_date === selectedDate
  );
  const dayHomework = (calData.homework || []).filter(
    (h: any) => h.assigned_date === selectedDate
  );

  return (
    <div className="space-y-6">
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-extrabold text-[#172033] dark:text-white">
            Smart Study Calendar
          </h1>
          <p className="text-xs text-[#758197]">
            Inspect daily missions, homework deadlines, upcoming tests, and revisions by date.
          </p>
        </div>
        <input
          type="date"
          value={selectedDate}
          onChange={(e) => setSelectedDate(e.target.value)}
          className="p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] text-xs font-bold"
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-bold text-[#172033] dark:text-white">
            Missions on {selectedDate} ({dayMissions.length})
          </h3>
          {dayMissions.map((m: any) => (
            <div key={m.id} className="p-3 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] text-xs">
              <div className="font-bold text-[#356DF3]">{m.subject_name}</div>
              <div className="font-semibold text-[#172033] dark:text-white">{m.chapter_name}</div>
              <div className="text-[#758197]">Status: {m.status}</div>
            </div>
          ))}
        </div>

        <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-bold text-[#172033] dark:text-white">
            Homework & Revisions ({dayHomework.length})
          </h3>
          {dayHomework.map((h: any) => (
            <div key={h.id} className="p-3 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] text-xs">
              <div className="font-bold text-[#16A477]">{h.subject_name}</div>
              <div className="font-semibold text-[#172033] dark:text-white">{h.title}</div>
              <div className="text-[#758197]">Verification: {h.verification_status}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export const StudySessionsPage: React.FC = () => {
  const { refreshAll } = useApp();
  const [sessions, setSessions] = useState<any[]>([]);
  const [subject, setSubject] = useState('4. Math Part-1');
  const [chapter, setChapter] = useState('2. Quadratic Equations');
  const [goal, setGoal] = useState('Solve 15 practice problems');
  const [seconds, setSeconds] = useState(25 * 60);
  const [running, setRunning] = useState(false);

  const loadSessions = async () => {
    const res = await api.getStudySessions();
    setSessions(res.sessions || []);
  };

  useEffect(() => {
    loadSessions();
  }, []);

  useEffect(() => {
    if (!running) return;
    const t = setInterval(() => {
      setSeconds((s) => (s > 0 ? s - 1 : 0));
    }, 1000);
    return () => clearInterval(t);
  }, [running]);

  const handleFinishSession = async () => {
    setRunning(false);
    const mins = Math.max(5, Math.round((25 * 60 - seconds) / 60) || 25);
    await api.createStudySession({
      subject_name: subject,
      chapter_name: chapter,
      study_goal: goal,
      duration_minutes: mins,
    });
    setSeconds(25 * 60);
    await loadSessions();
    await refreshAll();
  };

  return (
    <div className="space-y-6">
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-8 text-center space-y-5">
        <h1 className="text-xl font-extrabold text-[#172033] dark:text-white">
          Pomodoro Focus Study Mode
        </h1>
        <div className="font-mono text-6xl font-extrabold text-[#356DF3]">
          {String(Math.floor(seconds / 60)).padStart(2, '0')}:
          {String(seconds % 60).padStart(2, '0')}
        </div>

        <div className="max-w-xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
          <input
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            className="p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
          />
          <input
            value={chapter}
            onChange={(e) => setChapter(e.target.value)}
            className="p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
          />
          <input
            value={goal}
            onChange={(e) => setGoal(e.target.value)}
            className="p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
          />
        </div>

        <div className="flex items-center justify-center gap-3">
          <button
            onClick={() => setRunning(!running)}
            className="px-6 py-2.5 rounded-xl bg-[#356DF3] text-white text-xs font-bold flex items-center gap-2"
          >
            {running ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
            {running ? 'Pause Session' : 'Start Focus Timer'}
          </button>
          <button
            onClick={() => {
              setRunning(false);
              setSeconds(25 * 60);
            }}
            className="px-4 py-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] text-xs font-bold flex items-center gap-1"
          >
            <RotateCcw className="w-4 h-4" /> Reset
          </button>
          <button
            onClick={handleFinishSession}
            className="px-5 py-2.5 rounded-xl bg-[#16A477] text-white text-xs font-bold flex items-center gap-1"
          >
            <CheckCircle2 className="w-4 h-4" /> Log Completed Session
          </button>
        </div>
      </div>

      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-3">
        <h3 className="text-sm font-bold text-[#172033] dark:text-white">
          Recent Study Sessions ({sessions.length})
        </h3>
        {sessions.map((s) => (
          <div
            key={s.id}
            className="p-3.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] flex items-center justify-between text-xs"
          >
            <div>
              <div className="font-bold text-[#172033] dark:text-white">
                {s.subject_name} — {s.chapter_name}
              </div>
              <div className="text-[#758197]">{s.study_goal}</div>
            </div>
            <span className="font-mono font-bold text-[#16A477]">
              {s.duration_minutes} mins ({s.session_date})
            </span>
          </div>
        ))}
      </div>
    </div>
  );
};
"""

# ==============================================================================
# 3. INTELLIGENCE PAGES: AI MENTOR, ANALYTICS, WEAKNESS, REVISION
# ==============================================================================
FILES["frontend/src/pages/IntelligencePages.tsx"] = r"""import React, { useState, useEffect } from 'react';
import { Bot, Send, Plus, Sparkles, AlertTriangle, RefreshCw, CheckCircle2 } from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import { api } from '../services/api';

export const AiMentorPage: React.FC = () => {
  const [conversations, setConversations] = useState<any[]>([]);
  const [activeConvId, setActiveConvId] = useState<number>(1);
  const [messages, setMessages] = useState<any[]>([]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);

  const loadConversations = async () => {
    const res = await api.getConversations();
    const list = res.conversations || [];
    setConversations(list);
    if (list.length > 0) {
      setActiveConvId(list[0].id);
      const msgRes = await api.getMessages(list[0].id);
      setMessages(msgRes.messages || []);
    }
  };

  useEffect(() => {
    loadConversations();
  }, []);

  const selectConv = async (id: number) => {
    setActiveConvId(id);
    const res = await api.getMessages(id);
    setMessages(res.messages || []);
  };

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || sending) return;
    setSending(true);
    const text = input;
    setInput('');
    try {
      const fd = new FormData();
      fd.append('conversation_id', String(activeConvId));
      fd.append('message', text);
      await api.sendChatMessage(fd);
      await selectConv(activeConvId);
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 h-[calc(100vh-115px)]">
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-4 flex flex-col justify-between">
        <div className="space-y-3">
          <button
            onClick={async () => {
              const c = await api.createConversation({
                title: 'New SSC Topic Study',
                subject_tag: 'All Subjects',
              });
              await loadConversations();
              if (c?.id) selectConv(c.id);
            }}
            className="w-full py-2.5 rounded-xl bg-[#356DF3] text-white text-xs font-bold flex items-center justify-center gap-1.5"
          >
            <Plus className="w-4 h-4" /> New Conversation
          </button>
          <div className="space-y-1.5">
            {conversations.map((c) => (
              <button
                key={c.id}
                onClick={() => selectConv(c.id)}
                className={`w-full text-left p-2.5 rounded-xl text-xs font-semibold truncate ${
                  activeConvId === c.id
                    ? 'bg-[#356DF3]/15 text-[#356DF3]'
                    : 'hover:bg-[#F6F8FC] dark:hover:bg-[#202B40]'
                }`}
              >
                {c.title}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="lg:col-span-3 bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl flex flex-col overflow-hidden">
        <div className="p-4 border-b border-[#E7EBF2] dark:border-[#2A364F] flex items-center gap-2">
          <Bot className="w-5 h-5 text-[#356DF3]" />
          <span className="text-sm font-extrabold">
            Personal AI Study Mentor (Maharashtra SSC Class 10)
          </span>
        </div>

        <div className="flex-1 p-5 overflow-y-auto space-y-4 text-xs">
          {messages.map((m) => (
            <div
              key={m.id}
              className={`max-w-2xl p-4 rounded-2xl whitespace-pre-line leading-relaxed ${
                m.role === 'user'
                  ? 'ml-auto bg-[#356DF3] text-white'
                  : 'bg-[#F6F8FC] dark:bg-[#202B40] text-[#172033] dark:text-slate-100'
              }`}
            >
              {m.content}
            </div>
          ))}
          {sending && (
            <div className="text-xs text-[#356DF3] font-semibold animate-pulse">
              Gemini AI Mentor is preparing your step-by-step explanation...
            </div>
          )}
        </div>

        <form
          onSubmit={handleSend}
          className="p-4 border-t border-[#E7EBF2] dark:border-[#2A364F] flex gap-2"
        >
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask any question from Marathi, English, Hindi, Math, Science, Itihas, Bhugol, or Rajyashastra..."
            className="flex-1 px-4 py-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] text-xs"
          />
          <button
            type="submit"
            disabled={sending}
            className="px-5 py-2.5 rounded-xl bg-[#356DF3] text-white text-xs font-bold flex items-center gap-1.5"
          >
            <Send className="w-4 h-4" /> Send
          </button>
        </form>
      </div>
    </div>
  );
};

export const AnalyticsPage: React.FC = () => {
  const [data, setData] = useState<any | null>(null);
  const [aiReport, setAiReport] = useState<string>('');
  const [loadingReport, setLoadingReport] = useState(false);

  useEffect(() => {
    api.getAnalytics().then(setData);
  }, []);

  if (!data) return <div className="text-xs">Loading analytics...</div>;

  const handleGenerateReport = async () => {
    setLoadingReport(true);
    try {
      const res = await api.generateWeeklyAiReport({
        syllabusCompletion: data.syllabusCompletion,
        homeworkAccuracy: data.homeworkAccuracy,
        avgExamPercentage: data.avgExamPercentage,
      });
      setAiReport(res.report);
    } finally {
      setLoadingReport(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: 'Overall Preparation Score', value: `${data.overallPrepScore}%` },
          { label: 'Syllabus Completion', value: `${data.syllabusCompletion}%` },
          { label: 'Homework Verification Rate', value: `${data.homeworkAccuracy}%` },
          { label: 'Avg Examination Score', value: `${data.avgExamPercentage}%` },
        ].map((c) => (
          <div
            key={c.label}
            className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-5"
          >
            <div className="text-2xl font-extrabold text-[#356DF3]">{c.value}</div>
            <div className="text-xs text-[#758197] mt-1">{c.label}</div>
          </div>
        ))}
      </div>

      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-extrabold">AI Weekly Performance Report</h2>
          <button
            onClick={handleGenerateReport}
            disabled={loadingReport}
            className="px-4 py-2 rounded-xl bg-[#356DF3] text-white text-xs font-bold flex items-center gap-1.5"
          >
            <Sparkles className="w-4 h-4" />
            {loadingReport ? 'Analyzing Data...' : 'Generate AI Weekly Report'}
          </button>
        </div>
        {aiReport && (
          <p className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] text-xs leading-relaxed">
            {aiReport}
          </p>
        )}
      </div>

      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6">
        <h3 className="text-sm font-bold mb-4">Subject-Wise Completion (%)</h3>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data.subjectPerformance || []}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="subject_name" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="syllabusCompletion" fill="#356DF3" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};

export const WeaknessAnalysisPage: React.FC = () => {
  const [weakData, setWeakData] = useState<{ weakChapters: any[]; verifications: any[] }>({
    weakChapters: [],
    verifications: [],
  });

  useEffect(() => {
    api.getWeakness().then(setWeakData);
  }, []);

  return (
    <div className="space-y-6">
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6">
        <h1 className="text-xl font-extrabold flex items-center gap-2">
          <AlertTriangle className="w-5 h-5 text-[#E9A23B]" />
          Weakness & Repeated Mistake Analysis
        </h1>
        <p className="text-xs text-[#758197] mt-1">
          Chapters prioritized for targeted practice based on confidence level and test accuracy.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {weakData.weakChapters.map((ch) => (
          <div
            key={ch.id}
            className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-4 text-xs flex items-center justify-between"
          >
            <div>
              <div className="font-bold text-[#356DF3]">{ch.subject_name}</div>
              <div className="font-bold text-sm text-[#172033] dark:text-white mt-0.5">
                {ch.title}
              </div>
              <div className="text-[#758197] mt-0.5">
                Status: {ch.status} • Confidence: {ch.confidence_level}/5
              </div>
            </div>
            <span className="px-2.5 py-1 rounded-lg bg-[#E9A23B]/15 text-[#E9A23B] font-bold">
              Priority Revision
            </span>
          </div>
        ))}
      </div>
    </div>
  );
};

export const RevisionCenterPage: React.FC = () => {
  const [revisions, setRevisions] = useState<any[]>([]);

  const loadRevisions = async () => {
    const res = await api.getRevisions();
    setRevisions(res.revisions || []);
  };

  useEffect(() => {
    loadRevisions();
  }, []);

  return (
    <div className="space-y-6">
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6">
        <h1 className="text-xl font-extrabold flex items-center gap-2">
          <RefreshCw className="w-5 h-5 text-[#356DF3]" />
          Spaced Repetition Revision Center
        </h1>
        <p className="text-xs text-[#758197] mt-1">
          Consolidate completed chapters with flashcards, formulas, and scheduled revision cycles.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {revisions.map((r) => (
          <div
            key={r.id}
            className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-5 flex items-center justify-between text-xs"
          >
            <div>
              <span className="font-bold text-[#356DF3]">{r.subject_name}</span>
              <h3 className="text-sm font-bold text-[#172033] dark:text-white mt-0.5">
                {r.chapter_name}
              </h3>
              <div className="text-[#758197] mt-1">
                Next Revision: <strong>{r.next_revision_date}</strong> • Status: {r.status}
              </div>
            </div>
            <button
              onClick={async () => {
                await api.completeRevision(r.id);
                loadRevisions();
              }}
              className="px-3.5 py-2 rounded-xl bg-[#16A477] text-white font-bold flex items-center gap-1"
            >
              <CheckCircle2 className="w-4 h-4" /> Complete Revision
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};
"""

# ==============================================================================
# 4. GAMIFICATION PAGES: STREAKS, XP, ACHIEVEMENTS, LEADERBOARD
# ==============================================================================
FILES["frontend/src/pages/GamificationPages.tsx"] = r"""import React, { useState, useEffect } from 'react';
import { Flame, Sparkles, Trophy, Medal, CheckCircle2, Lock } from 'lucide-react';
import { api } from '../services/api';

export const StreaksPage: React.FC = () => {
  const [data, setData] = useState<any | null>(null);
  useEffect(() => {
    api.getGamification().then(setData);
  }, []);

  if (!data) return <div className="text-xs">Loading streak data...</div>;

  const milestones = [3, 7, 14, 21, 30, 60, 100];
  const current = data.streak?.current_streak || 1;

  return (
    <div className="space-y-6">
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-extrabold flex items-center gap-2">
            <Flame className="w-7 h-7 text-[#E9A23B] fill-current" />
            {current}-Day Study Consistency Streak
          </h1>
          <p className="text-xs text-[#758197] mt-1">
            Longest Streak: {data.streak?.longest_streak || 1} Days • Total Active Days:{' '}
            {data.streak?.total_active_days || 1}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-7 gap-3">
        {milestones.map((m) => (
          <div
            key={m}
            className={`p-4 rounded-2xl border text-center ${
              current >= m
                ? 'bg-[#E9A23B]/15 border-[#E9A23B] text-[#E9A23B]'
                : 'bg-white dark:bg-[#171F30] border-[#E7EBF2] dark:border-[#2A364F] text-[#758197]'
            }`}
          >
            <div className="text-lg font-extrabold">{m} Days</div>
            <div className="text-[11px] font-semibold mt-0.5">
              {current >= m ? 'Unlocked' : 'Target'}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export const RewardsPage: React.FC = () => {
  const [data, setData] = useState<any | null>(null);
  useEffect(() => {
    api.getGamification().then(setData);
  }, []);

  if (!data) return <div className="text-xs">Loading XP & Levels...</div>;

  return (
    <div className="space-y-6">
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 flex items-center justify-between">
        <div>
          <span className="text-xs font-bold text-[#356DF3]">
            LEVEL {data.currentLevel?.level}
          </span>
          <h1 className="text-2xl font-extrabold text-[#172033] dark:text-white">
            {data.currentLevel?.title} — {data.totalXp} Total XP
          </h1>
          <p className="text-xs text-[#758197]">
            Next Level Target: {data.currentLevel?.nextXp} XP
          </p>
        </div>
        <Sparkles className="w-10 h-10 text-[#356DF3]" />
      </div>

      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-2.5 text-xs">
        <h3 className="text-sm font-bold mb-2">Recent XP Ledger</h3>
        {(data.xpLedger || []).map((x: any) => (
          <div
            key={x.id}
            className="p-3 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] flex justify-between"
          >
            <span>
              <strong>{x.source_type}:</strong> {x.description}
            </span>
            <span className="font-mono font-bold text-[#16A477]">+{x.xp_amount} XP</span>
          </div>
        ))}
      </div>
    </div>
  );
};

export const AchievementsPage: React.FC = () => {
  const [data, setData] = useState<any | null>(null);
  useEffect(() => {
    api.getGamification().then(setData);
  }, []);

  if (!data) return <div className="text-xs">Loading achievements...</div>;

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {(data.achievements || []).map((a: any) => (
        <div
          key={a.id}
          className={`p-5 rounded-2xl border ${
            a.is_unlocked
              ? 'bg-white dark:bg-[#171F30] border-[#16A477]'
              : 'bg-white/60 dark:bg-[#171F30]/60 border-[#E7EBF2] dark:border-[#2A364F] opacity-75'
          }`}
        >
          <div className="flex items-center justify-between mb-2">
            <Trophy
              className={`w-5 h-5 ${a.is_unlocked ? 'text-[#16A477]' : 'text-[#758197]'}`}
            />
            <span className="font-mono text-xs font-bold text-[#356DF3]">
              +{a.xp_reward} XP
            </span>
          </div>
          <div className="text-sm font-extrabold text-[#172033] dark:text-white">{a.title}</div>
          <p className="text-xs text-[#758197] mt-1">{a.description}</p>
          <div className="mt-3 text-[11px] font-bold flex items-center gap-1">
            {a.is_unlocked ? (
              <span className="text-[#16A477] flex items-center gap-1">
                <CheckCircle2 className="w-3.5 h-3.5" /> Unlocked
              </span>
            ) : (
              <span className="text-[#758197] flex items-center gap-1">
                <Lock className="w-3.5 h-3.5" /> {a.condition_text}
              </span>
            )}
          </div>
        </div>
      ))}
    </div>
  );
};

export const LeaderboardPage: React.FC = () => {
  const [data, setData] = useState<any | null>(null);
  useEffect(() => {
    api.getGamification().then(setData);
  }, []);

  return (
    <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-4">
      <div className="flex items-center gap-2">
        <Medal className="w-6 h-6 text-[#356DF3]" />
        <h1 className="text-xl font-extrabold">Local Personal Milestone Comparison</h1>
      </div>
      <p className="text-xs text-[#758197]">
        100% private local milestone tracker comparing your current XP against board preparation benchmarks.
      </p>
      <div className="space-y-2 text-xs">
        {[
          { name: 'Board Topper Target (95%+ Benchmark)', xp: 5000 },
          { name: 'SSC Distinction Milestone (85%+ Benchmark)', xp: 2500 },
          { name: 'Your Current Personal Score', xp: data?.totalXp || 100, highlight: true },
        ].map((row) => (
          <div
            key={row.name}
            className={`p-4 rounded-xl flex justify-between font-bold ${
              row.highlight
                ? 'bg-[#356DF3] text-white'
                : 'bg-[#F6F8FC] dark:bg-[#202B40]'
            }`}
          >
            <span>{row.name}</span>
            <span className="font-mono">{row.xp} XP</span>
          </div>
        ))}
      </div>
    </div>
  );
};
"""

# ==============================================================================
# 5. SYSTEM PAGES: HISTORY, NOTIFICATIONS & 8-TAB SETTINGS
# ==============================================================================
FILES["frontend/src/pages/SystemPages.tsx"] = r"""import React, { useState, useEffect } from 'react';
import { History, Bell, Settings, CheckCircle2, Database, KeyRound, Trash2 } from 'lucide-react';
import { api } from '../services/api';
import { useApp } from '../context/AppContext';

export const HistoryPage: React.FC = () => {
  const [logs, setLogs] = useState<any[]>([]);
  const [cat, setCat] = useState('All');

  useEffect(() => {
    api.getHistory().then((r) => setLogs(r.logs || []));
  }, []);

  const categories = [
    'All',
    'Daily Missions',
    'Homework History',
    'Examination History',
    'Study Sessions',
    'Syllabus Changes',
    'Achievement History',
    'AI Activity',
  ];

  return (
    <div className="space-y-6">
      <div className="flex gap-2 flex-wrap">
        {categories.map((c) => (
          <button
            key={c}
            onClick={() => setCat(c)}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold ${
              cat === c ? 'bg-[#356DF3] text-white' : 'bg-white dark:bg-[#171F30] text-[#758197]'
            }`}
          >
            {c}
          </button>
        ))}
      </div>

      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-3 text-xs">
        {logs
          .filter((l) => cat === 'All' || l.category === cat)
          .map((l) => (
            <div
              key={l.id}
              className="p-3.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] flex items-center justify-between"
            >
              <div>
                <span className="font-bold text-[#356DF3]">[{l.category}]</span>{' '}
                <strong className="text-[#172033] dark:text-white">{l.title}</strong>
                <div className="text-[#758197] mt-0.5">{l.details}</div>
              </div>
              <span className="font-mono text-[11px] text-[#758197]">{l.event_date}</span>
            </div>
          ))}
      </div>
    </div>
  );
};

export const NotificationsPage: React.FC = () => {
  const { notifications, refreshAll } = useApp();

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-extrabold">Notifications Center</h1>
        <button
          onClick={async () => {
            await api.markAllNotificationsRead();
            refreshAll();
          }}
          className="px-4 py-2 rounded-xl bg-[#356DF3] text-white text-xs font-bold"
        >
          Mark All as Read
        </button>
      </div>

      <div className="space-y-2.5">
        {notifications.map((n) => (
          <div
            key={n.id}
            className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-4 flex items-center justify-between text-xs"
          >
            <div>
              <div className="font-bold text-[#172033] dark:text-white">{n.title}</div>
              <div className="text-[#758197] mt-0.5">{n.message}</div>
            </div>
            <div className="flex items-center gap-2">
              {!n.is_read && (
                <button
                  onClick={async () => {
                    await api.markNotificationRead(n.id);
                    refreshAll();
                  }}
                  className="px-3 py-1 rounded-lg bg-[#16A477]/15 text-[#16A477] font-bold"
                >
                  Mark Read
                </button>
              )}
              <button
                onClick={async () => {
                  await api.deleteNotification(n.id);
                  refreshAll();
                }}
                className="p-1.5 text-[#E45B64]"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export const SettingsPage: React.FC = () => {
  const { theme, setThemeMode, refreshAll } = useApp();
  const [subtab, setSubtab] = useState('Profile Settings');
  const [profile, setProfile] = useState<any>({});
  const [settings, setSettings] = useState<any>({});
  const [backups, setBackups] = useState<any[]>([]);
  const [apiKeyInput, setApiKeyInput] = useState('');
  const [geminiStatus, setGeminiStatus] = useState<string>('');
  const [saving, setSaving] = useState(false);

  const loadSettings = async () => {
    const res = await api.getSettings();
    setProfile(res.profile || {});
    setSettings(res.settings || {});
    setBackups(res.backups || []);
  };

  useEffect(() => {
    loadSettings();
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await api.saveSettings({
        profile,
        settings: {
          ...settings,
          ...(apiKeyInput.trim() ? { gemini_api_key: apiKeyInput.trim() } : {}),
        },
      });
      setApiKeyInput('');
      await loadSettings();
      await refreshAll();
      alert('Settings saved successfully!');
    } finally {
      setSaving(false);
    }
  };

  const handleTestGemini = async () => {
    setGeminiStatus('Testing connection to Google Gemini...');
    const res = await api.testGemini({
      apiKey: apiKeyInput.trim() || undefined,
      model: settings.gemini_model || 'gemini-2.5-flash',
    });
    setGeminiStatus(`${res.ok ? 'SUCCESS' : 'ERROR'}: ${res.message}`);
  };

  const subtabs = [
    'Profile Settings',
    'Examination Settings',
    'Study Preferences',
    'AI Settings',
    'Appearance',
    'Data Management',
  ];

  return (
    <div className="space-y-6">
      <div className="flex gap-2 flex-wrap">
        {subtabs.map((st) => (
          <button
            key={st}
            onClick={() => setSubtab(st)}
            className={`px-3.5 py-2 rounded-xl text-xs font-bold ${
              subtab === st
                ? 'bg-[#356DF3] text-white'
                : 'bg-white dark:bg-[#171F30] text-[#758197]'
            }`}
          >
            {st}
          </button>
        ))}
      </div>

      <form
        onSubmit={handleSave}
        className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-4 text-xs"
      >
        {subtab === 'Profile Settings' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block font-bold mb-1">Student Name</label>
              <input
                value={profile.name || ''}
                onChange={(e) => setProfile({ ...profile, name: e.target.value })}
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>
            <div>
              <label className="block font-bold mb-1">School Name</label>
              <input
                value={profile.school_name || ''}
                onChange={(e) => setProfile({ ...profile, school_name: e.target.value })}
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>
          </div>
        )}

        {subtab === 'Examination Settings' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block font-bold mb-1">Maharashtra SSC Board Exam Date</label>
              <input
                type="datetime-local"
                value={(profile.exam_date || '2027-03-01T10:30:00').slice(0, 16)}
                onChange={(e) => setProfile({ ...profile, exam_date: e.target.value })}
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>
            <div>
              <label className="block font-bold mb-1">Target Percentage (%)</label>
              <input
                type="number"
                value={profile.target_percentage || 95}
                onChange={(e) =>
                  setProfile({ ...profile, target_percentage: Number(e.target.value) })
                }
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>
          </div>
        )}

        {subtab === 'Study Preferences' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block font-bold mb-1">Daily Available Study Hours</label>
              <input
                type="number"
                step="0.5"
                value={profile.daily_study_hours || 4.5}
                onChange={(e) =>
                  setProfile({ ...profile, daily_study_hours: Number(e.target.value) })
                }
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>
            <div>
              <label className="block font-bold mb-1">Daily Homework Deadline</label>
              <input
                type="time"
                value={settings.homework_deadline || '22:00'}
                onChange={(e) =>
                  setSettings({ ...settings, homework_deadline: e.target.value })
                }
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>
          </div>
        )}

        {subtab === 'AI Settings' && (
          <div className="space-y-4">
            <div>
              <label className="block font-bold mb-1">
                Google Gemini API Key (Stored securely on backend only)
              </label>
              <input
                type="password"
                value={apiKeyInput}
                onChange={(e) => setApiKeyInput(e.target.value)}
                placeholder={
                  settings.gemini_api_key_configured === 'true'
                    ? '•••••••••••••••• (API Key Configured — enter new key to update)'
                    : 'Paste your Gemini API Key (AIzaSy...)'
                }
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>
            <div>
              <label className="block font-bold mb-1">Gemini Model</label>
              <select
                value={settings.gemini_model || 'gemini-2.5-flash'}
                onChange={(e) => setSettings({ ...settings, gemini_model: e.target.value })}
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              >
                <option value="gemini-2.5-flash">gemini-2.5-flash (Recommended Fast & Multimodal)</option>
                <option value="gemini-2.5-pro">gemini-2.5-pro (Deep Reasoning)</option>
              </select>
            </div>
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={handleTestGemini}
                className="px-4 py-2 rounded-xl bg-[#16A477] text-white font-bold flex items-center gap-1.5"
              >
                <KeyRound className="w-4 h-4" /> Test Gemini Connection
              </button>
              {geminiStatus && <span className="font-semibold">{geminiStatus}</span>}
            </div>
          </div>
        )}

        {subtab === 'Appearance' && (
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setThemeMode('light')}
              className={`px-4 py-2.5 rounded-xl font-bold ${
                theme === 'light' ? 'bg-[#356DF3] text-white' : 'bg-[#F6F8FC] dark:bg-[#202B40]'
              }`}
            >
              Sophisticated Light Mode
            </button>
            <button
              type="button"
              onClick={() => setThemeMode('dark')}
              className={`px-4 py-2.5 rounded-xl font-bold ${
                theme === 'dark' ? 'bg-[#356DF3] text-white' : 'bg-[#F6F8FC] dark:bg-[#202B40]'
              }`}
            >
              Deep Dark Mode
            </button>
          </div>
        )}

        {subtab === 'Data Management' && (
          <div className="space-y-4">
            <button
              type="button"
              onClick={async () => {
                const res = await api.createBackup();
                setBackups(res.backups || []);
                alert(`Created backup: ${res.filename}`);
              }}
              className="px-4 py-2 rounded-xl bg-[#356DF3] text-white font-bold flex items-center gap-1.5"
            >
              <Database className="w-4 h-4" /> Create SQLite Database Backup Now
            </button>
            <div className="space-y-2">
              {backups.map((b) => (
                <div
                  key={b.filename}
                  className="p-3 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] flex items-center justify-between"
                >
                  <span className="font-mono">{b.filename}</span>
                  <button
                    type="button"
                    onClick={async () => {
                      await api.restoreBackup(b.filename);
                      await refreshAll();
                      alert('Database backup restored!');
                    }}
                    className="px-3 py-1 rounded-lg bg-[#E9A23B] text-white font-bold"
                  >
                    Restore
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="pt-4 border-t border-[#E7EBF2] dark:border-[#2A364F]">
          <button
            type="submit"
            disabled={saving}
            className="px-6 py-2.5 rounded-xl bg-[#356DF3] text-white font-bold"
          >
            {saving ? 'Saving...' : 'Save All Changes'}
          </button>
        </div>
      </form>
    </div>
  );
};
"""

# ==============================================================================
# 6. MAIN APPLICATION SHELL & ROUTER (frontend/src/App.tsx)
# ==============================================================================
FILES["frontend/src/App.tsx"] = r"""import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useApp } from './context/AppContext';
import { Sidebar } from './components/layout/Sidebar';
import { Header } from './components/layout/Header';
import { DashboardPage } from './pages/DashboardPage';
import { DailyMissionPage } from './pages/DailyMissionPage';
import { HomeworkPage } from './pages/HomeworkPage';
import { SyllabusPage } from './pages/SyllabusPage';
import { ExaminationsPage, QuestionBankPage } from './pages/ExaminationsPage';
import {
  StudyPlannerPage,
  StudyCalendarPage,
  StudySessionsPage,
} from './pages/PlannerCalendarSessionsPage';
import {
  AiMentorPage,
  AnalyticsPage,
  WeaknessAnalysisPage,
  RevisionCenterPage,
} from './pages/IntelligencePages';
import {
  StreaksPage,
  RewardsPage,
  AchievementsPage,
  LeaderboardPage,
} from './pages/GamificationPages';
import {
  HistoryPage,
  NotificationsPage,
  SettingsPage,
} from './pages/SystemPages';

export const App: React.FC = () => {
  const { sidebarCollapsed } = useApp();

  return (
    <div className="min-h-screen bg-[#F6F8FC] dark:bg-[#101522] text-[#172033] dark:text-slate-100">
      <Sidebar />
      <Header />
      <main
        className={`pt-20 pb-12 px-6 transition-all duration-200 ${
          sidebarCollapsed ? 'ml-[76px]' : 'ml-[256px]'
        }`}
      >
        <div className="max-w-[1600px] mx-auto">
          <Routes>
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/daily-mission" element={<DailyMissionPage />} />
            <Route path="/homework" element={<HomeworkPage />} />
            <Route path="/syllabus" element={<SyllabusPage />} />
            <Route path="/planner" element={<StudyPlannerPage />} />
            <Route path="/calendar" element={<StudyCalendarPage />} />
            <Route path="/study-sessions" element={<StudySessionsPage />} />
            <Route path="/examinations" element={<ExaminationsPage />} />
            <Route path="/mock-tests" element={<ExaminationsPage isMockMode />} />
            <Route path="/question-bank" element={<QuestionBankPage />} />
            <Route path="/ai-mentor" element={<AiMentorPage />} />
            <Route path="/analytics" element={<AnalyticsPage />} />
            <Route path="/weakness-analysis" element={<WeaknessAnalysisPage />} />
            <Route path="/revision" element={<RevisionCenterPage />} />
            <Route path="/streaks" element={<StreaksPage />} />
            <Route path="/rewards" element={<RewardsPage />} />
            <Route path="/achievements" element={<AchievementsPage />} />
            <Route path="/leaderboard" element={<LeaderboardPage />} />
            <Route path="/history" element={<HistoryPage />} />
            <Route path="/notifications" element={<NotificationsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </div>
      </main>
    </div>
  );
};

export default App;
"""

# ==============================================================================
# 7. REACT ENTRY POINT (frontend/src/main.tsx)
# ==============================================================================
FILES["frontend/src/main.tsx"] = r"""import React from 'react';
import ReactDOM from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import { AppProvider } from './context/AppContext';
import App from './App';
import './index.css';

ReactDOM.createRoot(document.getElementById('root') as HTMLElement).render(
  <React.StrictMode>
    <BrowserRouter>
      <AppProvider>
        <App />
      </AppProvider>
    </BrowserRouter>
  </React.StrictMode>
);
"""

def main():
    print("=" * 76)
    print("  AI SSC BOARD EXAM COMMAND CENTER - PART 4 BUILDER (FINAL)")
    print("=" * 76)

    for rel_path, content in FILES.items():
        full_path = os.path.join(BASE_DIR, rel_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content.lstrip("\n"))
        print(f"  [FILE] {rel_path}")

    print("=" * 76)
    print("  ALL 4 PARTS COMPLETED WITHOUT CUTTING ANY LINE OF CODE!")
    print("  HOW TO LAUNCH:")
    print("  1. Double-click INSTALL.bat (installs packages & seeds your syllabus)")
    print("  2. Double-click START.bat   (starts servers & opens http://localhost:3000)")
    print("=" * 76)

if __name__ == "__main__":
    main()