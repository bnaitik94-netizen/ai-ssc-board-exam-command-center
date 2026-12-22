#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI SSC BOARD EXAM COMMAND CENTER — 15-MIN HANDWRITING TIMER & /10 ANALYTICS CHART
Run:
    python upgrade_handwriting_timer_and_chart.py

Upgrades without cutting any line of code:
1. backend/src/server.ts                  -> Extends GET /api/analytics to compute avgHandwritingScore and handwritingTrend (/10 metrics over time from SQLite).
2. frontend/src/pages/DailyMissionPage.tsx -> Adds a persistent live 15-minute countdown timer with progress bar & audio chime inside the HANDWRITING-15M card.
3. frontend/src/pages/IntelligencePages.tsx -> Adds Avg Handwriting (/10) KPI card and a multi-line Recharts Handwriting & Presentation Trend Chart (/10) in Performance Analytics.
"""

import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ==============================================================================
# 1. UPDATED GET /api/analytics ROUTE (backend/src/server.ts)
# ==============================================================================
NEW_ANALYTICS_ROUTE = r"""app.get('/api/analytics', (_req, res) => {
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

  // Extract /10 Handwriting & Presentation Trend from SQLite ai_verifications
  const verificationRows = db
    .prepare(`
      SELECT av.id, av.verified_at, av.handwriting_metrics, ht.subject_name, ht.assigned_date
      FROM ai_verifications av
      LEFT JOIN homework_tasks ht ON av.homework_id = ht.id
      ORDER BY av.id ASC
    `)
    .all() as any[];

  const handwritingTrend: Array<{
    id: number;
    date: string;
    subject: string;
    overall: number;
    neatness: number;
    shirorekha: number;
    margins: number;
    presentation: number;
  }> = [];

  verificationRows.forEach((row) => {
    try {
      const m = JSON.parse(row.handwriting_metrics || '{}');
      if (m && typeof m.overall_presentation_score === 'number' && m.overall_presentation_score > 0) {
        const rawDate = row.assigned_date || String(row.verified_at || '').slice(0, 10) || 'Recent';
        handwritingTrend.push({
          id: row.id,
          date: rawDate.slice(5),
          subject: row.subject_name || 'Handwriting',
          overall: Number(m.overall_presentation_score),
          neatness: Number(m.neatness_legibility_score || m.overall_presentation_score),
          shirorekha: Number(m.shirorekha_baseline_score || m.overall_presentation_score),
          margins: Number(m.margins_spacing_score || m.overall_presentation_score),
          presentation: Number(m.board_presentation_score || m.overall_presentation_score),
        });
      }
    } catch {
      // ignore malformed metrics
    }
  });

  const avgHandwritingScore =
    handwritingTrend.length > 0
      ? +(
          handwritingTrend.reduce((sum, item) => sum + item.overall, 0) /
          handwritingTrend.length
        ).toFixed(1)
      : null;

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
    avgHandwritingScore,
    handwritingTrend,
    totalHomework: hwTasks.length,
    verifiedHomework: verifiedHw,
    missedHomework: hwTasks.filter((h) => h.submission_status === 'Missed').length,
    subjectPerformance,
    chapters,
    testResults,
    dailyActivity,
  });
});"""

# ==============================================================================
# 2. UPDATED DAILY MISSION PAGE WITH LIVE 15-MIN HANDWRITING TIMER
# ==============================================================================
UPDATED_DAILY_MISSION_TSX = r"""import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  CheckCircle2,
  Clock,
  Upload,
  Bookmark,
  Bot,
  Eye,
  X,
  RefreshCw,
  Play,
  Pause,
  RotateCcw,
  PenTool,
} from 'lucide-react';
import { api } from '../services/api';
import { DailyMission } from '../types';
import { useApp } from '../context/AppContext';

const FIFTEEN_MINUTES = 15 * 60;

function playCompletionChime() {
  try {
    const AudioCtx = window.AudioContext || (window as any).webkitAudioContext;
    if (!AudioCtx) return;
    const ctx = new AudioCtx();
    [523.25, 659.25, 783.99].forEach((freq, idx) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, ctx.currentTime + idx * 0.16);
      gain.gain.setValueAtTime(0.12, ctx.currentTime + idx * 0.16);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + idx * 0.16 + 0.45);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(ctx.currentTime + idx * 0.16);
      osc.stop(ctx.currentTime + idx * 0.16 + 0.45);
    });
  } catch {
    // ignore audio autoplay restrictions
  }
}

const HandwritingCountdownBox: React.FC<{
  missionId: number;
  onStartSession: () => void;
  onUploadNow: () => void;
}> = ({ missionId, onStartSession, onUploadNow }) => {
  const storageKey = `ssc_handwriting_timer_${missionId}`;
  const [secondsLeft, setSecondsLeft] = useState<number>(() => {
    const saved = localStorage.getItem(storageKey);
    const parsed = saved ? Number(saved) : NaN;
    return !Number.isNaN(parsed) && parsed >= 0 && parsed <= FIFTEEN_MINUTES
      ? parsed
      : FIFTEEN_MINUTES;
  });
  const [running, setRunning] = useState<boolean>(false);

  useEffect(() => {
    localStorage.setItem(storageKey, String(secondsLeft));
  }, [secondsLeft, storageKey]);

  useEffect(() => {
    if (!running) return;
    const id = setInterval(() => {
      setSecondsLeft((prev) => {
        if (prev <= 1) {
          clearInterval(id);
          setRunning(false);
          playCompletionChime();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => clearInterval(id);
  }, [running]);

  const mins = Math.floor(secondsLeft / 60);
  const secs = secondsLeft % 60;
  const elapsedPct = Math.round(((FIFTEEN_MINUTES - secondsLeft) / FIFTEEN_MINUTES) * 100);

  return (
    <div className="mt-4 p-4 rounded-xl bg-[#356DF3]/5 dark:bg-[#202B40] border border-[#356DF3]/25 space-y-3">
      <div className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <div className="p-1.5 rounded-lg bg-[#356DF3] text-white">
            <PenTool className="w-3.5 h-3.5" />
          </div>
          <div>
            <div className="text-[11px] font-extrabold text-[#356DF3] dark:text-[#5A8CFF] uppercase tracking-wider">
              Live 15-Minute Handwriting Timer
            </div>
            <div className="text-[11px] text-[#758197] dark:text-slate-400">
              {secondsLeft === 0
                ? '15 minutes complete! Upload your page photo for /10 AI scoring.'
                : running
                ? 'Focus on clean Shirorekha, straight margins & neat spacing...'
                : 'Press Start when your ruled page & pen are ready'}
            </div>
          </div>
        </div>

        <div
          className={`font-mono text-2xl font-extrabold px-3 py-1 rounded-xl ${
            secondsLeft === 0
              ? 'bg-[#16A477]/15 text-[#16A477]'
              : 'bg-white dark:bg-[#171F30] text-[#356DF3] dark:text-[#5A8CFF] border border-[#E7EBF2] dark:border-[#2A364F]'
          }`}
        >
          {String(mins).padStart(2, '0')}:{String(secs).padStart(2, '0')}
        </div>
      </div>

      {/* Progress Bar */}
      <div className="h-2 rounded-full bg-white dark:bg-[#171F30] overflow-hidden border border-[#E7EBF2] dark:border-[#2A364F]">
        <div
          className={`h-full transition-all duration-500 ${
            secondsLeft === 0 ? 'bg-[#16A477]' : 'bg-[#356DF3]'
          }`}
          style={{ width: `${elapsedPct}%` }}
        />
      </div>

      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => {
              if (!running && secondsLeft === FIFTEEN_MINUTES) {
                onStartSession();
              }
              setRunning((r) => !r);
            }}
            disabled={secondsLeft === 0}
            className="px-3.5 py-1.5 rounded-lg bg-[#356DF3] text-white text-xs font-bold flex items-center gap-1.5 disabled:opacity-40"
          >
            {running ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
            {running ? 'Pause' : secondsLeft < FIFTEEN_MINUTES ? 'Resume' : 'Start 15:00'}
          </button>

          <button
            type="button"
            onClick={() => {
              setRunning(false);
              setSecondsLeft(FIFTEEN_MINUTES);
            }}
            className="px-3 py-1.5 rounded-lg bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] text-xs font-semibold flex items-center gap-1"
          >
            <RotateCcw className="w-3.5 h-3.5" /> Reset
          </button>
        </div>

        {secondsLeft === 0 ? (
          <button
            type="button"
            onClick={onUploadNow}
            className="px-3.5 py-1.5 rounded-lg bg-[#16A477] text-white text-xs font-bold flex items-center gap-1.5 animate-pulse"
          >
            <Upload className="w-3.5 h-3.5" /> Upload Page for /10 Score
          </button>
        ) : (
          <span className="font-mono text-[11px] font-bold text-[#758197]">
            {elapsedPct}% elapsed
          </span>
        )}
      </div>
    </div>
  );
};

export const DailyMissionPage: React.FC = () => {
  const navigate = useNavigate();
  const { refreshAll } = useApp();
  const [missions, setMissions] = useState<DailyMission[]>([]);
  const [today, setToday] = useState<string>('');
  const [filter, setFilter] = useState<string>('All');
  const [selectedMission, setSelectedMission] = useState<DailyMission | null>(null);
  const [generating, setGenerating] = useState<boolean>(false);

  const loadMissions = async () => {
    const res = await api.getMissions();
    setMissions(res.missions || []);
    setToday(res.today || '');
  };

  useEffect(() => {
    loadMissions();
  }, []);

  const handleRegenerate = async () => {
    setGenerating(true);
    try {
      await api.generateMissions(today);
      await loadMissions();
      await refreshAll();
    } finally {
      setGenerating(false);
    }
  };

  const handleStatusChange = async (m: DailyMission, status: string) => {
    try {
      await api.updateMissionStatus(m.id, { status });
      await loadMissions();
      await refreshAll();
    } catch (err: any) {
      alert(err?.message || 'Unable to update mission status.');
    }
  };

  const handleToggleReview = async (m: DailyMission) => {
    await api.updateMissionStatus(m.id, { marked_for_review: m.marked_for_review ? 0 : 1 });
    await loadMissions();
  };

  const filteredMissions = missions.filter((m) => {
    if (filter === 'All') return true;
    if (filter === 'Recovery') return m.is_recovery === 1;
    return m.status === filter;
  });

  const totalTime = missions
    .filter((m) => m.mission_date === today)
    .reduce((acc, m) => acc + Number(m.estimated_minutes || 40), 0);
  const completedCount = missions.filter((m) => m.status === 'Completed').length;
  const pendingCount = missions.filter(
    (m) => m.status === 'Pending' || m.status === 'In Progress'
  ).length;
  const missedCount = missions.filter((m) => m.status === 'Missed').length;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="text-xs font-bold text-[#356DF3] uppercase tracking-wider">
            MISSION CONTROL • {today}
          </div>
          <h1 className="text-xl font-extrabold text-[#172033] dark:text-white mt-0.5">
            AI Daily Mission
          </h1>
          <p className="text-xs text-[#758197] mt-0.5">
            Your personalized study plan, generated dynamically from your syllabus and performance.
          </p>
        </div>

        <button
          onClick={handleRegenerate}
          disabled={generating}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-[#356DF3] text-white text-xs font-bold hover:bg-[#356DF3]/90 disabled:opacity-50 shadow-sm"
        >
          <RefreshCw className={`w-4 h-4 ${generating ? 'animate-spin' : ''}`} />
          <span>{generating ? 'Generating with Gemini AI...' : 'Generate / Add New AI Mission'}</span>
        </button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        {[
          { label: 'Total Missions', value: missions.length, color: 'text-[#356DF3]' },
          { label: 'Completed', value: completedCount, color: 'text-[#16A477]' },
          { label: 'Pending', value: pendingCount, color: 'text-[#E9A23B]' },
          { label: 'Missed', value: missedCount, color: 'text-[#E45B64]' },
          { label: "Today's Est. Time", value: `${totalTime} mins`, color: 'text-[#6366F1]' },
        ].map((s) => (
          <div
            key={s.label}
            className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-4"
          >
            <div className={`text-2xl font-extrabold ${s.color}`}>{s.value}</div>
            <div className="text-xs font-semibold text-[#758197] mt-1">{s.label}</div>
          </div>
        ))}
      </div>

      {/* Filter Tabs */}
      <div className="flex items-center gap-2 flex-wrap">
        {['All', 'Pending', 'In Progress', 'Completed', 'Missed', 'Recovery'].map((tab) => (
          <button
            key={tab}
            onClick={() => setFilter(tab)}
            className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition ${
              filter === tab
                ? 'bg-[#356DF3] text-white'
                : 'bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] text-[#758197]'
            }`}
          >
            {tab}
          </button>
        ))}
      </div>

      {/* Mission Cards Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {filteredMissions.map((m) => {
          const isHandwriting =
            m.mission_code === 'HANDWRITING-15M' ||
            String(m.chapter_name).includes('15-Minute Board Handwriting');

          return (
            <div
              key={m.id}
              className={`bg-white dark:bg-[#171F30] border rounded-2xl p-5 flex flex-col justify-between shadow-sm ${
                isHandwriting
                  ? 'border-[#356DF3]/50 ring-1 ring-[#356DF3]/20'
                  : 'border-[#E7EBF2] dark:border-[#2A364F]'
              }`}
            >
              <div>
                <div className="flex items-center justify-between gap-2 mb-3">
                  <div className="flex items-center gap-2">
                    <span
                      className={`px-2.5 py-0.5 rounded-md text-white font-mono text-xs font-bold ${
                        isHandwriting ? 'bg-[#E45B64]' : 'bg-[#356DF3]'
                      }`}
                    >
                      {m.mission_code}
                    </span>
                    <span className="text-xs font-bold text-[#356DF3] dark:text-[#5A8CFF]">
                      {m.subject_name}
                    </span>
                    <span className="text-[11px] text-[#758197] font-mono">({m.mission_date})</span>
                  </div>

                  <span
                    className={`px-2.5 py-0.5 rounded-full text-xs font-bold ${
                      m.status === 'Completed'
                        ? 'bg-[#16A477]/15 text-[#16A477]'
                        : m.status === 'Missed'
                        ? 'bg-[#E45B64]/15 text-[#E45B64]'
                        : 'bg-[#E9A23B]/15 text-[#E9A23B]'
                    }`}
                  >
                    {m.status}
                  </span>
                </div>

                <h3 className="text-base font-bold text-[#172033] dark:text-white">
                  {m.chapter_name}
                </h3>
                <p className="text-xs font-semibold text-[#172033] dark:text-slate-300 mt-1">
                  {m.task_description}
                </p>
                <p className="text-xs text-[#758197] dark:text-slate-400 mt-2 whitespace-pre-line line-clamp-3">
                  {m.detailed_instructions}
                </p>

                {/* Built-in Live 15-Minute Countdown Timer for Permanent Handwriting Card */}
                {isHandwriting && m.status !== 'Completed' && (
                  <HandwritingCountdownBox
                    missionId={m.id}
                    onStartSession={() => handleStatusChange(m, 'In Progress')}
                    onUploadNow={() => navigate('/homework')}
                  />
                )}

                <div className="mt-4 flex flex-wrap items-center gap-3 text-[11px] text-[#758197]">
                  <span className="flex items-center gap-1">
                    <Clock className="w-3.5 h-3.5 text-[#356DF3]" /> {m.estimated_minutes} mins
                  </span>
                  <span>• Questions: {m.question_count}</span>
                  <span>• Priority: {m.priority}</span>
                  <span>• Deadline: {m.deadline}</span>
                </div>
              </div>

              <div className="mt-5 pt-4 border-t border-[#E7EBF2] dark:border-[#2A364F] flex flex-wrap items-center gap-2">
                {m.status !== 'Completed' && !isHandwriting && (
                  <button
                    onClick={() => handleStatusChange(m, 'In Progress')}
                    className="px-3 py-1.5 rounded-lg bg-[#356DF3] text-white text-xs font-semibold hover:bg-[#356DF3]/90"
                  >
                    Start Mission
                  </button>
                )}
                <button
                  onClick={() => setSelectedMission(m)}
                  className="px-3 py-1.5 rounded-lg bg-[#F6F8FC] dark:bg-[#202B40] text-xs font-semibold flex items-center gap-1"
                >
                  <Eye className="w-3.5 h-3.5" /> View Instructions
                </button>
                <button
                  onClick={() => navigate('/homework')}
                  className="px-3 py-1.5 rounded-lg bg-[#16A477] text-white text-xs font-semibold flex items-center gap-1"
                >
                  <Upload className="w-3.5 h-3.5" /> Upload Homework
                </button>
                <button
                  onClick={() => handleToggleReview(m)}
                  className={`p-1.5 rounded-lg border ${
                    m.marked_for_review
                      ? 'border-[#E9A23B] text-[#E9A23B]'
                      : 'border-[#E7EBF2] dark:border-[#2A364F] text-[#758197]'
                  }`}
                  title="Mark for Review"
                >
                  <Bookmark className="w-4 h-4" />
                </button>
                <button
                  onClick={() => navigate('/ai-mentor')}
                  className="p-1.5 rounded-lg border border-[#E7EBF2] dark:border-[#2A364F] text-[#356DF3]"
                  title="Ask AI Mentor"
                >
                  <Bot className="w-4 h-4" />
                </button>
                {m.status !== 'Completed' &&
                  (isHandwriting ? (
                    <button
                      onClick={() => navigate('/homework')}
                      className="ml-auto px-3 py-1.5 rounded-lg bg-[#E45B64]/15 text-[#E45B64] text-xs font-extrabold flex items-center gap-1 border border-[#E45B64]/30"
                      title="Manual completion is locked. You must upload a photo of your 15-minute handwriting!"
                    >
                      <Upload className="w-3.5 h-3.5" /> Photo Required (15m Handwriting)
                    </button>
                  ) : (
                    <button
                      onClick={() => handleStatusChange(m, 'Completed')}
                      className="ml-auto px-3 py-1.5 rounded-lg bg-[#16A477]/15 text-[#16A477] text-xs font-bold flex items-center gap-1"
                    >
                      <CheckCircle2 className="w-3.5 h-3.5" /> Mark Done
                    </button>
                  ))}
              </div>
            </div>
          );
        })}
      </div>

      {/* Mission Detail Drawer */}
      {selectedMission && (
        <div className="fixed inset-0 z-50 bg-black/50 flex justify-end">
          <div className="w-full max-w-xl bg-white dark:bg-[#171F30] h-full p-6 overflow-y-auto shadow-2xl">
            <div className="flex items-center justify-between pb-4 border-b border-[#E7EBF2] dark:border-[#2A364F]">
              <div>
                <span className="text-xs font-bold text-[#356DF3]">
                  {selectedMission.mission_code} • {selectedMission.subject_name}
                </span>
                <h2 className="text-lg font-extrabold text-[#172033] dark:text-white mt-0.5">
                  {selectedMission.chapter_name}
                </h2>
              </div>
              <button
                onClick={() => setSelectedMission(null)}
                className="p-2 rounded-lg hover:bg-[#F6F8FC] dark:hover:bg-[#202B40]"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="mt-5 space-y-4 text-xs">
              <div className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40]">
                <div className="font-bold text-[#172033] dark:text-white mb-1">
                  Detailed Homework Instructions:
                </div>
                <p className="text-[#758197] dark:text-slate-300 whitespace-pre-line leading-relaxed">
                  {selectedMission.detailed_instructions}
                </p>
              </div>

              <div className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40]">
                <div className="font-bold text-[#172033] dark:text-white mb-2">
                  Required Questions to Solve in Notebook:
                </div>
                <ul className="list-disc pl-5 space-y-1.5 text-[#758197] dark:text-slate-300">
                  {(() => {
                    try {
                      const arr = JSON.parse(selectedMission.required_questions || '[]');
                      return arr.length > 0
                        ? arr.map((q: string, i: number) => <li key={i}>{q}</li>)
                        : [<li key="d">Solve {selectedMission.question_count} textbook questions.</li>];
                    } catch {
                      return <li>Solve {selectedMission.question_count} textbook questions.</li>;
                    }
                  })()}
                </ul>
              </div>

              <div className="flex gap-3 pt-4">
                <button
                  onClick={() => {
                    setSelectedMission(null);
                    navigate('/homework');
                  }}
                  className="flex-1 py-2.5 rounded-xl bg-[#356DF3] text-white font-bold"
                >
                  Upload Handwritten Homework Photos
                </button>
                <button
                  onClick={() => {
                    setSelectedMission(null);
                    navigate('/ai-mentor');
                  }}
                  className="px-4 py-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] font-bold"
                >
                  Ask Gemini
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
"""

# ==============================================================================
# 3. UPDATED INTELLIGENCE PAGES WITH /10 HANDWRITING TREND CHART
# ==============================================================================
UPDATED_INTELLIGENCE_TSX = r"""import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Bot,
  Send,
  Plus,
  Sparkles,
  AlertTriangle,
  RefreshCw,
  CheckCircle2,
  PenTool,
  Upload,
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  Legend,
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
  const navigate = useNavigate();
  const [data, setData] = useState<any | null>(null);
  const [aiReport, setAiReport] = useState<string>('');
  const [loadingReport, setLoadingReport] = useState(false);

  useEffect(() => {
    api.getAnalytics().then(setData);
  }, []);

  if (!data) return <div className="text-xs">Loading analytics...</div>;

  const hwTrend = data.handwritingTrend || [];

  const handleGenerateReport = async () => {
    setLoadingReport(true);
    try {
      const res = await api.generateWeeklyAiReport({
        syllabusCompletion: data.syllabusCompletion,
        homeworkAccuracy: data.homeworkAccuracy,
        avgExamPercentage: data.avgExamPercentage,
        avgHandwritingScore: data.avgHandwritingScore,
      });
      setAiReport(res.report);
    } finally {
      setLoadingReport(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top 5 KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        {[
          { label: 'Overall Preparation Score', value: `${data.overallPrepScore}%`, color: 'text-[#356DF3]' },
          { label: 'Syllabus Completion', value: `${data.syllabusCompletion}%`, color: 'text-[#16A477]' },
          { label: 'Homework Verification Rate', value: `${data.homeworkAccuracy}%`, color: 'text-[#6366F1]' },
          { label: 'Avg Examination Score', value: `${data.avgExamPercentage}%`, color: 'text-[#E9A23B]' },
          {
            label: 'Avg Handwriting Score',
            value: data.avgHandwritingScore !== null ? `${data.avgHandwritingScore}/10` : 'No Data',
            color: 'text-[#16A477]',
          },
        ].map((c) => (
          <div
            key={c.label}
            className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-5"
          >
            <div className={`text-2xl font-extrabold ${c.color}`}>{c.value}</div>
            <div className="text-xs text-[#758197] mt-1">{c.label}</div>
          </div>
        ))}
      </div>

      {/* AI Weekly Performance Report */}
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

      {/* /10 Handwriting & Board Presentation Progress Trend Chart */}
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="text-sm font-extrabold text-[#172033] dark:text-white flex items-center gap-2">
              <PenTool className="w-4 h-4 text-[#16A477]" />
              Board Handwriting & Presentation Progress Trend (/10)
            </h3>
            <p className="text-xs text-[#758197] mt-0.5">
              Tracks Neatness, Shirorekha/Baseline alignment, Margins, and Board Presentation across verified uploads.
            </p>
          </div>
          {data.avgHandwritingScore !== null && (
            <span className="px-3 py-1 rounded-lg bg-[#16A477]/15 text-[#16A477] font-mono text-xs font-extrabold">
              Average: {data.avgHandwritingScore} / 10 ({hwTrend.length} graded)
            </span>
          )}
        </div>

        {hwTrend.length === 0 ? (
          <div className="p-8 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] text-center space-y-3">
            <div className="text-xs font-bold text-[#172033] dark:text-white">
              No AI-graded handwriting submissions recorded yet.
            </div>
            <p className="text-xs text-[#758197] max-w-md mx-auto">
              Complete your 15-minute daily handwriting drill and upload a clear page photo in My Homework to start plotting your /10 presentation trend.
            </p>
            <button
              onClick={() => navigate('/homework')}
              className="px-4 py-2 rounded-xl bg-[#356DF3] text-white text-xs font-bold inline-flex items-center gap-1.5"
            >
              <Upload className="w-3.5 h-3.5" /> Upload Handwriting Photo
            </button>
          </div>
        ) : (
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={hwTrend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E7EBF2" />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 10]} ticks={[0, 2, 4, 6, 8, 10]} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend wrapperStyle={{ fontSize: '12px' }} />
                <Line
                  type="monotone"
                  dataKey="overall"
                  name="Overall (/10)"
                  stroke="#356DF3"
                  strokeWidth={3}
                  dot={{ r: 4 }}
                />
                <Line
                  type="monotone"
                  dataKey="neatness"
                  name="Neatness"
                  stroke="#16A477"
                  strokeWidth={2}
                />
                <Line
                  type="monotone"
                  dataKey="shirorekha"
                  name="Shirorekha / Baseline"
                  stroke="#E9A23B"
                  strokeWidth={2}
                />
                <Line
                  type="monotone"
                  dataKey="margins"
                  name="Margins & Spacing"
                  stroke="#8B5CF6"
                  strokeWidth={2}
                />
                <Line
                  type="monotone"
                  dataKey="presentation"
                  name="Presentation"
                  stroke="#EC4899"
                  strokeWidth={2}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      {/* Subject-Wise Syllabus Completion Chart */}
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6">
        <h3 className="text-sm font-bold mb-4">Subject-Wise Syllabus Completion (%)</h3>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data.subjectPerformance || []}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E7EBF2" />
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


def patch_server_analytics():
    server_path = os.path.join(BASE_DIR, "backend/src/server.ts")
    if not os.path.exists(server_path):
        print("[ERROR] backend/src/server.ts not found. Run build_part2.py first.")
        return

    with open(server_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Guarantee handwriting_metrics migration exists even if previous scorer script wasn't run yet
    if "handwriting_metrics" not in content:
        content = content.replace(
            "  await initializeDatabase();\n  await seedDatabase();",
            '  await initializeDatabase();\n  try {\n    db.exec("ALTER TABLE ai_verifications ADD COLUMN handwriting_metrics TEXT NOT NULL DEFAULT \'{}\'");\n  } catch {}\n  await seedDatabase();',
        )

    pattern = re.compile(
        r"app\.get\('/api/analytics', \(_req, res\) => \{[\s\S]*?\n\}\);",
        re.MULTILINE,
    )

    if pattern.search(content):
        content = pattern.sub(NEW_ANALYTICS_ROUTE, content, count=1)
        with open(server_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("  [UPDATED] backend/src/server.ts (GET /api/analytics now returns handwritingTrend & avgHandwritingScore)")
    else:
        print("  [WARN] Could not locate GET /api/analytics route in server.ts")


def write_frontend_files():
    dm_path = os.path.join(BASE_DIR, "frontend/src/pages/DailyMissionPage.tsx")
    with open(dm_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(UPDATED_DAILY_MISSION_TSX.lstrip("\n"))
    print("  [UPDATED] frontend/src/pages/DailyMissionPage.tsx (Live 15-Minute Handwriting Timer + Audio Chime)")

    intel_path = os.path.join(BASE_DIR, "frontend/src/pages/IntelligencePages.tsx")
    with open(intel_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(UPDATED_INTELLIGENCE_TSX.lstrip("\n"))
    print("  [UPDATED] frontend/src/pages/IntelligencePages.tsx (/10 Handwriting Trend Chart in Performance Analytics)")


def main():
    print("=" * 76)
    print("  INSTALLING 15-MIN HANDWRITING TIMER & /10 ANALYTICS TREND CHART")
    print("=" * 76)
    patch_server_analytics()
    write_frontend_files()
    print("=" * 76)
    print("  UPGRADE COMPLETE!")
    print("  1. Open http://localhost:3000/daily-mission -> Use the live 15:00 timer")
    print("     directly inside your HANDWRITING-15M card.")
    print("  2. Open http://localhost:3000/analytics -> Track your /10 Neatness,")
    print("     Shirorekha, Margins, and Presentation trend over time.")
    print("=" * 76)


if __name__ == "__main__":
    main()