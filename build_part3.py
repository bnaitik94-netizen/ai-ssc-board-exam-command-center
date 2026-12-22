#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI SSC BOARD EXAM COMMAND CENTER — PART 3 BUILDER (build_part3.py)
Generates without cutting any line of code:
1. frontend/src/types/index.ts
2. frontend/src/services/api.ts
3. frontend/src/context/AppContext.tsx
4. frontend/src/components/common/CountdownCard.tsx
5. frontend/src/components/layout/Sidebar.tsx
6. frontend/src/components/layout/Header.tsx
7. frontend/src/pages/DashboardPage.tsx
8. frontend/src/pages/DailyMissionPage.tsx
9. frontend/src/pages/HomeworkPage.tsx
10. frontend/src/pages/SyllabusPage.tsx
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FILES: dict[str, str] = {}

# ==============================================================================
# 1. TYPESCRIPT INTERFACES (frontend/src/types/index.ts)
# ==============================================================================
FILES["frontend/src/types/index.ts"] = r"""export interface StudentProfile {
  id: number;
  name: string;
  class_name: string;
  board: string;
  medium: string;
  school_name: string;
  school_start_time: string;
  school_end_time: string;
  academic_year: string;
  target_percentage: number;
  target_marks: number;
  exam_date: string;
  daily_study_hours: number;
  preferred_study_time: string;
}

export interface SyllabusMaterial {
  id: number;
  subject_id: number;
  chapter_id: number;
  material_type: string;
  title: string;
  file_path: string;
  file_name: string;
  uploaded_at: string;
}

export type ChapterStatus =
  | 'Not Started'
  | 'Learning'
  | 'Practicing'
  | 'Revision Completed'
  | 'Test Completed'
  | 'Fully Completed';

export interface Chapter {
  id: number;
  subject_id: number;
  class_level: string;
  chapter_number: number;
  title: string;
  pdf_filename: string;
  weightage_marks: number;
  importance: string;
  status: ChapterStatus;
  completion_percentage: number;
  notes_uploaded: number;
  exercise_completed: number;
  test_completed: number;
  revision_count: number;
  confidence_level: number;
  last_studied_date: string | null;
  next_revision_date: string | null;
  summary_notes: string;
  materials?: SyllabusMaterial[];
}

export interface Subject {
  id: number;
  class_level: string;
  code: string;
  name: string;
  category: string;
  icon: string;
  color: string;
  total_marks: number;
  board_paper_marks: number;
  internal_marks: number;
  display_order: number;
  totalChapters: number;
  completedChapters: number;
  inProgressChapters: number;
  remainingChapters: number;
  percentage: number;
  chapters?: Chapter[];
}

export interface DailyMission {
  id: number;
  mission_date: string;
  mission_code: string;
  subject_id: number;
  subject_name: string;
  chapter_id: number;
  chapter_name: string;
  topic: string;
  task_description: string;
  detailed_instructions: string;
  learning_objectives: string;
  required_questions: string;
  question_count: number;
  estimated_minutes: number;
  actual_minutes_spent: number;
  difficulty: string;
  priority: string;
  deadline: string;
  proof_type: string;
  status: 'Pending' | 'In Progress' | 'Completed' | 'Missed';
  is_recovery: number;
  marked_for_review: number;
}

export interface AIVerification {
  id: number;
  submission_id: number;
  homework_id: number;
  verification_status: string;
  is_relevant: number;
  is_clear_image: number;
  completion_percentage: number;
  unanswered_questions: string;
  identified_mistakes: string;
  constructive_feedback: string;
  recommended_corrections: string;
  manually_reviewed: number;
  verified_at: string;
}

export interface UploadedImage {
  id: number;
  submission_id: number;
  homework_id: number;
  file_name: string;
  relative_path: string;
  uploaded_at: string;
}

export interface HomeworkSubmission {
  id: number;
  homework_id: number;
  submitted_at: string;
  student_notes: string;
  page_count: number;
  verification_status: string;
  xp_awarded: number;
  images: UploadedImage[];
  verification: AIVerification | null;
}

export interface HomeworkTask {
  id: number;
  mission_id: number | null;
  assigned_date: string;
  subject_id: number;
  subject_name: string;
  chapter_id: number;
  chapter_name: string;
  title: string;
  instructions: string;
  questions_json: string;
  expected_pages: number;
  deadline: string;
  submission_status: string;
  verification_status: string;
  completion_estimate: number;
  is_recovery: number;
  submissions: HomeworkSubmission[];
  latestVerification: AIVerification | null;
}

export interface RecoveryMission {
  id: number;
  assigned_date: string;
  recovery_level: number;
  missed_homework_ids: string;
  title: string;
  description: string;
  quiz_questions_json: string;
  pending_recovery_minutes: number;
  recovery_points: number;
  completion_percentage: number;
  status: string;
}

export interface NotificationItem {
  id: number;
  category: string;
  title: string;
  message: string;
  action_route: string;
  is_read: number;
  created_at: string;
}
"""

# ==============================================================================
# 2. FRONTEND API SERVICE (frontend/src/services/api.ts)
# ==============================================================================
FILES["frontend/src/services/api.ts"] = r"""const BASE = '/api';

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, {
    headers: options?.body instanceof FormData ? undefined : { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const errBody = await res.json().catch(() => ({}));
    throw new Error(errBody.error || `Request failed with status ${res.status}`);
  }
  return res.json();
}

export const api = {
  getDashboard: () => request<any>('/dashboard'),

  // Syllabus
  getSyllabus: (classLevel?: string) =>
    request<{ classLevel: string; subjects: any[] }>(
      `/syllabus${classLevel ? `?classLevel=${encodeURIComponent(classLevel)}` : ''}`
    ),
  setClassLevel: (classLevel: string) =>
    request<{ ok: boolean; classLevel: string }>('/syllabus/class-level', {
      method: 'PUT',
      body: JSON.stringify({ classLevel }),
    }),
  updateChapter: (id: number, data: Record<string, any>) =>
    request<any>(`/syllabus/chapters/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  addChapter: (data: { subject_id: number; class_level: string; title: string; pdf_filename: string }) =>
    request<any>('/syllabus/chapters', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  uploadChapterMaterial: (chapterId: number, formData: FormData) =>
    request<{ ok: boolean; file_path: string }>(`/syllabus/chapters/${chapterId}/materials`, {
      method: 'POST',
      body: formData,
    }),

  // Daily Missions
  getMissions: (date?: string) =>
    request<{ today: string; missions: any[] }>(`/missions${date ? `?date=${date}` : ''}`),
  generateMissions: (date?: string) =>
    request<{ ok: boolean; missions: any[] }>('/missions/generate', {
      method: 'POST',
      body: JSON.stringify({ date }),
    }),
  updateMissionStatus: (id: number, data: { status?: string; marked_for_review?: number; actual_minutes_spent?: number }) =>
    request<any>(`/missions/${id}/status`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),

  // Homework & Recovery
  getHomework: () => request<{ tasks: any[]; recovery: any[] }>('/homework'),
  submitHomeworkImages: (homeworkId: number, formData: FormData) =>
    request<{ ok: boolean; submissionId: number; verification: any }>(`/homework/${homeworkId}/submit`, {
      method: 'POST',
      body: formData,
    }),
  manualVerifyHomework: (homeworkId: number, data: { verification_status: string; completion_percentage?: number }) =>
    request<any>(`/homework/${homeworkId}/manual-verify`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  completeRecoveryMission: (id: number) =>
    request<{ ok: boolean }>(`/recovery/${id}/complete`, { method: 'POST' }),

  // Examinations & Mock Tests
  getExaminations: () => request<{ examinations: any[] }>('/examinations'),
  getExaminationById: (id: number) => request<any>(`/examinations/${id}`),
  generateExamination: (data: Record<string, any>) =>
    request<{ ok: boolean; examId: number }>('/examinations/generate', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  saveExamAnswer: (examId: number, data: { question_id: number; student_answer: string; marked_for_review?: boolean }) =>
    request<{ ok: boolean }>(`/examinations/${examId}/save-answer`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  submitExamination: (examId: number, data: { answers: Record<number, string>; time_taken_minutes?: number }) =>
    request<{ ok: boolean; evaluation: any }>(`/examinations/${examId}/submit`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  // Question Bank
  getQuestionBank: () => request<{ questions: any[] }>('/question-bank'),
  generateQuestions: (data: { subject_name: string; chapter_name: string; question_type: string; difficulty: string }) =>
    request<{ ok: boolean; questions: any[] }>('/question-bank/generate', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  toggleBookmarkQuestion: (id: number) =>
    request<{ ok: boolean; is_bookmarked: number }>(`/question-bank/${id}/bookmark`, { method: 'PUT' }),
  markQuestionPracticed: (id: number) =>
    request<{ ok: boolean }>(`/question-bank/${id}/practice`, { method: 'PUT' }),

  // Planner, Calendar & Study Sessions
  getPlanner: (date?: string) =>
    request<{ today: string; tasks: any[] }>(`/planner${date ? `?date=${date}` : ''}`),
  addPlannerTask: (data: Record<string, any>) =>
    request<any>('/planner', { method: 'POST', body: JSON.stringify(data) }),
  updatePlannerTask: (id: number, data: Record<string, any>) =>
    request<any>(`/planner/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deletePlannerTask: (id: number) =>
    request<{ ok: boolean }>(`/planner/${id}`, { method: 'DELETE' }),
  getCalendar: () => request<any>('/calendar'),
  getStudySessions: () => request<{ sessions: any[] }>('/study-sessions'),
  createStudySession: (data: Record<string, any>) =>
    request<any>('/study-sessions', { method: 'POST', body: JSON.stringify(data) }),

  // AI Mentor
  getConversations: () => request<{ conversations: any[] }>('/mentor/conversations'),
  createConversation: (data: { title: string; subject_tag: string }) =>
    request<any>('/mentor/conversations', { method: 'POST', body: JSON.stringify(data) }),
  getMessages: (convId: number) => request<{ messages: any[] }>(`/mentor/conversations/${convId}/messages`),
  sendChatMessage: (formData: FormData) =>
    request<{ ok: boolean; message: any }>('/mentor/chat', { method: 'POST', body: formData }),

  // Analytics, Weakness & Revision
  getAnalytics: () => request<any>('/analytics'),
  generateWeeklyAiReport: (data: any) =>
    request<{ ok: boolean; report: string }>('/analytics/ai-report', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  getWeakness: () => request<{ weakChapters: any[]; verifications: any[] }>('/weakness'),
  getRevisions: () => request<{ revisions: any[] }>('/revision'),
  completeRevision: (id: number) => request<{ ok: boolean }>(`/revision/${id}/complete`, { method: 'POST' }),

  // Gamification, History, Notifications, Settings
  getGamification: () => request<any>('/gamification'),
  getHistory: () => request<{ logs: any[] }>('/history'),
  getNotifications: () => request<{ notifications: any[] }>('/notifications'),
  markNotificationRead: (id: number) => request<{ ok: boolean }>(`/notifications/${id}/read`, { method: 'PUT' }),
  markAllNotificationsRead: () => request<{ ok: boolean }>('/notifications/read-all', { method: 'PUT' }),
  deleteNotification: (id: number) => request<{ ok: boolean }>(`/notifications/${id}`, { method: 'DELETE' }),
  getSettings: () => request<any>('/settings'),
  saveSettings: (data: { profile?: any; settings?: any }) =>
    request<{ ok: boolean }>('/settings', { method: 'PUT', body: JSON.stringify(data) }),
  testGemini: (data?: { apiKey?: string; model?: string }) =>
    request<{ ok: boolean; model: string; message: string }>('/settings/test-gemini', {
      method: 'POST',
      body: JSON.stringify(data || {}),
    }),
  createBackup: () => request<{ ok: boolean; filename: string; backups: any[] }>('/settings/backup', { method: 'POST' }),
  restoreBackup: (filename: string) =>
    request<{ ok: boolean }>('/settings/restore', { method: 'POST', body: JSON.stringify({ filename }) }),
};
"""

# ==============================================================================
# 3. APPLICATION CONTEXT & LIVE COUNTDOWN ENGINE (frontend/src/context/AppContext.tsx)
# ==============================================================================
FILES["frontend/src/context/AppContext.tsx"] = r"""import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { api } from '../services/api';
import { NotificationItem, StudentProfile } from '../types';

interface CountdownState {
  days: number;
  hours: number;
  minutes: number;
  seconds: number;
  examDate: string;
  activeMilestone: string;
}

interface AppContextType {
  theme: 'light' | 'dark';
  toggleTheme: () => void;
  setThemeMode: (mode: 'light' | 'dark') => void;
  sidebarCollapsed: boolean;
  setSidebarCollapsed: (v: boolean) => void;
  profile: StudentProfile | null;
  activeClass: string;
  setActiveClass: (cls: string) => Promise<void>;
  dashboard: any | null;
  notifications: NotificationItem[];
  unreadCount: number;
  countdown: CountdownState;
  loading: boolean;
  refreshAll: () => Promise<void>;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

function computeCountdown(examDateStr: string): CountdownState {
  const target = new Date(examDateStr).getTime();
  const now = Date.now();
  const diff = Math.max(0, target - now);

  const days = Math.floor(diff / (1000 * 60 * 60 * 24));
  const hours = Math.floor((diff / (1000 * 60 * 60)) % 24);
  const minutes = Math.floor((diff / (1000 * 60)) % 60);
  const seconds = Math.floor((diff / 1000) % 60);

  let activeMilestone = '100+ Days Preparation Phase';
  if (days <= 7) activeMilestone = 'Final 7-Day Sprint';
  else if (days <= 15) activeMilestone = '15-Day Board Revision Lock';
  else if (days <= 30) activeMilestone = '30-Day Intensive Mock Phase';
  else if (days <= 60) activeMilestone = '60-Day Full Revision Milestone';
  else if (days <= 90) activeMilestone = '90-Day Syllabus Completion Target';
  else if (days <= 100) activeMilestone = '100-Day Board Countdown Milestone';

  return { days, hours, minutes, seconds, examDate: examDateStr, activeMilestone };
}

export const AppProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [theme, setTheme] = useState<'light' | 'dark'>(() => {
    const saved = localStorage.getItem('ssc_theme');
    return saved === 'dark' ? 'dark' : 'light';
  });
  const [sidebarCollapsed, setSidebarCollapsed] = useState<boolean>(false);
  const [profile, setProfile] = useState<StudentProfile | null>(null);
  const [activeClass, setActiveClassState] = useState<string>('semiClass10');
  const [dashboard, setDashboard] = useState<any | null>(null);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [examDateStr, setExamDateStr] = useState<string>('2027-03-01T10:30:00');
  const [countdown, setCountdown] = useState<CountdownState>(() =>
    computeCountdown('2027-03-01T10:30:00')
  );

  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
    localStorage.setItem('ssc_theme', theme);
  }, [theme]);

  const toggleTheme = () => setTheme((prev) => (prev === 'light' ? 'dark' : 'light'));
  const setThemeMode = (mode: 'light' | 'dark') => setTheme(mode);

  const refreshAll = useCallback(async () => {
    try {
      const [dashData, notifData] = await Promise.all([
        api.getDashboard(),
        api.getNotifications(),
      ]);
      setDashboard(dashData);
      if (dashData?.profile) {
        setProfile(dashData.profile);
        if (dashData.profile.exam_date) {
          setExamDateStr(dashData.profile.exam_date);
        }
      }
      if (dashData?.activeClass) {
        setActiveClassState(dashData.activeClass);
      }
      setNotifications(notifData?.notifications || []);
    } catch (err) {
      console.error('Error refreshing application state:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshAll();
  }, [refreshAll]);

  useEffect(() => {
    setCountdown(computeCountdown(examDateStr));
    const timer = setInterval(() => {
      setCountdown(computeCountdown(examDateStr));
    }, 1000);
    return () => clearInterval(timer);
  }, [examDateStr]);

  const setActiveClass = async (cls: string) => {
    await api.setClassLevel(cls);
    setActiveClassState(cls);
    await refreshAll();
  };

  const unreadCount = notifications.filter((n) => !n.is_read).length;

  return (
    <AppContext.Provider
      value={{
        theme,
        toggleTheme,
        setThemeMode,
        sidebarCollapsed,
        setSidebarCollapsed,
        profile,
        activeClass,
        setActiveClass,
        dashboard,
        notifications,
        unreadCount,
        countdown,
        loading,
        refreshAll,
      }}
    >
      {children}
    </AppContext.Provider>
  );
};

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used within AppProvider');
  return ctx;
}
"""

# ==============================================================================
# 4. REUSABLE BOARD EXAM COUNTDOWN COMPONENT (frontend/src/components/common/CountdownCard.tsx)
# ==============================================================================
FILES["frontend/src/components/common/CountdownCard.tsx"] = r"""import React from 'react';
import { Clock, Calendar, Flag, Settings } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useApp } from '../../context/AppContext';

export const CountdownCard: React.FC<{ compact?: boolean }> = ({ compact = false }) => {
  const { countdown, dashboard } = useApp();
  const syllabusPct = dashboard?.syllabus?.syllabusPercentage ?? 0;

  const milestones = [
    { label: '100d', days: 100 },
    { label: '90d', days: 90 },
    { label: '60d', days: 60 },
    { label: '30d', days: 30 },
    { label: '15d', days: 15 },
    { label: '7d', days: 7 },
  ];

  if (compact) {
    return (
      <div className="flex items-center gap-2.5 px-3.5 py-1.5 rounded-lg bg-[#356DF3]/10 dark:bg-[#356DF3]/20 border border-[#356DF3]/25 text-[#356DF3] dark:text-[#5A8CFF] font-mono text-xs font-semibold">
        <Clock className="w-3.5 h-3.5 shrink-0 animate-pulse" />
        <span>SSC EXAM:</span>
        <span className="font-bold">
          {countdown.days}d : {String(countdown.hours).padStart(2, '0')}h :{' '}
          {String(countdown.minutes).padStart(2, '0')}m :{' '}
          {String(countdown.seconds).padStart(2, '0')}s
        </span>
      </div>
    );
  }

  return (
    <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-full bg-[#356DF3]/10 text-[#356DF3] dark:text-[#5A8CFF] text-xs font-semibold mb-2">
            <Flag className="w-3.5 h-3.5" />
            <span>{countdown.activeMilestone}</span>
          </div>
          <h2 className="text-lg font-bold text-[#172033] dark:text-white">
            Maharashtra SSC Board Examination Countdown
          </h2>
          <p className="text-xs text-[#758197] dark:text-slate-400 flex items-center gap-1.5 mt-1">
            <Calendar className="w-3.5 h-3.5" />
            <span>
              Target Exam Date:{' '}
              <strong className="text-[#172033] dark:text-slate-200">
                {new Date(countdown.examDate).toLocaleDateString('en-IN', {
                  day: 'numeric',
                  month: 'long',
                  year: 'numeric',
                })}
              </strong>
            </span>
            <Link
              to="/settings"
              className="ml-2 inline-flex items-center gap-1 text-[#356DF3] hover:underline"
            >
              <Settings className="w-3 h-3" /> Change Date
            </Link>
          </p>
        </div>

        <div className="grid grid-cols-4 gap-3">
          {[
            { label: 'DAYS', value: countdown.days },
            { label: 'HOURS', value: String(countdown.hours).padStart(2, '0') },
            { label: 'MINUTES', value: String(countdown.minutes).padStart(2, '0') },
            { label: 'SECONDS', value: String(countdown.seconds).padStart(2, '0') },
          ].map((unit) => (
            <div
              key={unit.label}
              className="min-w-[78px] text-center px-3.5 py-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
            >
              <div className="font-mono text-2xl font-extrabold text-[#356DF3] dark:text-[#5A8CFF]">
                {unit.value}
              </div>
              <div className="text-[10px] font-semibold tracking-wider text-[#758197] dark:text-slate-400 mt-0.5">
                {unit.label}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Preparation Milestones Bar */}
      <div className="mt-5 pt-4 border-t border-[#E7EBF2] dark:border-[#2A364F] flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-2 flex-wrap">
          <span className="text-xs font-medium text-[#758197] dark:text-slate-400 mr-1">
            Milestones:
          </span>
          {milestones.map((m) => {
            const passed = countdown.days <= m.days;
            return (
              <span
                key={m.label}
                className={`px-2.5 py-0.5 rounded-md text-xs font-mono font-semibold border ${
                  passed
                    ? 'bg-[#356DF3] text-white border-[#356DF3]'
                    : 'bg-[#F6F8FC] dark:bg-[#202B40] text-[#758197] dark:text-slate-400 border-[#E7EBF2] dark:border-[#2A364F]'
                }`}
              >
                {m.label}
              </span>
            );
          })}
        </div>

        <div className="flex items-center gap-3 min-w-[220px]">
          <span className="text-xs font-medium text-[#758197] dark:text-slate-400">
            Syllabus Readiness:
          </span>
          <div className="flex-1 h-2 rounded-full bg-[#E7EBF2] dark:bg-[#202B40] overflow-hidden">
            <div
              className="h-full bg-[#16A477] transition-all duration-500"
              style={{ width: `${syllabusPct}%` }}
            />
          </div>
          <span className="text-xs font-bold text-[#16A477]">{syllabusPct}%</span>
        </div>
      </div>
    </div>
  );
};
"""

# ==============================================================================
# 5. LEFT SIDEBAR NAVIGATION (frontend/src/components/layout/Sidebar.tsx)
# ==============================================================================
FILES["frontend/src/components/layout/Sidebar.tsx"] = r"""import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Target,
  FileCheck2,
  BookOpenCheck,
  CalendarClock,
  CalendarDays,
  Timer,
  ClipboardSignature,
  FileSpreadsheet,
  Database,
  Bot,
  BarChart3,
  AlertTriangle,
  RefreshCw,
  Flame,
  Sparkles,
  Trophy,
  Medal,
  History,
  Bell,
  Settings,
  ChevronLeft,
  ChevronRight,
  GraduationCap,
} from 'lucide-react';
import { useApp } from '../../context/AppContext';

interface NavGroup {
  group: string;
  items: Array<{
    name: string;
    path: string;
    icon: React.FC<{ className?: string }>;
  }>;
}

const NAV_GROUPS: NavGroup[] = [
  {
    group: 'OVERVIEW',
    items: [{ name: 'Dashboard', path: '/dashboard', icon: LayoutDashboard }],
  },
  {
    group: 'STUDY MANAGEMENT',
    items: [
      { name: 'AI Daily Mission', path: '/daily-mission', icon: Target },
      { name: 'My Homework', path: '/homework', icon: FileCheck2 },
      { name: 'Syllabus Tracker', path: '/syllabus', icon: BookOpenCheck },
      { name: 'Study Planner', path: '/planner', icon: CalendarClock },
      { name: 'Study Calendar', path: '/calendar', icon: CalendarDays },
      { name: 'Study Sessions', path: '/study-sessions', icon: Timer },
    ],
  },
  {
    group: 'EXAMINATION',
    items: [
      { name: 'Weekly Examinations', path: '/examinations', icon: ClipboardSignature },
      { name: 'Mock Tests', path: '/mock-tests', icon: FileSpreadsheet },
      { name: 'Question Bank', path: '/question-bank', icon: Database },
    ],
  },
  {
    group: 'INTELLIGENCE',
    items: [
      { name: 'AI Study Mentor', path: '/ai-mentor', icon: Bot },
      { name: 'Performance Analytics', path: '/analytics', icon: BarChart3 },
      { name: 'Weakness Analysis', path: '/weakness-analysis', icon: AlertTriangle },
      { name: 'Revision Center', path: '/revision', icon: RefreshCw },
    ],
  },
  {
    group: 'ACHIEVEMENTS',
    items: [
      { name: 'My Streak', path: '/streaks', icon: Flame },
      { name: 'XP & Levels', path: '/rewards', icon: Sparkles },
      { name: 'Achievements', path: '/achievements', icon: Trophy },
      { name: 'Personal Milestones', path: '/leaderboard', icon: Medal },
    ],
  },
  {
    group: 'PERSONAL',
    items: [
      { name: 'History', path: '/history', icon: History },
      { name: 'Notifications', path: '/notifications', icon: Bell },
      { name: 'Settings', path: '/settings', icon: Settings },
    ],
  },
];

export const Sidebar: React.FC = () => {
  const { sidebarCollapsed, setSidebarCollapsed, profile, activeClass, countdown } = useApp();

  return (
    <aside
      className={`fixed top-0 left-0 bottom-0 z-30 flex flex-col bg-white dark:bg-[#171F30] border-r border-[#E7EBF2] dark:border-[#2A364F] transition-all duration-200 select-none ${
        sidebarCollapsed ? 'w-[76px]' : 'w-[256px]'
      }`}
    >
      {/* Top Brand Header */}
      <div className="h-16 px-4 flex items-center justify-between border-b border-[#E7EBF2] dark:border-[#2A364F]">
        <div className="flex items-center gap-3 overflow-hidden">
          <div className="w-9 h-9 rounded-xl bg-[#356DF3] flex items-center justify-center text-white shrink-0 shadow-sm">
            <GraduationCap className="w-5 h-5" />
          </div>
          {!sidebarCollapsed && (
            <div className="leading-tight truncate">
              <div className="text-xs font-extrabold tracking-tight text-[#172033] dark:text-white">
                SSC COMMAND CENTER
              </div>
              <div className="text-[10px] font-semibold tracking-wider text-[#356DF3] dark:text-[#5A8CFF]">
                AI BOARD PREPARATION
              </div>
            </div>
          )}
        </div>

        <button
          onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
          title={sidebarCollapsed ? 'Expand Sidebar' : 'Collapse Sidebar'}
          className="p-1.5 rounded-lg text-[#758197] hover:text-[#172033] dark:hover:text-white hover:bg-[#F6F8FC] dark:hover:bg-[#202B40]"
        >
          {sidebarCollapsed ? (
            <ChevronRight className="w-4 h-4" />
          ) : (
            <ChevronLeft className="w-4 h-4" />
          )}
        </button>
      </div>

      {/* Compact Countdown Pill inside Sidebar when expanded */}
      {!sidebarCollapsed && (
        <div className="px-3 pt-3">
          <div className="px-3 py-2 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] flex items-center justify-between">
            <span className="text-[11px] font-semibold text-[#758197] dark:text-slate-400">
              Board Exam In
            </span>
            <span className="font-mono text-xs font-bold text-[#356DF3] dark:text-[#5A8CFF]">
              {countdown.days}d {countdown.hours}h {countdown.minutes}m
            </span>
          </div>
        </div>
      )}

      {/* Navigation Groups */}
      <nav className="flex-1 overflow-y-auto px-3 py-3 space-y-4">
        {NAV_GROUPS.map((group) => (
          <div key={group.group}>
            {!sidebarCollapsed && (
              <div className="px-2.5 mb-1.5 text-[10px] font-bold tracking-wider text-[#758197] dark:text-slate-400 uppercase">
                {group.group}
              </div>
            )}
            <div className="space-y-0.5">
              {group.items.map((item) => {
                const Icon = item.icon;
                return (
                  <NavLink
                    key={item.path}
                    to={item.path}
                    title={sidebarCollapsed ? item.name : undefined}
                    className={({ isActive }) =>
                      `flex items-center gap-3 px-2.5 py-2 rounded-xl text-xs font-semibold transition-colors ${
                        isActive
                          ? 'bg-[#356DF3] text-white shadow-sm'
                          : 'text-[#172033] dark:text-slate-300 hover:bg-[#F6F8FC] dark:hover:bg-[#202B40]'
                      }`
                    }
                  >
                    <Icon className="w-4 h-4 shrink-0" />
                    {!sidebarCollapsed && <span className="truncate">{item.name}</span>}
                  </NavLink>
                );
              })}
            </div>
          </div>
        ))}
      </nav>

      {/* Sidebar Bottom Student Profile */}
      <div className="p-3 border-t border-[#E7EBF2] dark:border-[#2A364F]">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-full bg-[#356DF3]/15 text-[#356DF3] dark:text-[#5A8CFF] font-bold text-xs flex items-center justify-center shrink-0">
            {(profile?.name || 'NB')
              .split(' ')
              .map((n) => n[0])
              .join('')
              .slice(0, 2)}
          </div>
          {!sidebarCollapsed && (
            <div className="flex-1 min-w-0">
              <div className="text-xs font-bold text-[#172033] dark:text-white truncate">
                {profile?.name || 'Naitik Shyam Bobade'}
              </div>
              <div className="text-[11px] text-[#758197] dark:text-slate-400 truncate">
                {activeClass} | Maharashtra SSC
              </div>
            </div>
          )}
          {!sidebarCollapsed && (
            <NavLink
              to="/settings"
              title="Settings"
              className="p-1.5 rounded-lg text-[#758197] hover:text-[#172033] dark:hover:text-white hover:bg-[#F6F8FC] dark:hover:bg-[#202B40]"
            >
              <Settings className="w-4 h-4" />
            </NavLink>
          )}
        </div>
      </div>
    </aside>
  );
};
"""

# ==============================================================================
# 6. TOP NAVIGATION HEADER (frontend/src/components/layout/Header.tsx)
# ==============================================================================
FILES["frontend/src/components/layout/Header.tsx"] = r"""import React, { useState } from 'react';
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

  const pageTitle = ROUTE_TITLES[location.pathname] || 'SSC Command Center';
  const streakDays = dashboard?.streak?.current_streak || 1;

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

      {/* Center: Quick Chapter Search */}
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

# ==============================================================================
# 7. MAIN DASHBOARD PAGE (frontend/src/pages/DashboardPage.tsx)
# ==============================================================================
FILES["frontend/src/pages/DashboardPage.tsx"] = r"""import React from 'react';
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

export const DashboardPage: React.FC = () => {
  const navigate = useNavigate();
  const { dashboard, profile, activeClass, setActiveClass, loading } = useApp();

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

  const hour = new Date().getHours();
  const greeting =
    hour < 12 ? 'Good Morning' : hour < 17 ? 'Good Afternoon' : 'Good Evening';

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
            {new Date().toLocaleDateString('en-IN', {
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
        {/* Left 2 Columns: Today's AI Mission + Upcoming Exam */}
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
                No pending exams. Click "Weekly Examinations" to generate a fresh test!
              </div>
            )}
          </div>
        </div>

        {/* Right Column: Syllabus Overview + AI Mentor Recommendation */}
        <div className="space-y-6">
          {/* Syllabus Completion Card */}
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

          {/* AI Mentor Insight Card */}
          <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 shadow-sm">
            <div className="flex items-center gap-2 text-[#356DF3] dark:text-[#5A8CFF] font-bold text-sm mb-2">
              <Sparkles className="w-4 h-4" />
              <span>AI MENTOR INSIGHT</span>
            </div>
            <p className="text-xs text-[#172033] dark:text-slate-300 leading-relaxed">
              Focus on completing your active learning chapters in{' '}
              <strong>4. Math Part-1</strong>, <strong>6. Science Part-1</strong>, and{' '}
              <strong>1. Marathi</strong> today. Upload clear handwritten homework photos before
              10:00 PM to protect your <strong>{dashboard.streak?.current_streak || 1}-day</strong>{' '}
              preparation streak!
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

      {/* Bottom Row: Subject Progress Bars + Weekly Activity Chart + Recent Submissions */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Subject-wise Syllabus Progress */}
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

        {/* Weekly Activity Chart */}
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

        {/* Recent Homework Submissions */}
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
              No homework photos uploaded yet. Complete today's mission and upload your handwritten work!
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
# 8. AI DAILY MISSION PAGE (frontend/src/pages/DailyMissionPage.tsx)
# ==============================================================================
FILES["frontend/src/pages/DailyMissionPage.tsx"] = r"""import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Target,
  Sparkles,
  CheckCircle2,
  Clock,
  Upload,
  Bookmark,
  Bot,
  Eye,
  X,
  RefreshCw,
} from 'lucide-react';
import { api } from '../services/api';
import { DailyMission } from '../types';
import { useApp } from '../context/AppContext';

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
    await api.updateMissionStatus(m.id, { status });
    await loadMissions();
    await refreshAll();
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
  const pendingCount = missions.filter((m) => m.status === 'Pending' || m.status === 'In Progress').length;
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
        {filteredMissions.map((m) => (
          <div
            key={m.id}
            className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-5 flex flex-col justify-between shadow-sm"
          >
            <div>
              <div className="flex items-center justify-between gap-2 mb-3">
                <div className="flex items-center gap-2">
                  <span className="px-2.5 py-0.5 rounded-md bg-[#356DF3] text-white font-mono text-xs font-bold">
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
              {m.status !== 'Completed' && (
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
              {m.status !== 'Completed' && (
                <button
                  onClick={() => handleStatusChange(m, 'Completed')}
                  className="ml-auto px-3 py-1.5 rounded-lg bg-[#16A477]/15 text-[#16A477] text-xs font-bold flex items-center gap-1"
                >
                  <CheckCircle2 className="w-3.5 h-3.5" /> Mark Done
                </button>
              )}
            </div>
          </div>
        ))}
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
# 9. MY HOMEWORK & AI IMAGE VERIFICATION PAGE (frontend/src/pages/HomeworkPage.tsx)
# ==============================================================================
FILES["frontend/src/pages/HomeworkPage.tsx"] = r"""import React, { useState, useEffect } from 'react';
import {
  Upload,
  CheckCircle2,
  AlertTriangle,
  Eye,
  FileImage,
  ShieldAlert,
  Sparkles,
  X,
} from 'lucide-react';
import { api } from '../services/api';
import { HomeworkTask, RecoveryMission } from '../types';
import { useApp } from '../context/AppContext';

export const HomeworkPage: React.FC = () => {
  const { refreshAll } = useApp();
  const [tasks, setTasks] = useState<HomeworkTask[]>([]);
  const [recovery, setRecovery] = useState<RecoveryMission[]>([]);
  const [activeTab, setActiveTab] = useState<string>('All Homework');
  const [selectedTask, setSelectedTask] = useState<HomeworkTask | null>(null);
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [notes, setNotes] = useState<string>('');
  const [uploading, setUploading] = useState<boolean>(false);
  const [inspectTask, setInspectTask] = useState<HomeworkTask | null>(null);

  const loadHomework = async () => {
    const res = await api.getHomework();
    setTasks(res.tasks || []);
    setRecovery(res.recovery || []);
  };

  useEffect(() => {
    loadHomework();
  }, []);

  const handleUploadSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedTask || selectedFiles.length === 0) return;
    setUploading(true);
    try {
      const formData = new FormData();
      selectedFiles.forEach((f) => formData.append('images', f));
      formData.append('notes', notes);
      await api.submitHomeworkImages(selectedTask.id, formData);
      setSelectedFiles([]);
      setNotes('');
      setSelectedTask(null);
      await loadHomework();
      await refreshAll();
    } catch (err: any) {
      alert(err?.message || 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  const handleManualOverride = async (taskId: number, status: string) => {
    await api.manualVerifyHomework(taskId, {
      verification_status: status,
      completion_percentage: status === 'Verified Complete' ? 100 : 50,
    });
    await loadHomework();
    await refreshAll();
    setInspectTask(null);
  };

  const handleCompleteRecovery = async (recId: number) => {
    await api.completeRecoveryMission(recId);
    await loadHomework();
    await refreshAll();
  };

  const tabs = [
    'All Homework',
    'Pending',
    'Submitted',
    'Verified',
    'Needs Correction',
    'Missed',
    'Recovery Tasks',
  ];

  const filteredTasks = tasks.filter((t) => {
    if (activeTab === 'All Homework') return true;
    if (activeTab === 'Pending') return t.submission_status === 'Not Submitted';
    if (activeTab === 'Submitted') return t.submission_status === 'Submitted';
    if (activeTab === 'Verified') return t.verification_status === 'Verified Complete';
    if (activeTab === 'Needs Correction')
      return (
        t.verification_status === 'Needs Correction' ||
        t.verification_status === 'Partially Complete'
      );
    if (activeTab === 'Missed') return t.submission_status === 'Missed';
    return true;
  });

  return (
    <div className="space-y-6">
      {/* Overview Cards */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        {[
          { label: 'Total Assignments', value: tasks.length, color: 'text-[#356DF3]' },
          {
            label: 'Submitted',
            value: tasks.filter((t) => t.submission_status === 'Submitted').length,
            color: 'text-[#6366F1]',
          },
          {
            label: 'AI Verified Complete',
            value: tasks.filter((t) => t.verification_status === 'Verified Complete').length,
            color: 'text-[#16A477]',
          },
          {
            label: 'Pending Upload',
            value: tasks.filter((t) => t.submission_status === 'Not Submitted').length,
            color: 'text-[#E9A23B]',
          },
          {
            label: 'Missed Assignments',
            value: tasks.filter((t) => t.submission_status === 'Missed').length,
            color: 'text-[#E45B64]',
          },
        ].map((c) => (
          <div
            key={c.label}
            className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-4"
          >
            <div className={`text-2xl font-extrabold ${c.color}`}>{c.value}</div>
            <div className="text-xs font-semibold text-[#758197] mt-1">{c.label}</div>
          </div>
        ))}
      </div>

      {/* Strict Accountability Recovery Banner if Pending */}
      {recovery.filter((r) => r.status === 'Pending').map((rec) => (
        <div
          key={rec.id}
          className="bg-[#E45B64]/10 border border-[#E45B64]/30 rounded-2xl p-5 flex flex-wrap items-center justify-between gap-4"
        >
          <div className="flex items-start gap-3">
            <ShieldAlert className="w-6 h-6 text-[#E45B64] shrink-0 mt-0.5" />
            <div>
              <div className="text-sm font-extrabold text-[#E45B64]">{rec.title}</div>
              <p className="text-xs text-[#172033] dark:text-slate-200 mt-0.5">
                {rec.description} • Pending Recovery Time: {rec.pending_recovery_minutes} mins •
                Reward: +{rec.recovery_points} XP
              </p>
            </div>
          </div>
          <button
            onClick={() => handleCompleteRecovery(rec.id)}
            className="px-4 py-2 rounded-xl bg-[#E45B64] text-white text-xs font-bold hover:bg-[#E45B64]/90"
          >
            Complete Recovery Mission
          </button>
        </div>
      ))}

      {/* Tabs */}
      <div className="flex items-center gap-2 flex-wrap">
        {tabs.map((t) => (
          <button
            key={t}
            onClick={() => setActiveTab(t)}
            className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition ${
              activeTab === t
                ? 'bg-[#356DF3] text-white'
                : 'bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] text-[#758197]'
            }`}
          >
            {t}
          </button>
        ))}
      </div>

      {/* Homework Assignments Table */}
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl overflow-hidden shadow-sm">
        <table className="w-full text-left border-collapse text-xs">
          <thead>
            <tr className="bg-[#F6F8FC] dark:bg-[#202B40] text-[#758197] font-bold border-b border-[#E7EBF2] dark:border-[#2A364F]">
              <th className="py-3.5 px-4">Assignment</th>
              <th className="py-3.5 px-4">Subject & Chapter</th>
              <th className="py-3.5 px-4">Assigned / Deadline</th>
              <th className="py-3.5 px-4">Submission</th>
              <th className="py-3.5 px-4">AI Verification</th>
              <th className="py-3.5 px-4 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#E7EBF2] dark:divide-[#2A364F]">
            {filteredTasks.map((task) => (
              <tr key={task.id} className="hover:bg-[#F6F8FC]/60 dark:hover:bg-[#202B40]/40">
                <td className="py-3.5 px-4 font-bold text-[#172033] dark:text-white max-w-xs">
                  <div className="truncate">{task.title}</div>
                  <div className="text-[11px] text-[#758197] font-normal truncate mt-0.5">
                    {task.instructions}
                  </div>
                </td>
                <td className="py-3.5 px-4">
                  <div className="font-bold text-[#356DF3] dark:text-[#5A8CFF]">
                    {task.subject_name}
                  </div>
                  <div className="text-[#758197]">{task.chapter_name}</div>
                </td>
                <td className="py-3.5 px-4 font-mono text-[11px] text-[#758197]">
                  <div>Assigned: {task.assigned_date}</div>
                  <div>Due: {task.deadline}</div>
                </td>
                <td className="py-3.5 px-4">
                  <span
                    className={`px-2.5 py-1 rounded-full font-bold text-[11px] ${
                      task.submission_status === 'Submitted'
                        ? 'bg-[#356DF3]/15 text-[#356DF3]'
                        : task.submission_status === 'Missed'
                        ? 'bg-[#E45B64]/15 text-[#E45B64]'
                        : 'bg-[#E9A23B]/15 text-[#E9A23B]'
                    }`}
                  >
                    {task.submission_status}
                  </span>
                </td>
                <td className="py-3.5 px-4">
                  <span
                    className={`px-2.5 py-1 rounded-full font-bold text-[11px] ${
                      task.verification_status === 'Verified Complete'
                        ? 'bg-[#16A477]/15 text-[#16A477]'
                        : task.verification_status === 'Needs Correction'
                        ? 'bg-[#E45B64]/15 text-[#E45B64]'
                        : 'bg-[#758197]/15 text-[#758197]'
                    }`}
                  >
                    {task.verification_status} ({task.completion_estimate}%)
                  </span>
                </td>
                <td className="py-3.5 px-4 text-right space-x-2">
                  <button
                    onClick={() => setSelectedTask(task)}
                    className="px-3 py-1.5 rounded-lg bg-[#356DF3] text-white font-semibold hover:bg-[#356DF3]/90 inline-flex items-center gap-1"
                  >
                    <Upload className="w-3.5 h-3.5" /> Upload Photos
                  </button>
                  {task.submissions?.length > 0 && (
                    <button
                      onClick={() => setInspectTask(task)}
                      className="px-3 py-1.5 rounded-lg bg-[#F6F8FC] dark:bg-[#202B40] font-semibold inline-flex items-center gap-1"
                    >
                      <Eye className="w-3.5 h-3.5" /> AI Feedback
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Upload Handwritten Homework Modal */}
      {selectedTask && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <form
            onSubmit={handleUploadSubmit}
            className="w-full max-w-lg bg-white dark:bg-[#171F30] rounded-2xl p-6 shadow-2xl space-y-4"
          >
            <div className="flex items-center justify-between border-b border-[#E7EBF2] dark:border-[#2A364F] pb-3">
              <div>
                <div className="text-xs font-bold text-[#356DF3]">{selectedTask.subject_name}</div>
                <h3 className="text-base font-extrabold text-[#172033] dark:text-white">
                  Upload Handwritten Homework — {selectedTask.chapter_name}
                </h3>
              </div>
              <button type="button" onClick={() => setSelectedTask(null)}>
                <X className="w-5 h-5" />
              </button>
            </div>

            <label className="block border-2 border-dashed border-[#356DF3]/40 rounded-2xl p-6 text-center cursor-pointer hover:bg-[#F6F8FC] dark:hover:bg-[#202B40]">
              <FileImage className="w-8 h-8 text-[#356DF3] mx-auto mb-2" />
              <div className="text-xs font-bold text-[#172033] dark:text-white">
                Click or Drag & Drop Handwritten Homework Photos (JPG, PNG, WEBP)
              </div>
              <div className="text-[11px] text-[#758197] mt-1">
                Saved automatically in Homework/{selectedTask.assigned_date}/
              </div>
              <input
                type="file"
                accept="image/*"
                multiple
                onChange={(e) => setSelectedFiles(Array.from(e.target.files || []))}
                className="hidden"
              />
            </label>

            {selectedFiles.length > 0 && (
              <div className="text-xs font-semibold text-[#16A477]">
                Selected {selectedFiles.length} image(s):{' '}
                {selectedFiles.map((f) => f.name).join(', ')}
              </div>
            )}

            <textarea
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Optional student note (e.g., Solved Q1 to Q8 on 3 pages)..."
              className="w-full p-3 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] text-xs"
              rows={2}
            />

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setSelectedTask(null)}
                className="px-4 py-2 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] text-xs font-bold"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={uploading || selectedFiles.length === 0}
                className="px-5 py-2 rounded-xl bg-[#356DF3] text-white text-xs font-bold disabled:opacity-50"
              >
                {uploading ? 'Inspecting Handwriting with Gemini AI...' : 'Submit & Verify with AI'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* AI Verification Result & Image Preview Modal */}
      {inspectTask && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="w-full max-w-2xl bg-white dark:bg-[#171F30] rounded-2xl p-6 max-h-[90vh] overflow-y-auto shadow-2xl space-y-4 text-xs">
            <div className="flex items-center justify-between border-b border-[#E7EBF2] dark:border-[#2A364F] pb-3">
              <div>
                <h3 className="text-base font-extrabold text-[#172033] dark:text-white">
                  AI Verification Report — {inspectTask.subject_name} ({inspectTask.chapter_name})
                </h3>
                <div className="text-[#758197]">
                  Status: <strong>{inspectTask.verification_status}</strong> • Estimated Completion:{' '}
                  <strong>{inspectTask.completion_estimate}%</strong>
                </div>
              </div>
              <button onClick={() => setInspectTask(null)}>
                <X className="w-5 h-5" />
              </button>
            </div>

            {inspectTask.latestVerification && (
              <div className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] space-y-2">
                <div className="font-bold text-[#356DF3] flex items-center gap-1.5">
                  <Sparkles className="w-4 h-4" /> Gemini Examiner Feedback:
                </div>
                <p className="text-[#172033] dark:text-slate-200 leading-relaxed">
                  {inspectTask.latestVerification.constructive_feedback}
                </p>
              </div>
            )}

            {/* Uploaded Image Thumbnails */}
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
              {(inspectTask.submissions?.[0]?.images || []).map((img) => (
                <a
                  key={img.id}
                  href={img.relative_path}
                  target="_blank"
                  rel="noreferrer"
                  className="block border border-[#E7EBF2] dark:border-[#2A364F] rounded-xl overflow-hidden"
                >
                  <img
                    src={img.relative_path}
                    alt={img.file_name}
                    className="w-full h-36 object-cover"
                  />
                  <div className="p-2 text-[11px] truncate text-[#758197]">{img.file_name}</div>
                </a>
              ))}
            </div>

            {/* Manual Review Override Controls */}
            <div className="flex items-center justify-between pt-4 border-t border-[#E7EBF2] dark:border-[#2A364F]">
              <span className="text-[#758197]">Manual Review Override:</span>
              <div className="flex gap-2">
                <button
                  onClick={() => handleManualOverride(inspectTask.id, 'Verified Complete')}
                  className="px-3.5 py-1.5 rounded-lg bg-[#16A477] text-white font-bold"
                >
                  Mark Verified Complete (100%)
                </button>
                <button
                  onClick={() => handleManualOverride(inspectTask.id, 'Needs Correction')}
                  className="px-3.5 py-1.5 rounded-lg bg-[#E45B64] text-white font-bold"
                >
                  Mark Needs Correction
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
# 10. SYLLABUS TRACKER PAGE (frontend/src/pages/SyllabusPage.tsx)
# ==============================================================================
FILES["frontend/src/pages/SyllabusPage.tsx"] = r"""import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import {
  BookOpen,
  FileText,
  Upload,
  Plus,
  CheckCircle2,
  X,
} from 'lucide-react';
import { api } from '../services/api';
import { Subject, Chapter, ChapterStatus } from '../types';
import { useApp } from '../context/AppContext';

const STATUS_OPTIONS: ChapterStatus[] = [
  'Not Started',
  'Learning',
  'Practicing',
  'Revision Completed',
  'Test Completed',
  'Fully Completed',
];

export const SyllabusPage: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const initialQuery = searchParams.get('q') || '';
  const { activeClass, setActiveClass, refreshAll } = useApp();

  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [selectedSubjectId, setSelectedSubjectId] = useState<number | null>(null);
  const [statusFilter, setStatusFilter] = useState<string>('All Chapters');
  const [search, setSearch] = useState<string>(initialQuery);
  const [activeChapter, setActiveChapter] = useState<Chapter | null>(null);
  const [chapterSubtab, setChapterSubtab] = useState<string>('Overview');
  const [showAddModal, setShowAddModal] = useState<boolean>(false);
  const [newChTitle, setNewChTitle] = useState<string>('');
  const [newChPdf, setNewChPdf] = useState<string>('');

  const loadSyllabus = async (cls = activeClass) => {
    const res = await api.getSyllabus(cls);
    const list = res.subjects || [];
    setSubjects(list);
    if (list.length > 0 && !selectedSubjectId) {
      setSelectedSubjectId(list[0].id);
    }
  };

  useEffect(() => {
    setSelectedSubjectId(null);
    loadSyllabus(activeClass);
  }, [activeClass]);

  const currentSubject =
    subjects.find((s) => s.id === selectedSubjectId) || subjects[0] || null;

  const handleStatusChange = async (ch: Chapter, status: ChapterStatus) => {
    await api.updateChapter(ch.id, { status });
    await loadSyllabus(activeClass);
    await refreshAll();
  };

  const handleMaterialUpload = async (chId: number, e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const fd = new FormData();
    fd.append('file', file);
    fd.append('material_type', 'Notes');
    fd.append('title', file.name);
    await api.uploadChapterMaterial(chId, fd);
    await loadSyllabus(activeClass);
  };

  const handleAddChapter = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!currentSubject || !newChTitle.trim()) return;
    await api.addChapter({
      subject_id: currentSubject.id,
      class_level: activeClass,
      title: newChTitle.trim(),
      pdf_filename: newChPdf.trim() || 'custom_notes.pdf',
    });
    setNewChTitle('');
    setNewChPdf('');
    setShowAddModal(false);
    await loadSyllabus(activeClass);
    await refreshAll();
  };

  const totalChapters = subjects.reduce((a, s) => a + s.totalChapters, 0);
  const completedChapters = subjects.reduce((a, s) => a + s.completedChapters, 0);
  const inProgressChapters = subjects.reduce((a, s) => a + s.inProgressChapters, 0);
  const overallPct = totalChapters > 0 ? Math.round((completedChapters / totalChapters) * 100) : 0;

  const displayedChapters = (currentSubject?.chapters || []).filter((c) => {
    const matchesSearch =
      !search.trim() ||
      c.title.toLowerCase().includes(search.toLowerCase()) ||
      (c.pdf_filename || '').toLowerCase().includes(search.toLowerCase());
    const matchesStatus =
      statusFilter === 'All Chapters' ||
      (statusFilter === 'Completed' && c.status === 'Fully Completed') ||
      (statusFilter === 'Revision' && c.status === 'Revision Completed') ||
      c.status === statusFilter;
    return matchesSearch && matchesStatus;
  });

  return (
    <div className="space-y-6">
      {/* Top Class Selector & Overall Progress */}
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-extrabold text-[#172033] dark:text-white">
            Maharashtra State Board Syllabus Tracker ({activeClass})
          </h1>
          <p className="text-xs text-[#758197] mt-0.5">
            Total Subjects: <strong>{subjects.length}</strong> • Total Chapters:{' '}
            <strong>{totalChapters}</strong> • Completed: <strong>{completedChapters}</strong> • In
            Progress: <strong>{inProgressChapters}</strong> • Overall: <strong>{overallPct}%</strong>
          </p>
        </div>

        <div className="flex items-center gap-2">
          {(['semiClass10', 'semiClass9', 'semiClass8'] as const).map((cls) => (
            <button
              key={cls}
              onClick={() => setActiveClass(cls)}
              className={`px-3.5 py-2 rounded-xl text-xs font-bold transition ${
                activeClass === cls
                  ? 'bg-[#356DF3] text-white'
                  : 'bg-[#F6F8FC] dark:bg-[#202B40] text-[#758197]'
              }`}
            >
              {cls}
            </button>
          ))}
        </div>
      </div>

      {/* Subject Cards Grid */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        {subjects.map((subj) => {
          const isSelected = currentSubject?.id === subj.id;
          return (
            <div
              key={subj.id}
              onClick={() => setSelectedSubjectId(subj.id)}
              className={`p-4 rounded-2xl border cursor-pointer transition ${
                isSelected
                  ? 'bg-[#356DF3] text-white border-[#356DF3] shadow-md'
                  : 'bg-white dark:bg-[#171F30] border-[#E7EBF2] dark:border-[#2A364F] hover:border-[#356DF3]'
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                <BookOpen className="w-4 h-4" />
                <span className="font-mono text-xs font-bold">{subj.percentage}%</span>
              </div>
              <div className="text-xs font-extrabold truncate">{subj.name}</div>
              <div
                className={`text-[11px] mt-1 ${
                  isSelected ? 'text-white/80' : 'text-[#758197]'
                }`}
              >
                {subj.completedChapters}/{subj.totalChapters} Chapters
              </div>
            </div>
          );
        })}
      </div>

      {/* Selected Subject Chapters Panel */}
      {currentSubject && (
        <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h2 className="text-lg font-extrabold text-[#172033] dark:text-white">
                {currentSubject.name} — Chapter Tracker ({currentSubject.completedChapters}/
                {currentSubject.totalChapters} Completed)
              </h2>
            </div>

            <div className="flex items-center gap-2">
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Filter chapters or PDF..."
                className="px-3 py-1.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] text-xs"
              />
              <button
                onClick={() => setShowAddModal(true)}
                className="px-3 py-1.5 rounded-xl bg-[#356DF3] text-white text-xs font-bold flex items-center gap-1"
              >
                <Plus className="w-3.5 h-3.5" /> Add Chapter
              </button>
            </div>
          </div>

          {/* Chapter Status Filter Tabs */}
          <div className="flex items-center gap-2 flex-wrap">
            {['All Chapters', 'Not Started', 'Learning', 'Practicing', 'Revision', 'Completed'].map(
              (tab) => (
                <button
                  key={tab}
                  onClick={() => setStatusFilter(tab)}
                  className={`px-3 py-1 rounded-lg text-xs font-bold ${
                    statusFilter === tab
                      ? 'bg-[#356DF3]/15 text-[#356DF3]'
                      : 'text-[#758197] hover:bg-[#F6F8FC] dark:hover:bg-[#202B40]'
                  }`}
                >
                  {tab}
                </button>
              )
            )}
          </div>

          {/* Chapter List */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {displayedChapters.map((ch) => (
              <div
                key={ch.id}
                className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] flex flex-col justify-between gap-3"
              >
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono text-[11px] px-2 py-0.5 rounded bg-[#356DF3]/10 text-[#356DF3] font-bold">
                      {ch.pdf_filename || `Ch #${ch.chapter_number}`}
                    </span>
                    <select
                      value={ch.status}
                      onChange={(e) =>
                        handleStatusChange(ch, e.target.value as ChapterStatus)
                      }
                      className="px-2.5 py-1 rounded-lg bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] text-xs font-bold"
                    >
                      {STATUS_OPTIONS.map((st) => (
                        <option key={st} value={st}>
                          {st}
                        </option>
                      ))}
                    </select>
                  </div>

                  <h3 className="text-sm font-bold text-[#172033] dark:text-white mt-2">
                    {ch.title}
                  </h3>

                  <div className="mt-2 flex items-center gap-2">
                    <div className="flex-1 h-1.5 rounded-full bg-white dark:bg-[#171F30] overflow-hidden">
                      <div
                        className="h-full bg-[#16A477]"
                        style={{ width: `${ch.completion_percentage}%` }}
                      />
                    </div>
                    <span className="font-mono text-[11px] font-bold text-[#16A477]">
                      {ch.completion_percentage}%
                    </span>
                  </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-[#E7EBF2] dark:border-[#2A364F] text-[11px]">
                  <button
                    onClick={() => {
                      setActiveChapter(ch);
                      setChapterSubtab('Overview');
                    }}
                    className="font-bold text-[#356DF3] hover:underline flex items-center gap-1"
                  >
                    <FileText className="w-3.5 h-3.5" /> Open 6-Tab Chapter Workspace
                  </button>

                  <label className="cursor-pointer font-semibold text-[#758197] hover:text-[#172033] dark:hover:text-white flex items-center gap-1">
                    <Upload className="w-3.5 h-3.5" /> Upload PDF/Notes
                    <input
                      type="file"
                      onChange={(e) => handleMaterialUpload(ch.id, e)}
                      className="hidden"
                    />
                  </label>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Chapter 6-Subtab Detail Modal */}
      {activeChapter && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="w-full max-w-2xl bg-white dark:bg-[#171F30] rounded-2xl p-6 max-h-[88vh] overflow-y-auto shadow-2xl space-y-4 text-xs">
            <div className="flex items-center justify-between border-b border-[#E7EBF2] dark:border-[#2A364F] pb-3">
              <div>
                <span className="font-mono text-[#356DF3] font-bold">
                  PDF: {activeChapter.pdf_filename}
                </span>
                <h3 className="text-base font-extrabold text-[#172033] dark:text-white">
                  {activeChapter.title}
                </h3>
              </div>
              <button onClick={() => setActiveChapter(null)}>
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="flex gap-2 flex-wrap border-b border-[#E7EBF2] dark:border-[#2A364F] pb-2">
              {[
                'Overview',
                'Chapter Notes',
                'Exercises',
                'Practice Questions',
                'Chapter Tests',
                'Revision History',
              ].map((st) => (
                <button
                  key={st}
                  onClick={() => setChapterSubtab(st)}
                  className={`px-3 py-1.5 rounded-lg font-bold ${
                    chapterSubtab === st
                      ? 'bg-[#356DF3] text-white'
                      : 'bg-[#F6F8FC] dark:bg-[#202B40] text-[#758197]'
                  }`}
                >
                  {st}
                </button>
              ))}
            </div>

            <div className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] space-y-3">
              <div>
                <strong>Current Status:</strong> {activeChapter.status} (
                {activeChapter.completion_percentage}%)
              </div>
              <div>
                <strong>Summary & Reference:</strong> {activeChapter.summary_notes}
              </div>
              {(activeChapter.materials || []).length > 0 && (
                <div>
                  <strong>Uploaded Study Materials:</strong>
                  <ul className="list-disc pl-5 mt-1">
                    {activeChapter.materials?.map((m) => (
                      <li key={m.id}>
                        <a
                          href={m.file_path}
                          target="_blank"
                          rel="noreferrer"
                          className="text-[#356DF3] underline"
                        >
                          {m.title}
                        </a>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              <div className="flex gap-2 pt-2">
                <button
                  onClick={() => {
                    handleStatusChange(activeChapter, 'Fully Completed');
                    setActiveChapter(null);
                  }}
                  className="px-4 py-2 rounded-xl bg-[#16A477] text-white font-bold flex items-center gap-1"
                >
                  <CheckCircle2 className="w-4 h-4" /> Mark Chapter Fully Completed
                </button>
                <button
                  onClick={() => {
                    setActiveChapter(null);
                    navigate('/mock-tests');
                  }}
                  className="px-4 py-2 rounded-xl bg-[#356DF3] text-white font-bold"
                >
                  Take Chapter Test
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Add Chapter Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <form
            onSubmit={handleAddChapter}
            className="w-full max-w-md bg-white dark:bg-[#171F30] rounded-2xl p-6 space-y-4 text-xs"
          >
            <h3 className="text-base font-extrabold text-[#172033] dark:text-white">
              Add New Chapter to {currentSubject?.name}
            </h3>
            <input
              type="text"
              required
              value={newChTitle}
              onChange={(e) => setNewChTitle(e.target.value)}
              placeholder="Chapter title..."
              className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
            />
            <input
              type="text"
              value={newChPdf}
              onChange={(e) => setNewChPdf(e.target.value)}
              placeholder="PDF filename (e.g. 10mar_extra.pdf)"
              className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
            />
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setShowAddModal(false)}
                className="px-4 py-2 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] font-bold"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-4 py-2 rounded-xl bg-[#356DF3] text-white font-bold"
              >
                Save Chapter
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};
"""

def main():
    print("=" * 76)
    print("  AI SSC BOARD EXAM COMMAND CENTER - PART 3 BUILDER")
    print("=" * 76)

    for rel_path, content in FILES.items():
        full_path = os.path.join(BASE_DIR, rel_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content.lstrip("\n"))
        print(f"  [FILE] {rel_path}")

    print("=" * 76)
    print("  PART 3 COMPLETED WITHOUT CUTTING ANY LINE OF CODE!")
    print("  Next: Generate and run build_part4.py (Examinations, AI Mentor, Analytics, Gamification & Router)")
    print("=" * 76)

if __name__ == "__main__":
    main()