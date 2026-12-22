#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI SSC BOARD EXAM COMMAND CENTER — ONE-CLICK JOIN LIVE CLASS BUTTON
Run:
    python add_join_live_class_button.py

Upgrades without cutting any line of code:
1. backend/src/server.ts                    -> Returns saved liveClassUrl in GET /api/dashboard from SQLite application_settings.
2. frontend/src/pages/DashboardPage.tsx     -> Adds one-click "Join Live Online Class" button (opens in a new tab) + inline "Set / Edit Link" button directly on the 5:50 PM banner.
3. frontend/src/components/layout/Header.tsx -> Upgrades the 5:45 PM - 9:00 PM pulsing header pill to open your Live Online Class link directly in a new tab.
4. frontend/src/pages/SystemPages.tsx       -> Adds a "Live Online Class Link (6:00 PM - 9:00 PM)" setting under Settings -> Study Preferences.
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ==============================================================================
# 1. COMPLETE UPDATED DASHBOARD PAGE WITH ONE-CLICK JOIN LIVE CLASS BUTTON
# ==============================================================================
UPDATED_DASHBOARD_TSX = r"""import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  BookOpenCheck,
  Target,
  Flame,
  Clock,
  FileWarning,
  Trophy,
  ArrowRight,
  Sparkles,
  CheckCircle2,
  AlertCircle,
  ClipboardSignature,
  Video,
  ExternalLink,
  Pencil,
  Check,
  X,
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';
import { useApp } from '../context/AppContext';
import { CountdownCard } from '../components/common/CountdownCard';
import { api } from '../services/api';

function normalizeUrl(url: string): string {
  const trimmed = (url || '').trim();
  if (!trimmed) return '';
  if (/^https?:\/\//i.test(trimmed)) return trimmed;
  return `https://${trimmed}`;
}

export const DashboardPage: React.FC = () => {
  const navigate = useNavigate();
  const { dashboard, profile, activeClass, setActiveClass, loading, refreshAll } = useApp();

  const [editingLink, setEditingLink] = useState(false);
  const [linkDraft, setLinkDraft] = useState('');
  const [savingLink, setSavingLink] = useState(false);

  if (loading || !dashboard) {
    return (
      <div className="space-y-6 animate-pulse">
        <div className="h-36 bg-white dark:bg-[#171F30] rounded-2xl" />
        <div className="grid grid-cols-6 gap-4">
          {[1, 2, 3, 4, 5, 6].map((n) => (
            <div key={n} className="h-28 bg-white dark:bg-[#171F30] rounded-2xl" />
          ))}
        </div>
      </div>
    );
  }

  const now = new Date();
  const hour = now.getHours();
  const minute = now.getMinutes();
  const greeting =
    hour < 12 ? 'Good Morning' : hour < 17 ? 'Good Afternoon' : 'Good Evening';

  const isLiveAlertWindow = hour === 17 && minute >= 45;
  const isLiveClassActive = hour >= 18 && hour < 21;
  const liveClassUrl = normalizeUrl(dashboard.liveClassUrl || '');

  const handleOpenEditLink = () => {
    setLinkDraft(dashboard.liveClassUrl || '');
    setEditingLink(true);
  };

  const handleSaveLink = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingLink(true);
    try {
      const normalized = normalizeUrl(linkDraft);
      await api.saveSettings({ settings: { live_class_url: normalized } });
      await refreshAll();
      setEditingLink(false);
    } finally {
      setSavingLink(false);
    }
  };

  const syllabus = dashboard.syllabus || {};
  const todayMissions = dashboard.todayMissions || [];
  const pendingHw = dashboard.pendingHomework || [];
  const recentSubs = dashboard.recentSubmissions || [];
  const upcomingExams = dashboard.upcomingExams || [];
  const recoveryMissions = dashboard.recoveryMissions || [];
  const subjectProgress = syllabus.subjectProgress || [];

  const statCards = [
    {
      label: 'Syllabus Completed',
      value: `${syllabus.syllabusPercentage || 0}%`,
      sub: `${syllabus.completedChapters || 0} / ${syllabus.totalChapters || 0} chapters`,
      icon: BookOpenCheck,
      color: 'text-[#356DF3] bg-[#356DF3]/10',
      link: '/syllabus',
    },
    {
      label: "Today's Tasks",
      value: `${dashboard.todayCompletionPct || 0}%`,
      sub: `${todayMissions.filter((m: any) => m.status === 'Completed').length} of ${todayMissions.length} missions`,
      icon: Target,
      color: 'text-[#16A477] bg-[#16A477]/10',
      link: '/daily-mission',
    },
    {
      label: 'Current Streak',
      value: `${dashboard.streak?.current_streak || 1} Days`,
      sub: `Best: ${dashboard.streak?.longest_streak || 1} days`,
      icon: Flame,
      color: 'text-[#E9A23B] bg-[#E9A23B]/10',
      link: '/streaks',
    },
    {
      label: 'Total Study Hours',
      value: `${dashboard.totalStudyHours || 0} hrs`,
      sub: `${dashboard.totalXp || 0} Total XP earned`,
      icon: Clock,
      color: 'text-[#6366F1] bg-[#6366F1]/10',
      link: '/study-sessions',
    },
    {
      label: 'Pending Homework',
      value: `${pendingHw.length}`,
      sub: recoveryMissions.length > 0 ? `${recoveryMissions.length} recovery active` : 'All on track',
      icon: FileWarning,
      color: 'text-[#E45B64] bg-[#E45B64]/10',
      link: '/homework',
    },
    {
      label: 'Latest Test Score',
      value: dashboard.latestResult ? `${dashboard.latestResult.percentage}%` : 'Ready',
      sub: dashboard.latestResult
        ? `${dashboard.latestResult.obtained_marks}/${dashboard.latestResult.total_marks} marks`
        : 'Take Weekly Exam',
      icon: Trophy,
      color: 'text-[#8B5CF6] bg-[#8B5CF6]/10',
      link: '/examinations',
    },
  ];

  const chartData =
    (dashboard.activity7Days || []).length > 0
      ? dashboard.activity7Days.map((d: any) => ({
          date: d.activity_date.slice(5),
          XP: d.xp_earned || 20,
          Minutes: d.study_minutes || 30,
        }))
      : [{ date: 'Today', XP: dashboard.totalXp || 100, Minutes: 45 }];

  return (
    <div className="space-y-6">
      {/* Top Greeting Banner + Class Switcher */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-[#172033] dark:text-white">
            {greeting}, {profile?.name || 'Naitik Shyam Bobade'}
          </h1>
          <p className="text-xs text-[#758197] dark:text-slate-400 mt-0.5">
            {now.toLocaleDateString('en-IN', {
              weekday: 'long',
              day: 'numeric',
              month: 'long',
              year: 'numeric',
            })}{' '}
            • Your preparation journey continues. Stay consistent.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs font-semibold text-[#758197]">Active Syllabus:</span>
          {(['semiClass10', 'semiClass9', 'semiClass8'] as const).map((cls) => (
            <button
              key={cls}
              onClick={() => setActiveClass(cls)}
              className={`px-3 py-1.5 rounded-xl text-xs font-bold transition ${
                activeClass === cls
                  ? 'bg-[#356DF3] text-white shadow-sm'
                  : 'bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] text-[#758197]'
              }`}
            >
              {cls === 'semiClass10' ? 'Class 10 (SSC)' : cls === 'semiClass9' ? 'Class 9' : 'Class 8'}
            </button>
          ))}
        </div>
      </div>

      {/* Prominent Board Exam Countdown */}
      <CountdownCard />

      {/* Live Online Class (6:00 PM - 9:00 PM) & One-Click Join Banner */}
      <div
        className={`rounded-2xl p-4 border transition ${
          isLiveAlertWindow
            ? 'bg-[#E9A23B]/15 border-[#E9A23B]/40'
            : isLiveClassActive
            ? 'bg-[#E45B64]/10 border-[#E45B64]/35'
            : 'bg-gradient-to-r from-[#356DF3]/10 via-[#6366F1]/10 to-[#16A477]/10 border-[#356DF3]/25'
        }`}
      >
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div
              className={`p-2.5 rounded-xl text-white ${
                isLiveAlertWindow
                  ? 'bg-[#E9A23B] animate-pulse'
                  : isLiveClassActive
                  ? 'bg-[#E45B64] animate-pulse'
                  : 'bg-[#356DF3]'
              }`}
            >
              <Video className="w-5 h-5" />
            </div>
            <div>
              <div className="text-xs font-extrabold text-[#356DF3] dark:text-[#5A8CFF] uppercase tracking-wider">
                {now.getDay() === 0
                  ? 'SUNDAY FULL-DAY POWER SCHEDULE ACTIVE (SCHOOL CLOSED)'
                  : 'WEEKDAY SCHOOL (10:30–5:30) + LIVE CLASS SCHEDULE ACTIVE'}
              </div>
              <div className="text-xs text-[#172033] dark:text-slate-200 mt-0.5">
                {isLiveAlertWindow
                  ? '5:50 PM REMINDER: Your Live Online Class (6:00 PM – 9:00 PM) starts in a few minutes! Click below to join.'
                  : isLiveClassActive
                  ? 'LIVE ONLINE CLASS IN PROGRESS (6:00 PM – 9:00 PM) • Night Mission unlocks at 9:15 PM (Deadline: 10:45 PM).'
                  : '5:50 PM Live Class Reminder is armed • Live Online Classes: 6:00 PM – 9:00 PM • Night Mission: 9:15 PM – 10:15 PM.'}
              </div>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2 shrink-0">
            {liveClassUrl ? (
              <>
                <a
                  href={liveClassUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className={`px-4 py-2 rounded-xl text-white text-xs font-extrabold inline-flex items-center gap-1.5 shadow-sm transition ${
                    isLiveAlertWindow || isLiveClassActive
                      ? 'bg-[#16A477] hover:bg-[#16A477]/90'
                      : 'bg-[#356DF3] hover:bg-[#356DF3]/90'
                  }`}
                >
                  <Video className="w-4 h-4" />
                  <span>Join Live Online Class</span>
                  <ExternalLink className="w-3.5 h-3.5" />
                </a>
                <button
                  type="button"
                  onClick={handleOpenEditLink}
                  title="Change Live Online Class Link"
                  className="p-2 rounded-xl bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] text-[#758197] hover:text-[#356DF3]"
                >
                  <Pencil className="w-3.5 h-3.5" />
                </button>
              </>
            ) : (
              <button
                type="button"
                onClick={handleOpenEditLink}
                className="px-4 py-2 rounded-xl bg-[#16A477] text-white text-xs font-extrabold inline-flex items-center gap-1.5 hover:bg-[#16A477]/90 shadow-sm"
              >
                <Video className="w-4 h-4" />
                <span>Set Live Class Link</span>
              </button>
            )}

            <Link
              to="/planner"
              className="px-3.5 py-2 rounded-xl bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] text-[#172033] dark:text-white text-xs font-bold hover:border-[#356DF3]"
            >
              View Timetable
            </Link>
          </div>
        </div>

        {/* Inline Quick Link Editor */}
        {editingLink && (
          <form
            onSubmit={handleSaveLink}
            className="mt-3 pt-3 border-t border-[#356DF3]/20 flex flex-wrap items-center gap-2 text-xs"
          >
            <input
              type="text"
              value={linkDraft}
              onChange={(e) => setLinkDraft(e.target.value)}
              placeholder="Paste your online tuition class link (e.g. https://www.vedantu.com/... or Zoom/Meet URL)"
              className="flex-1 min-w-[260px] px-3 py-2 rounded-xl bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] text-[#172033] dark:text-white"
              autoFocus
            />
            <button
              type="submit"
              disabled={savingLink}
              className="px-4 py-2 rounded-xl bg-[#16A477] text-white font-bold inline-flex items-center gap-1"
            >
              <Check className="w-3.5 h-3.5" /> {savingLink ? 'Saving...' : 'Save Link'}
            </button>
            <button
              type="button"
              onClick={() => setEditingLink(false)}
              className="px-3 py-2 rounded-xl bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] font-bold inline-flex items-center gap-1"
            >
              <X className="w-3.5 h-3.5" /> Cancel
            </button>
          </form>
        )}
      </div>

      {/* 6 Compact Statistics Cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-4">
        {statCards.map((card) => {
          const Icon = card.icon;
          return (
            <div
              key={card.label}
              onClick={() => navigate(card.link)}
              className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-4 cursor-pointer hover:border-[#356DF3] transition shadow-sm"
            >
              <div className="flex items-center justify-between mb-3">
                <div className={`p-2 rounded-xl ${card.color}`}>
                  <Icon className="w-4 h-4" />
                </div>
                <ArrowRight className="w-3.5 h-3.5 text-[#758197]" />
              </div>
              <div className="text-xl font-extrabold text-[#172033] dark:text-white">
                {card.value}
              </div>
              <div className="text-xs font-semibold text-[#172033] dark:text-slate-300 mt-0.5">
                {card.label}
              </div>
              <div className="text-[11px] text-[#758197] dark:text-slate-400 mt-0.5 truncate">
                {card.sub}
              </div>
            </div>
          );
        })}
      </div>

      {/* Main 2-Column Command Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          {/* Today's AI Mission Card */}
          <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 shadow-sm">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-base font-bold text-[#172033] dark:text-white flex items-center gap-2">
                  <Target className="w-4 h-4 text-[#356DF3]" />
                  TODAY'S AI MISSION ({todayMissions.length} Tasks)
                </h2>
                <p className="text-xs text-[#758197] mt-0.5">
                  Generated dynamically from your {activeClass} syllabus progress
                </p>
              </div>
              <Link
                to="/daily-mission"
                className="px-3 py-1.5 rounded-xl bg-[#356DF3]/10 text-[#356DF3] dark:text-[#5A8CFF] text-xs font-bold hover:bg-[#356DF3] hover:text-white transition"
              >
                Open Mission Control
              </Link>
            </div>

            <div className="space-y-3">
              {todayMissions.map((m: any) => (
                <div
                  key={m.id}
                  className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] flex items-center justify-between gap-4"
                >
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2">
                      <span className="px-2 py-0.5 rounded bg-[#356DF3] text-white font-mono text-[10px] font-bold">
                        {m.mission_code}
                      </span>
                      <span className="text-xs font-bold text-[#356DF3] dark:text-[#5A8CFF]">
                        {m.subject_name}
                      </span>
                      <span className="text-[11px] px-2 py-0.5 rounded-full bg-amber-500/10 text-amber-600 font-semibold">
                        {m.estimated_minutes} min
                      </span>
                    </div>
                    <div className="text-sm font-bold text-[#172033] dark:text-white mt-1 truncate">
                      {m.chapter_name}
                    </div>
                    <div className="text-xs text-[#758197] dark:text-slate-400 mt-0.5 line-clamp-1">
                      {m.task_description}
                    </div>
                  </div>

                  <div className="flex items-center gap-2 shrink-0">
                    <span
                      className={`px-2.5 py-1 rounded-lg text-xs font-bold ${
                        m.status === 'Completed'
                          ? 'bg-[#16A477]/15 text-[#16A477]'
                          : 'bg-[#E9A23B]/15 text-[#E9A23B]'
                      }`}
                    >
                      {m.status}
                    </span>
                    <button
                      onClick={() => navigate('/homework')}
                      className="px-3 py-1.5 rounded-lg bg-[#356DF3] text-white text-xs font-semibold hover:bg-[#356DF3]/90"
                    >
                      Submit Proof
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Upcoming Weekly Examination Card */}
          <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 shadow-sm">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <ClipboardSignature className="w-5 h-5 text-[#356DF3]" />
                <h2 className="text-base font-bold text-[#172033] dark:text-white">
                  UPCOMING WEEKLY BOARD EXAMINATION
                </h2>
              </div>
              <Link to="/examinations" className="text-xs font-bold text-[#356DF3] hover:underline">
                View All Tests
              </Link>
            </div>

            {upcomingExams.length > 0 ? (
              <div className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] flex items-center justify-between">
                <div>
                  <div className="text-sm font-bold text-[#172033] dark:text-white">
                    {upcomingExams[0].title}
                  </div>
                  <div className="text-xs text-[#758197] mt-1">
                    Total Marks: <strong>{upcomingExams[0].total_marks}</strong> • Duration:{' '}
                    <strong>{upcomingExams[0].duration_minutes} mins</strong> • Pattern: Maharashtra SSC
                  </div>
                </div>
                <button
                  onClick={() => navigate(`/examinations?examId=${upcomingExams[0].id}`)}
                  className="px-4 py-2 rounded-xl bg-[#16A477] text-white text-xs font-bold hover:bg-[#16A477]/90"
                >
                  Start Examination
                </button>
              </div>
            ) : (
              <div className="text-xs text-[#758197]">
                No pending exams. Open Weekly Examinations to generate a fresh test.
              </div>
            )}
          </div>
        </div>

        {/* Right Column: Syllabus Overview + AI Mentor Insight */}
        <div className="space-y-6">
          <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 shadow-sm">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-base font-bold text-[#172033] dark:text-white">
                SYLLABUS OVERVIEW
              </h2>
              <Link to="/syllabus" className="text-xs font-bold text-[#356DF3] hover:underline">
                Open Tracker
              </Link>
            </div>

            <div className="flex items-center gap-5">
              <div className="relative w-24 h-24 rounded-full border-8 border-[#356DF3]/20 flex items-center justify-center shrink-0">
                <span className="text-xl font-extrabold text-[#356DF3] dark:text-[#5A8CFF]">
                  {syllabus.syllabusPercentage || 0}%
                </span>
              </div>
              <div className="space-y-1.5 text-xs">
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-[#16A477]" />
                  <span>
                    Completed: <strong>{syllabus.completedChapters || 0}</strong> chapters
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <Clock className="w-4 h-4 text-[#E9A23B]" />
                  <span>
                    In Progress: <strong>{syllabus.inProgressChapters || 0}</strong> chapters
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <AlertCircle className="w-4 h-4 text-[#758197]" />
                  <span>
                    Remaining: <strong>{syllabus.remainingChapters || 0}</strong> chapters
                  </span>
                </div>
              </div>
            </div>
          </div>

          <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 shadow-sm">
            <div className="flex items-center gap-2 text-[#356DF3] dark:text-[#5A8CFF] font-bold text-sm mb-2">
              <Sparkles className="w-4 h-4" />
              <span>AI MENTOR INSIGHT</span>
            </div>
            <p className="text-xs text-[#172033] dark:text-slate-300 leading-relaxed">
              Focus on completing your active learning chapters in{' '}
              <strong>4. Math Part-1</strong>, <strong>6. Science Part-1</strong>, and{' '}
              <strong>1. Marathi</strong> today. Upload clear handwritten homework photos before
              10:45 PM to protect your <strong>{dashboard.streak?.current_streak || 1}-day</strong>{' '}
              preparation streak.
            </p>
            <button
              onClick={() => navigate('/ai-mentor')}
              className="mt-4 w-full py-2 rounded-xl bg-[#356DF3]/10 text-[#356DF3] dark:text-[#5A8CFF] text-xs font-bold hover:bg-[#356DF3] hover:text-white transition"
            >
              Consult Personal AI Mentor
            </button>
          </div>
        </div>
      </div>

      {/* Bottom Row: Subject Progress + Weekly Activity + Recent Submissions */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 shadow-sm">
          <h3 className="text-sm font-bold text-[#172033] dark:text-white mb-4">
            SUBJECT-WISE SYLLABUS PROGRESS ({activeClass})
          </h3>
          <div className="space-y-3 max-h-64 overflow-y-auto pr-1">
            {subjectProgress.map((s: any) => (
              <div key={s.id} className="space-y-1">
                <div className="flex justify-between text-xs">
                  <span className="font-semibold text-[#172033] dark:text-slate-200">
                    {s.name}
                  </span>
                  <span className="font-mono text-[#758197]">
                    {s.completedChapters}/{s.totalChapters} ({s.percentage}%)
                  </span>
                </div>
                <div className="h-2 rounded-full bg-[#F6F8FC] dark:bg-[#202B40] overflow-hidden">
                  <div
                    className="h-full rounded-full transition-all"
                    style={{ width: `${s.percentage}%`, backgroundColor: s.color || '#356DF3' }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 shadow-sm">
          <h3 className="text-sm font-bold text-[#172033] dark:text-white mb-4">
            WEEKLY STUDY XP & ACTIVITY
          </h3>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E7EBF2" />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="XP" fill="#356DF3" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-bold text-[#172033] dark:text-white">
              RECENT HOMEWORK SUBMISSIONS
            </h3>
            <Link to="/homework" className="text-xs font-bold text-[#356DF3] hover:underline">
              Upload New
            </Link>
          </div>
          {recentSubs.length === 0 ? (
            <div className="text-xs text-[#758197] py-8 text-center">
              No homework photos uploaded yet. Complete today's mission and upload your handwritten work.
            </div>
          ) : (
            <div className="space-y-2.5">
              {recentSubs.map((sub: any) => (
                <div
                  key={sub.id}
                  className="p-3 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] flex items-center justify-between text-xs"
                >
                  <div className="truncate pr-2">
                    <div className="font-bold text-[#172033] dark:text-white truncate">
                      {sub.subject_name} — {sub.chapter_name}
                    </div>
                    <div className="text-[11px] text-[#758197]">
                      {sub.page_count} page(s) • {sub.verification_status}
                    </div>
                  </div>
                  <span className="px-2 py-0.5 rounded bg-[#16A477]/15 text-[#16A477] font-bold shrink-0">
                    +{sub.xp_awarded || 80} XP
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
"""

# ==============================================================================
# 2. UPDATED HEADER WITH ONE-CLICK JOIN LIVE CLASS PILL (5:45 PM - 9:00 PM)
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
  ExternalLink,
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

function normalizeUrl(url: string): string {
  const trimmed = (url || '').trim();
  if (!trimmed) return '';
  if (/^https?:\/\//i.test(trimmed)) return trimmed;
  return `https://${trimmed}`;
}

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
  const liveClassUrl = normalizeUrl(dashboard?.liveClassUrl || '');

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
            const notif = new Notification('5:50 PM Reminder: Live Online Class in 10 Mins!', {
              body: 'Click to open your 6:00 PM – 9:00 PM Live Online Class.',
            });
            notif.onclick = () => {
              if (liveClassUrl) window.open(liveClassUrl, '_blank', 'noopener,noreferrer');
            };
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
  }, [refreshAll, liveClassUrl]);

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

  const pillClasses = `flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-extrabold animate-pulse ${
    liveClassState === 'upcoming'
      ? 'bg-[#E9A23B]/20 text-[#E9A23B] border border-[#E9A23B]/40'
      : 'bg-[#E45B64]/15 text-[#E45B64] border border-[#E45B64]/30'
  }`;

  const pillText =
    liveClassState === 'upcoming'
      ? `5:50 PM ALERT: Join Live Class (starts in ${minsToClass}m)`
      : 'LIVE CLASS ACTIVE — Join Now (6:00–9:00 PM)';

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

      {/* Center: One-Click Join Live Class Pill OR Quick Search */}
      {liveClassState !== 'none' ? (
        liveClassUrl ? (
          <a
            href={liveClassUrl}
            target="_blank"
            rel="noopener noreferrer"
            className={pillClasses}
          >
            <Radio className="w-4 h-4" />
            <span>{pillText}</span>
            <ExternalLink className="w-3.5 h-3.5" />
          </a>
        ) : (
          <Link to="/settings" className={pillClasses}>
            <Radio className="w-4 h-4" />
            <span>{pillText} (Click to set URL)</span>
          </Link>
        )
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


def patch_backend_dashboard():
    server_path = os.path.join(BASE_DIR, "backend/src/server.ts")
    if not os.path.exists(server_path):
        print("[ERROR] backend/src/server.ts not found. Run build_part2.py first.")
        return

    with open(server_path, "r", encoding="utf-8") as f:
        content = f.read()

    if "liveClassUrl" not in content:
        target = "    res.json({\n      profile,\n      activeClass,"
        replacement = """    const liveClassUrl =
      (
        db
          .prepare(
            "SELECT setting_value FROM application_settings WHERE setting_key = 'live_class_url'"
          )
          .get() as any
      )?.setting_value || '';

    res.json({
      profile,
      activeClass,
      liveClassUrl,"""
        if target in content:
            content = content.replace(target, replacement, 1)
            with open(server_path, "w", encoding="utf-8", newline="\n") as f:
                f.write(content)
            print("  [UPDATED] backend/src/server.ts (GET /api/dashboard now returns liveClassUrl)")
        else:
            print("  [WARN] Could not locate res.json block in GET /api/dashboard")
    else:
        print("  [OK] backend/src/server.ts already returns liveClassUrl")


def patch_settings_ui():
    sys_path = os.path.join(BASE_DIR, "frontend/src/pages/SystemPages.tsx")
    if not os.path.exists(sys_path):
        print("[ERROR] frontend/src/pages/SystemPages.tsx not found. Run build_part4.py first.")
        return

    with open(sys_path, "r", encoding="utf-8") as f:
        content = f.read()

    if "live_class_url" not in content:
        old_prefs = """        {subtab === 'Study Preferences' && (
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
        )}"""

        new_prefs = """        {subtab === 'Study Preferences' && (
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
                value={settings.homework_deadline || '22:45'}
                onChange={(e) =>
                  setSettings({ ...settings, homework_deadline: e.target.value })
                }
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>
            <div className="md:col-span-2">
              <label className="block font-bold mb-1">
                Live Online Class URL (Opens in New Tab from 5:50 PM Banner & Header)
              </label>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={settings.live_class_url || ''}
                  onChange={(e) =>
                    setSettings({ ...settings, live_class_url: e.target.value })
                  }
                  placeholder="https://www.vedantu.com/... (or your Zoom / Google Meet class link)"
                  className="flex-1 p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
                />
                {settings.live_class_url && (
                  <a
                    href={
                      /^https?:\\/\\//i.test(settings.live_class_url)
                        ? settings.live_class_url
                        : `https://${settings.live_class_url}`
                    }
                    target="_blank"
                    rel="noopener noreferrer"
                    className="px-4 py-2.5 rounded-xl bg-[#16A477] text-white font-bold whitespace-nowrap"
                  >
                    Test Link
                  </a>
                )}
              </div>
            </div>
          </div>
        )}"""

        if old_prefs in content:
            content = content.replace(old_prefs, new_prefs, 1)
            with open(sys_path, "w", encoding="utf-8", newline="\n") as f:
                f.write(content)
            print("  [UPDATED] frontend/src/pages/SystemPages.tsx (Added Live Online Class URL setting)")
        else:
            print("  [WARN] Study Preferences block differed slightly; you can still set the URL directly on the Dashboard banner!")


def write_frontend_components():
    dash_path = os.path.join(BASE_DIR, "frontend/src/pages/DashboardPage.tsx")
    with open(dash_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(UPDATED_DASHBOARD_TSX.lstrip("\n"))
    print("  [UPDATED] frontend/src/pages/DashboardPage.tsx (Added Join Live Online Class button & inline link editor)")

    header_path = os.path.join(BASE_DIR, "frontend/src/components/layout/Header.tsx")
    with open(header_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(UPDATED_HEADER_TSX.lstrip("\n"))
    print("  [UPDATED] frontend/src/components/layout/Header.tsx (Upgraded 5:45-9:00 PM pill to open class in new tab)")


def main():
    print("=" * 76)
    print("  INSTALLING ONE-CLICK 'JOIN LIVE ONLINE CLASS' BUTTON")
    print("=" * 76)
    patch_backend_dashboard()
    write_frontend_components()
    patch_settings_ui()
    print("=" * 76)
    print("  INSTALLATION COMPLETE!")
    print("  1. Open http://localhost:3000/dashboard and click 'Set Live Class Link'")
    print("     on the banner (or update it anytime in Settings -> Study Preferences).")
    print("  2. Click 'Join Live Online Class' anytime — and clicking the 5:50 PM")
    print("     browser alert or header pill will also open your class in a new tab!")
    print("=" * 76)


if __name__ == "__main__":
    main()