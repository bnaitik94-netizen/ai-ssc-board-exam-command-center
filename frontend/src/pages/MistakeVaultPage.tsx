import React, { useState, useEffect } from 'react';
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
