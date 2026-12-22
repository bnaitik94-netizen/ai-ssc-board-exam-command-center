import React, { useState, useEffect } from 'react';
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
