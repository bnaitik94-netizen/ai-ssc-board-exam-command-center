import React, { useState } from 'react';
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
