#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI SSC BOARD EXAM COMMAND CENTER — OFFICIAL MSBSHSE SSC 2027 TIMETABLE SYNC
Run:
    python sync_ssc_2027_timetable.py

What this script updates without cutting any line of code:
1. .env & .env.example                          -> Sets BOARD_EXAM_DATE=2027-02-15T11:00:00
2. backend/src/db/timetableSeed.ts              -> New module creating & seeding the `board_timetable` SQLite table with Practical Window (Jan 28 - Feb 13, 2027) and all 9 official Theory Exam papers (Feb 15 - Mar 15, 2027).
3. backend/src/server.ts                        -> Auto-runs timetable migration on startup, adds GET /api/timetable & PUT /api/timetable/:id, injects boardTimetable into /api/dashboard and /api/calendar, and switches /api/planner into Practical Prep or Exam Gap-Day Revision Mode automatically during Jan 28 – Mar 15, 2027.
4. frontend/src/services/api.ts                 -> Adds getBoardTimetable() and updateBoardTimetableItem().
5. frontend/src/context/AppContext.tsx          -> Updates initial fallback exam date to 2027-02-15T11:00:00.
6. frontend/src/components/common/CountdownCard.tsx -> Adds live Practical Exam countdown badge + expandable Subject-Wise 2027 Countdown Strip (days remaining & gap days for every paper).
7. frontend/src/pages/PlannerCalendarSessionsPage.tsx -> Upgrades Study Calendar with an interactive Official 2027 SSC Timetable & Practical Dates panel + one-click date jump, and shows Gap-Day Revision banners in Study Planner.
"""

import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ==============================================================================
# 1. NEW BACKEND MODULE: backend/src/db/timetableSeed.ts
# ==============================================================================
TIMETABLE_SEED_TS = r"""import { db } from './database';

export interface BoardPaperSeed {
  code: string;
  event_type: 'Practical' | 'Theory';
  subject_name: string;
  paper_title: string;
  exam_date: string;
  end_date: string;
  day_name: string;
  exam_timing: string;
  marks: number;
  gap_days: number;
  notes: string;
  display_order: number;
}

export const OFFICIAL_SSC_2027_TIMETABLE: BoardPaperSeed[] = [
  {
    code: 'PRAC-2027',
    event_type: 'Practical',
    subject_name: 'All Subjects (Practicals & Orals)',
    paper_title: 'Practical, Oral & Internal Assessments Window',
    exam_date: '2027-01-28',
    end_date: '2027-02-13',
    day_name: 'Thu – Sat',
    exam_timing: 'School Schedule (20 Marks Internal)',
    marks: 20,
    gap_days: 0,
    notes: 'Complete Science journals, Math assignments, and Marathi/English/Hindi orals before Feb 13.',
    display_order: 1,
  },
  {
    code: 'SSC-01',
    event_type: 'Theory',
    subject_name: '1. Marathi',
    paper_title: 'First Language: Marathi (Index 01)',
    exam_date: '2027-02-15',
    end_date: '2027-02-15',
    day_name: 'Monday',
    exam_timing: '11:00 AM – 02:00 PM',
    marks: 80,
    gap_days: 1,
    notes: 'Opening Board Paper. Revise स्थूलवाचन, काव्यरसग्रहण, व्याकरण (16M) & उपयोजित लेखन (24M).',
    display_order: 2,
  },
  {
    code: 'SSC-17',
    event_type: 'Theory',
    subject_name: '2. English',
    paper_title: 'English — Third / First Language',
    exam_date: '2027-02-22',
    end_date: '2027-02-22',
    day_name: 'Monday',
    exam_timing: '11:00 AM – 02:00 PM',
    marks: 80,
    gap_days: 6,
    notes: '6 Full Gap Days! Master Poem Appreciation, Language Study, and Writing Skills (25M).',
    display_order: 3,
  },
  {
    code: 'SSC-15',
    event_type: 'Theory',
    subject_name: '3. Hindi',
    paper_title: 'Hindi — Second / Third Language',
    exam_date: '2027-02-24',
    end_date: '2027-02-24',
    day_name: 'Wednesday',
    exam_timing: '11:00 AM – 02:00 PM',
    marks: 80,
    gap_days: 1,
    notes: '1 Gap Day (Feb 23). Pre-revise Hindi grammar & writing formats during the English gap.',
    display_order: 4,
  },
  {
    code: 'SSC-71A',
    event_type: 'Theory',
    subject_name: '4. Math Part-1',
    paper_title: 'Mathematics Part I – Algebra (Code 71)',
    exam_date: '2027-03-02',
    end_date: '2027-03-02',
    day_name: 'Tuesday',
    exam_timing: '11:00 AM – 01:00 PM',
    marks: 40,
    gap_days: 5,
    notes: '5 Full Gap Days! Solve Q4 & Q5 HOTS, Cramer’s Rule, Quadratic word problems, and Statistics graphs.',
    display_order: 5,
  },
  {
    code: 'SSC-71B',
    event_type: 'Theory',
    subject_name: '5. Math Part-2',
    paper_title: 'Mathematics Part II – Geometry (Code 71)',
    exam_date: '2027-03-04',
    end_date: '2027-03-04',
    day_name: 'Thursday',
    exam_timing: '11:00 AM – 01:00 PM',
    marks: 40,
    gap_days: 1,
    notes: '1 Gap Day (Mar 3). Revise BPT, Circle theorems, Geometric Constructions, Trigonometry & Mensuration formulas.',
    display_order: 6,
  },
  {
    code: 'SSC-72A',
    event_type: 'Theory',
    subject_name: '6. Science Part-1',
    paper_title: 'Science and Technology Part I (Code 72)',
    exam_date: '2027-03-08',
    end_date: '2027-03-08',
    day_name: 'Monday',
    exam_timing: '11:00 AM – 01:00 PM',
    marks: 40,
    gap_days: 3,
    notes: '3 Gap Days! Practice Physics numericals, Ray Diagrams, Chemical Equations, Metallurgy & Carbon IUPAC.',
    display_order: 7,
  },
  {
    code: 'SSC-72B',
    event_type: 'Theory',
    subject_name: '7. Science Part-2',
    paper_title: 'Science and Technology Part II (Code 72)',
    exam_date: '2027-03-11',
    end_date: '2027-03-11',
    day_name: 'Thursday',
    exam_timing: '11:00 AM – 01:00 PM',
    marks: 40,
    gap_days: 2,
    notes: '2 Gap Days! Revise Biology diagrams, Life Processes cycles, Animal Classification & Green Energy flowcharts.',
    display_order: 8,
  },
  {
    code: 'SSC-73A',
    event_type: 'Theory',
    subject_name: '8. Itihas & 10. Rajyashastra',
    paper_title: 'Social Sciences Paper I – History & Political Science (Code 73)',
    exam_date: '2027-03-13',
    end_date: '2027-03-13',
    day_name: 'Saturday',
    exam_timing: '11:00 AM – 01:00 PM',
    marks: 40,
    gap_days: 1,
    notes: '1 Gap Day (Mar 12). Focus on concept charts (संकल्पनाचित्र), Give Reasons, and Political Science short notes.',
    display_order: 9,
  },
  {
    code: 'SSC-73B',
    event_type: 'Theory',
    subject_name: '9. Bhugol',
    paper_title: 'Social Sciences Paper II – Geography (Code 73)',
    exam_date: '2027-03-15',
    end_date: '2027-03-15',
    day_name: 'Monday',
    exam_timing: '11:00 AM – 01:00 PM',
    marks: 40,
    gap_days: 1,
    notes: 'Final Board Paper! Practice India & Brazil Map Marking, Graph Reading/Drawing, and Geographical Reasons.',
    display_order: 10,
  },
];

export function ensureBoardTimetableInitialized(): void {
  db.exec(`
    CREATE TABLE IF NOT EXISTS board_timetable (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      code TEXT NOT NULL UNIQUE,
      event_type TEXT NOT NULL DEFAULT 'Theory',
      subject_name TEXT NOT NULL,
      paper_title TEXT NOT NULL,
      exam_date TEXT NOT NULL,
      end_date TEXT NOT NULL,
      day_name TEXT NOT NULL,
      exam_timing TEXT NOT NULL,
      marks INTEGER NOT NULL DEFAULT 40,
      gap_days INTEGER NOT NULL DEFAULT 1,
      status TEXT NOT NULL DEFAULT 'Upcoming',
      notes TEXT NOT NULL DEFAULT '',
      display_order INTEGER NOT NULL DEFAULT 1
    );
  `);

  const countRow = db.prepare('SELECT COUNT(*) as c FROM board_timetable').get() as { c: number };
  if (!countRow || countRow.c === 0) {
    for (const item of OFFICIAL_SSC_2027_TIMETABLE) {
      db.prepare(`
        INSERT INTO board_timetable (
          code, event_type, subject_name, paper_title, exam_date, end_date,
          day_name, exam_timing, marks, gap_days, status, notes, display_order
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Upcoming', ?, ?)
      `).run(
        item.code,
        item.event_type,
        item.subject_name,
        item.paper_title,
        item.exam_date,
        item.end_date,
        item.day_name,
        item.exam_timing,
        item.marks,
        item.gap_days,
        item.notes,
        item.display_order
      );
    }
  }

  // Update default exam date in student_profile if still on old placeholder date
  const prof = db.prepare('SELECT exam_date FROM student_profile WHERE id = 1').get() as
    | { exam_date: string }
    | undefined;
  if (prof && (prof.exam_date === '2027-03-01T10:30:00' || !prof.exam_date)) {
    db.prepare("UPDATE student_profile SET exam_date = '2027-02-15T11:00:00' WHERE id = 1").run();
  }
}

export function getEnrichedBoardTimetable() {
  const rows = db
    .prepare('SELECT * FROM board_timetable ORDER BY display_order ASC')
    .all() as any[];

  const nowMs = Date.now();
  return rows.map((row) => {
    const startTarget = new Date(`${row.exam_date}T11:00:00`).getTime();
    const diffMs = startTarget - nowMs;
    const daysRemaining = Math.max(0, Math.ceil(diffMs / (1000 * 60 * 60 * 24)));
    return {
      ...row,
      daysRemaining,
      isPast: diffMs < 0 && row.status !== 'Upcoming',
    };
  });
}

export function getGapDayScheduleForDate(dateStr: string): Array<string[]> | null {
  // Practical window: Jan 28 - Feb 13, 2027
  if (dateStr >= '2027-01-28' && dateStr <= '2027-02-13') {
    return [
      ['06:30', '08:30', '1. Marathi / 2. English / 3. Hindi', 'Language Practicals & Orals', 'Practical Prep', 'Oral Reading, Listening Skill & Viva Revision (Practical Window)'],
      ['09:00', '10:30', '6. Science Part-1 & Part-2', 'Science Practical Experiments', 'Practical Prep', 'Revise Practical Journal Diagrams, Observations & Viva Questions'],
      ['11:00', '16:00', 'School Practical / Internal Exams', 'MSBSHSE Practical Window (Jan 28 – Feb 13)', 'Practical', 'Attend Scheduled School Practical, Oral & Internal Assessments'],
      ['17:50', '18:00', 'Live Class Prep', '5:50 PM Reminder Alert', 'Reminder', '10-Minute Prep Before 6:00 PM Live Online Revision Class'],
      ['18:00', '21:00', 'Live Online Classes', 'Final Board Marathon Batch', 'Live Class', 'Live Online Revision Classes (6:00 PM – 9:00 PM)'],
      ['21:15', '22:15', '1. Marathi (Feb 15 Opening Paper)', 'Pre-Exam Countdown Prep', 'Revision', 'Solve 1 Marathi Section / Writing Skill for Feb 15 Opening Paper'],
      ['22:15', '22:30', 'Marathi / English / Hindi', 'HANDWRITING-15M (Photo Required)', 'Handwriting', 'Permanent 15-Minute Board Presentation Drill & Photo Upload'],
    ];
  }

  // Official Theory Exam & Gap-Day Window: Feb 14 - Mar 15, 2027
  if (dateStr >= '2027-02-14' && dateStr <= '2027-03-15') {
    const papers = db
      .prepare("SELECT * FROM board_timetable WHERE event_type = 'Theory' ORDER BY exam_date ASC")
      .all() as any[];

    const examToday = papers.find((p) => p.exam_date === dateStr);
    const nextPaper = papers.find((p) => p.exam_date > dateStr);

    if (examToday) {
      return [
        ['06:30', '08:30', examToday.subject_name, examToday.paper_title, 'Final Revision', `Morning Formula / Keyword Quick Scan for Today's Board Exam (${examToday.subject_name})`],
        ['08:30', '10:00', 'Exam Hall Prep', 'Hall Ticket, Pens, Geometry Box & Light Breakfast', 'Break', 'Calm Preparation & Travel to Board Exam Center (Reach by 10:30 AM)'],
        ['11:00', examToday.marks === 80 ? '14:00' : '13:00', examToday.subject_name, `OFFICIAL BOARD PAPER (${examToday.marks} Marks)`, 'Board Exam', `${examToday.paper_title} — ${examToday.exam_timing}`],
        ['15:30', '17:30', 'Post-Exam Recovery', 'Rest & Mental Reset', 'Break', 'Avoid over-discussing past paper; rest well before next paper prep'],
        ['18:30', '21:00', nextPaper ? nextPaper.subject_name : 'Celebration!', nextPaper ? `Next Paper: ${nextPaper.exam_date}` : 'All SSC Exams Completed', 'Gap-Day Revision', nextPaper ? `Start Light Revision for Next Paper: ${nextPaper.subject_name} (${nextPaper.exam_date})` : 'All Official SSC 2027 Theory Exams Completed!'],
      ];
    }

    if (nextPaper) {
      return [
        ['07:00', '09:30', nextPaper.subject_name, `Gap-Day Focus (${nextPaper.exam_date})`, 'Gap-Day Revision', `High-Weightage Chapters & Board PYQs for ${nextPaper.subject_name}`],
        ['10:00', '12:30', nextPaper.subject_name, `${nextPaper.marks}-Mark Timed Paper Practice`, 'Mock Paper', `Write 1 Full Timed Paper (${nextPaper.exam_timing}) Matching Official Board Shift`],
        ['14:30', '17:00', nextPaper.subject_name, 'Weak Chapters & Diagrams / Formulas', 'Gap-Day Revision', `${nextPaper.notes}`],
        ['18:00', '20:30', nextPaper.subject_name, 'Live Doubt / Marathon Revision', 'Live Class', `Targeted Board Marathon Revision for ${nextPaper.subject_name}`],
        ['21:00', '22:15', nextPaper.subject_name, 'Rapid Flashcards & Paper Presentation Check', 'Revision', 'Final Checklist Review + Sleep Early for Peak Exam Recall'],
      ];
    }
  }

  return null;
}
"""

# ==============================================================================
# 2. UPDATED COUNTDOWN CARD WITH PRACTICAL + SUBJECT-WISE 2027 COUNTDOWNS
# ==============================================================================
UPDATED_COUNTDOWN_CARD_TSX = r"""import React, { useState } from 'react';
import {
  Clock,
  Calendar,
  Flag,
  Settings,
  ChevronDown,
  ChevronUp,
  FlaskConical,
  BookOpen,
  CheckCircle2,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import { useApp } from '../../context/AppContext';

export const CountdownCard: React.FC<{ compact?: boolean }> = ({ compact = false }) => {
  const { countdown, dashboard } = useApp();
  const [showSubjectStrip, setShowSubjectStrip] = useState<boolean>(true);

  const syllabusPct = dashboard?.syllabus?.syllabusPercentage ?? 0;
  const boardTimetable: any[] = dashboard?.boardTimetable || [];
  const practicalEntry = boardTimetable.find((item) => item.event_type === 'Practical');
  const theoryPapers = boardTimetable.filter((item) => item.event_type === 'Theory');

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
        <span>SSC FEB 15:</span>
        <span className="font-bold">
          {countdown.days}d : {String(countdown.hours).padStart(2, '0')}h :{' '}
          {String(countdown.minutes).padStart(2, '0')}m :{' '}
          {String(countdown.seconds).padStart(2, '0')}s
        </span>
      </div>
    );
  }

  return (
    <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 shadow-sm space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2 mb-2">
            <div className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-[#356DF3]/10 text-[#356DF3] dark:text-[#5A8CFF] text-xs font-semibold">
              <Flag className="w-3.5 h-3.5" />
              <span>{countdown.activeMilestone}</span>
            </div>

            {practicalEntry && (
              <div className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-[#E9A23B]/15 text-[#E9A23B] text-xs font-bold">
                <FlaskConical className="w-3.5 h-3.5" />
                <span>
                  Practicals (Jan 28 – Feb 13): {practicalEntry.daysRemaining}d left
                </span>
              </div>
            )}
          </div>

          <h2 className="text-lg font-bold text-[#172033] dark:text-white">
            Official Maharashtra SSC Board Examination 2027 Countdown
          </h2>
          <p className="text-xs text-[#758197] dark:text-slate-400 flex flex-wrap items-center gap-1.5 mt-1">
            <Calendar className="w-3.5 h-3.5" />
            <span>
              Theory Exams:{' '}
              <strong className="text-[#172033] dark:text-slate-200">
                Feb 15 – Mar 15, 2027 (11:00 AM Shift)
              </strong>
            </span>
            <Link
              to="/calendar"
              className="ml-2 inline-flex items-center gap-1 text-[#356DF3] font-semibold hover:underline"
            >
              View Full Date Sheet
            </Link>
            <Link
              to="/settings"
              className="ml-2 inline-flex items-center gap-1 text-[#758197] hover:text-[#356DF3]"
            >
              <Settings className="w-3 h-3" /> Edit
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

      {/* Official Subject-Wise 2027 Countdown Strip */}
      {theoryPapers.length > 0 && (
        <div className="pt-4 border-t border-[#E7EBF2] dark:border-[#2A364F] space-y-3">
          <div className="flex items-center justify-between">
            <div className="text-xs font-extrabold text-[#172033] dark:text-white flex items-center gap-1.5">
              <BookOpen className="w-4 h-4 text-[#356DF3]" />
              <span>SUBJECT-WISE OFFICIAL 2027 BOARD PAPER COUNTDOWNS</span>
            </div>
            <button
              type="button"
              onClick={() => setShowSubjectStrip((v) => !v)}
              className="text-xs font-bold text-[#356DF3] inline-flex items-center gap-1 hover:underline"
            >
              {showSubjectStrip ? (
                <>
                  Hide Papers <ChevronUp className="w-3.5 h-3.5" />
                </>
              ) : (
                <>
                  Show All {theoryPapers.length} Papers <ChevronDown className="w-3.5 h-3.5" />
                </>
              )}
            </button>
          </div>

          {showSubjectStrip && (
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 xl:grid-cols-9 gap-2.5">
              {theoryPapers.map((p) => {
                const done = p.status === 'Completed';
                return (
                  <Link
                    key={p.id}
                    to={`/calendar?date=${p.exam_date}`}
                    className={`p-2.5 rounded-xl border transition hover:border-[#356DF3] ${
                      done
                        ? 'bg-[#16A477]/10 border-[#16A477]/30'
                        : 'bg-[#F6F8FC] dark:bg-[#202B40] border-[#E7EBF2] dark:border-[#2A364F]'
                    }`}
                  >
                    <div className="flex items-center justify-between text-[10px] font-mono font-bold text-[#356DF3] dark:text-[#5A8CFF]">
                      <span>
                        {new Date(`${p.exam_date}T00:00:00`).toLocaleDateString('en-IN', {
                          day: '2-digit',
                          month: 'short',
                        })}
                      </span>
                      {done ? (
                        <CheckCircle2 className="w-3.5 h-3.5 text-[#16A477]" />
                      ) : (
                        <span className="text-[#172033] dark:text-white">{p.daysRemaining}d</span>
                      )}
                    </div>
                    <div className="text-[11px] font-extrabold text-[#172033] dark:text-white truncate mt-1">
                      {p.subject_name.replace(/^\d+\.\s*/, '')}
                    </div>
                    <div className="text-[10px] text-[#758197] mt-0.5 flex items-center justify-between">
                      <span>{p.marks}M</span>
                      {p.gap_days > 0 && (
                        <span className="text-[#16A477] font-semibold">{p.gap_days}d gap</span>
                      )}
                    </div>
                  </Link>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* Preparation Milestones & Syllabus Readiness Bar */}
      <div className="pt-4 border-t border-[#E7EBF2] dark:border-[#2A364F] flex flex-wrap items-center justify-between gap-4">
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
# 3. UPDATED PLANNER, CALENDAR & SESSIONS PAGE WITH 2027 BOARD TIMETABLE SYNC
# ==============================================================================
UPDATED_PLANNER_CALENDAR_TSX = r"""import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import {
  Calendar,
  Clock,
  Play,
  Pause,
  RotateCcw,
  Plus,
  Trash2,
  CheckCircle2,
  FlaskConical,
  Award,
  Sparkles,
} from 'lucide-react';
import { api } from '../services/api';
import { useApp } from '../context/AppContext';

export const StudyPlannerPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const initialDate = searchParams.get('date') || new Date().toISOString().split('T')[0];

  const [selectedDate, setSelectedDate] = useState<string>(initialDate);
  const [tasks, setTasks] = useState<any[]>([]);
  const [modeLabel, setModeLabel] = useState<string>('');
  const [title, setTitle] = useState('');
  const [subject, setSubject] = useState('4. Math Part-1');
  const [chapter, setChapter] = useState('1. Linear Equations in Two Variables');
  const [startTime, setStartTime] = useState('18:30');
  const [endTime, setEndTime] = useState('19:30');

  const loadPlanner = async (d = selectedDate) => {
    const res = await api.getPlanner(d);
    const allTasks = res.tasks || [];
    setTasks(allTasks.filter((t: any) => t.plan_date === d));
    setModeLabel(res.scheduleMode || '');
  };

  useEffect(() => {
    loadPlanner(selectedDate);
  }, [selectedDate]);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    await api.addPlannerTask({
      plan_date: selectedDate,
      start_time: startTime,
      end_time: endTime,
      subject_name: subject,
      chapter_name: chapter,
      title,
    });
    setTitle('');
    await loadPlanner(selectedDate);
  };

  return (
    <div className="space-y-6">
      <form
        onSubmit={handleAdd}
        className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-4 text-xs"
      >
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-lg font-extrabold text-[#172033] dark:text-white">
              Intelligent Daily Timetable & Exam Gap-Day Planner
            </h1>
            <p className="text-[#758197] mt-0.5">
              Auto-switches between School/Live-Class mode, Sunday Power mode, Practical Prep (Jan 28–Feb 13), and Exam Gap-Day Revision (Feb 15–Mar 15).
            </p>
          </div>
          <div className="flex items-center gap-2">
            {modeLabel && (
              <span className="px-3 py-1.5 rounded-xl bg-[#356DF3]/10 text-[#356DF3] font-bold">
                {modeLabel}
              </span>
            )}
            <input
              type="date"
              value={selectedDate}
              onChange={(e) => setSelectedDate(e.target.value)}
              className="p-2 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] font-bold"
            />
          </div>
        </div>

        {/* Quick Jump Buttons to Preview Exam Gap Days */}
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-[#758197] font-semibold">Quick Preview:</span>
          {[
            { label: 'Today', date: new Date().toISOString().split('T')[0] },
            { label: 'Practicals Start (Jan 28)', date: '2027-01-28' },
            { label: 'Marathi Paper (Feb 15)', date: '2027-02-15' },
            { label: 'English Gap Day (Feb 18)', date: '2027-02-18' },
            { label: 'Math-1 Gap Day (Feb 27)', date: '2027-02-27' },
            { label: 'Science-1 Gap Day (Mar 6)', date: '2027-03-06' },
          ].map((btn) => (
            <button
              key={btn.label}
              type="button"
              onClick={() => setSelectedDate(btn.date)}
              className={`px-2.5 py-1 rounded-lg font-bold border ${
                selectedDate === btn.date
                  ? 'bg-[#356DF3] text-white border-[#356DF3]'
                  : 'bg-[#F6F8FC] dark:bg-[#202B40] border-[#E7EBF2] dark:border-[#2A364F] text-[#758197]'
              }`}
            >
              {btn.label}
            </button>
          ))}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-5 gap-3 pt-2">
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
                  {t.subject_name} • {t.chapter_name} ({t.activity_type})
                </div>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={async () => {
                  await api.updatePlannerTask(t.id, {
                    status: t.status === 'Completed' ? 'Scheduled' : 'Completed',
                  });
                  loadPlanner(selectedDate);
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
                  loadPlanner(selectedDate);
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
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [calData, setCalData] = useState<any>({
    missions: [],
    homework: [],
    exams: [],
    revisions: [],
    boardTimetable: [],
  });
  const [selectedDate, setSelectedDate] = useState<string>(
    searchParams.get('date') || new Date().toISOString().split('T')[0]
  );

  const loadCalendar = async () => {
    const res = await api.getCalendar();
    setCalData(res);
  };

  useEffect(() => {
    loadCalendar();
  }, []);

  const boardTimetable: any[] = calData.boardTimetable || [];
  const dayMissions = (calData.missions || []).filter(
    (m: any) => m.mission_date === selectedDate
  );
  const dayHomework = (calData.homework || []).filter(
    (h: any) => h.assigned_date === selectedDate
  );
  const dayBoardEvents = boardTimetable.filter(
    (b) => selectedDate >= b.exam_date && selectedDate <= b.end_date
  );

  const handleTogglePaperDone = async (item: any) => {
    const nextStatus = item.status === 'Completed' ? 'Upcoming' : 'Completed';
    await api.updateBoardTimetableItem(item.id, { status: nextStatus });
    await loadCalendar();
  };

  return (
    <div className="space-y-6">
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-extrabold text-[#172033] dark:text-white">
            Smart Study Calendar & Official SSC 2027 Timetable
          </h1>
          <p className="text-xs text-[#758197]">
            Includes Practicals (Jan 28 – Feb 13, 2027), all 9 Theory Board Papers (Feb 15 – Mar 15, 2027), and daily missions.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <input
            type="date"
            value={selectedDate}
            onChange={(e) => setSelectedDate(e.target.value)}
            className="p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] text-xs font-bold"
          />
          <button
            onClick={() => navigate(`/planner?date=${selectedDate}`)}
            className="px-4 py-2.5 rounded-xl bg-[#356DF3] text-white text-xs font-bold"
          >
            Open Day in Planner
          </button>
        </div>
      </div>

      {/* Selected Date Official Board Exam Alert */}
      {dayBoardEvents.length > 0 && (
        <div className="bg-[#356DF3]/10 border border-[#356DF3]/30 rounded-2xl p-5 space-y-2">
          {dayBoardEvents.map((ev) => (
            <div key={ev.id} className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <div className="text-xs font-extrabold text-[#356DF3] uppercase">
                  OFFICIAL MSBSHSE 2027 {ev.event_type} EVENT — {selectedDate}
                </div>
                <div className="text-base font-extrabold text-[#172033] dark:text-white mt-0.5">
                  {ev.subject_name} • {ev.paper_title}
                </div>
                <div className="text-xs text-[#758197] mt-0.5">
                  Timing: <strong>{ev.exam_timing}</strong> • Marks: <strong>{ev.marks}</strong> • {ev.notes}
                </div>
              </div>
              <button
                onClick={() => navigate(`/planner?date=${selectedDate}`)}
                className="px-4 py-2 rounded-xl bg-[#356DF3] text-white text-xs font-bold"
              >
                View Gap-Day Plan
              </button>
            </div>
          ))}
        </div>
      )}

      {/* Official 2027 MSBSHSE Subject-Wise Board Date Sheet Table */}
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl overflow-hidden shadow-sm">
        <div className="p-5 border-b border-[#E7EBF2] dark:border-[#2A364F] flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Award className="w-5 h-5 text-[#356DF3]" />
            <h2 className="text-sm font-extrabold text-[#172033] dark:text-white">
              Official Maharashtra SSC 2027 Subject-Wise Timetable (Feb 15 – Mar 15, 2027)
            </h2>
          </div>
          <span className="text-xs font-bold text-[#16A477]">
            Practicals: Jan 28 – Feb 13, 2027
          </span>
        </div>

        <table className="w-full text-left border-collapse text-xs">
          <thead>
            <tr className="bg-[#F6F8FC] dark:bg-[#202B40] text-[#758197] font-bold border-b border-[#E7EBF2] dark:border-[#2A364F]">
              <th className="py-3 px-4">Date & Day</th>
              <th className="py-3 px-4">Subject & Paper</th>
              <th className="py-3 px-4">Shift / Timing</th>
              <th className="py-3 px-4">Gap Days</th>
              <th className="py-3 px-4">Countdown</th>
              <th className="py-3 px-4 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#E7EBF2] dark:divide-[#2A364F]">
            {boardTimetable.map((item) => (
              <tr
                key={item.id}
                onClick={() => setSelectedDate(item.exam_date)}
                className={`cursor-pointer transition ${
                  selectedDate === item.exam_date
                    ? 'bg-[#356DF3]/10'
                    : 'hover:bg-[#F6F8FC]/60 dark:hover:bg-[#202B40]/40'
                }`}
              >
                <td className="py-3 px-4 font-mono font-bold text-[#172033] dark:text-white whitespace-nowrap">
                  <div>
                    {item.exam_date}
                    {item.end_date !== item.exam_date ? ` → ${item.end_date}` : ''}
                  </div>
                  <div className="text-[11px] font-sans text-[#758197]">{item.day_name}</div>
                </td>
                <td className="py-3 px-4">
                  <div className="font-bold text-[#356DF3] dark:text-[#5A8CFF] flex items-center gap-1.5">
                    {item.event_type === 'Practical' && (
                      <FlaskConical className="w-3.5 h-3.5 text-[#E9A23B]" />
                    )}
                    <span>{item.subject_name}</span>
                  </div>
                  <div className="text-[11px] text-[#758197]">{item.paper_title}</div>
                </td>
                <td className="py-3 px-4 text-[#758197]">{item.exam_timing}</td>
                <td className="py-3 px-4">
                  {item.event_type === 'Practical' ? (
                    <span className="px-2 py-0.5 rounded bg-[#E9A23B]/15 text-[#E9A23B] font-bold">
                      17-Day Window
                    </span>
                  ) : (
                    <span className="px-2 py-0.5 rounded bg-[#16A477]/15 text-[#16A477] font-bold">
                      {item.gap_days}d gap
                    </span>
                  )}
                </td>
                <td className="py-3 px-4 font-mono font-extrabold text-[#172033] dark:text-white">
                  {item.status === 'Completed' ? 'Done' : `${item.daysRemaining} days`}
                </td>
                <td className="py-3 px-4 text-right space-x-2">
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      navigate(`/planner?date=${item.exam_date}`);
                    }}
                    className="px-2.5 py-1 rounded-lg bg-[#356DF3]/10 text-[#356DF3] font-bold"
                  >
                    Day Plan
                  </button>
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      handleTogglePaperDone(item);
                    }}
                    className={`px-2.5 py-1 rounded-lg font-bold ${
                      item.status === 'Completed'
                        ? 'bg-[#16A477] text-white'
                        : 'bg-[#F6F8FC] dark:bg-[#202B40] text-[#758197]'
                    }`}
                  >
                    {item.status === 'Completed' ? 'Completed' : 'Mark Done'}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Missions & Homework for Selected Date */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-bold text-[#172033] dark:text-white">
            Missions on {selectedDate} ({dayMissions.length})
          </h3>
          {dayMissions.length === 0 ? (
            <div className="text-xs text-[#758197]">No missions logged for this date yet.</div>
          ) : (
            dayMissions.map((m: any) => (
              <div key={m.id} className="p-3 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] text-xs">
                <div className="font-bold text-[#356DF3]">{m.subject_name}</div>
                <div className="font-semibold text-[#172033] dark:text-white">{m.chapter_name}</div>
                <div className="text-[#758197]">Status: {m.status}</div>
              </div>
            ))
          )}
        </div>

        <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-5 space-y-3">
          <h3 className="text-sm font-bold text-[#172033] dark:text-white">
            Homework & Revisions ({dayHomework.length})
          </h3>
          {dayHomework.length === 0 ? (
            <div className="text-xs text-[#758197]">No homework assignments on this date.</div>
          ) : (
            dayHomework.map((h: any) => (
              <div key={h.id} className="p-3 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] text-xs">
                <div className="font-bold text-[#16A477]">{h.subject_name}</div>
                <div className="font-semibold text-[#172033] dark:text-white">{h.title}</div>
                <div className="text-[#758197]">Verification: {h.verification_status}</div>
              </div>
            ))
          )}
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


def write_timetable_seed():
    target = os.path.join(BASE_DIR, "backend/src/db/timetableSeed.ts")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "w", encoding="utf-8", newline="\n") as f:
        f.write(TIMETABLE_SEED_TS.lstrip("\n"))
    print("  [FILE]    backend/src/db/timetableSeed.ts (Official MSBSHSE 2027 Timetable & Gap-Day Engine)")


def patch_env_and_seed_defaults():
    for rel in [".env", ".env.example", "backend/src/db/database.ts", "backend/src/db/seed.ts", "frontend/src/context/AppContext.tsx"]:
        p = os.path.join(BASE_DIR, rel)
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                c = f.read()
            if "2027-03-01T10:30:00" in c:
                c = c.replace("2027-03-01T10:30:00", "2027-02-15T11:00:00")
                with open(p, "w", encoding="utf-8", newline="\n") as f:
                    f.write(c)
                print(f"  [UPDATED] {rel} (Default Exam Date -> 2027-02-15T11:00:00)")


def patch_server():
    server_path = os.path.join(BASE_DIR, "backend/src/server.ts")
    if not os.path.exists(server_path):
        print("  [ERROR]   backend/src/server.ts not found. Run build_part2.py first.")
        return

    with open(server_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Import timetable helpers
    if "timetableSeed" not in content:
        content = content.replace(
            "import { seedDatabase } from './db/seed';",
            "import { seedDatabase } from './db/seed';\nimport { ensureBoardTimetableInitialized, getEnrichedBoardTimetable, getGapDayScheduleForDate } from './db/timetableSeed';",
        )

    # 2. Initialize board_timetable on startup
    if "ensureBoardTimetableInitialized()" not in content:
        content = content.replace(
            "await seedDatabase();",
            "await seedDatabase();\n  ensureBoardTimetableInitialized();",
        )

    # 3. Add boardTimetable to GET /api/dashboard
    if "boardTimetable: getEnrichedBoardTimetable()" not in content:
        content = content.replace(
            "      achievementsPreview,\n    });",
            "      achievementsPreview,\n      boardTimetable: getEnrichedBoardTimetable(),\n    });",
        )

    # 4. Add boardTimetable to GET /api/calendar & add /api/timetable endpoints
    if "app.get('/api/timetable'" not in content:
        old_cal = "  res.json({ missions, homework, exams, sessions, revisions });\n});"
        new_cal = """  const boardTimetable = getEnrichedBoardTimetable();
  res.json({ missions, homework, exams, sessions, revisions, boardTimetable });
});

app.get('/api/timetable', (_req, res) => {
  res.json({ timetable: getEnrichedBoardTimetable() });
});

app.put('/api/timetable/:id', (req, res) => {
  const id = Number(req.params.id);
  const { exam_date, end_date, exam_timing, status, notes } = req.body;
  db.prepare(`
    UPDATE board_timetable
    SET exam_date = COALESCE(?, exam_date),
        end_date = COALESCE(?, end_date),
        exam_timing = COALESCE(?, exam_timing),
        status = COALESCE(?, status),
        notes = COALESCE(?, notes)
    WHERE id = ?
  `).run(exam_date, end_date, exam_timing, status, notes, id);
  res.json({ ok: true, timetable: getEnrichedBoardTimetable() });
});"""
        content = content.replace(old_cal, new_cal, 1)

    # 5. Upgrade GET /api/planner to support Practical Window & Exam Gap-Day Revision Mode
    planner_pattern = re.compile(
        r"app\.get\('/api/planner', \(req, res\) => \{[\s\S]*?res\.json\(\{ today: dateStr[\s\S]*?\}\);\n\}\);",
        re.MULTILINE,
    )
    upgraded_planner = r"""app.get('/api/planner', (req, res) => {
  const dateStr = (req.query.date as string) || todayStr();
  const isSunday = new Date(`${dateStr}T00:00:00`).getDay() === 0;
  const gapSchedule = getGapDayScheduleForDate(dateStr);
  const scheduleMode =
    dateStr >= '2027-01-28' && dateStr <= '2027-02-13'
      ? 'MSBSHSE Practical & Oral Assessment Mode'
      : dateStr >= '2027-02-14' && dateStr <= '2027-03-15'
      ? 'Official SSC Exam & Gap-Day Revision Mode'
      : isSunday
      ? 'Sunday Full-Day Power Mode'
      : 'Weekday School + Live Class Mode';

  let tasks = db
    .prepare('SELECT * FROM study_planner_tasks ORDER BY plan_date ASC, start_time ASC')
    .all() as any[];

  if (tasks.filter((t) => t.plan_date === dateStr).length === 0) {
    const starterSchedule =
      gapSchedule ||
      (isSunday
        ? [
            ['07:00', '09:00', '4. Math Part-1 / 5. Math Part-2', 'Sunday Mission 01', 'Sunday Deep Study', 'Sunday Morning Math HOTS & Board Problem Solving'],
            ['09:30', '11:00', 'All Completed Syllabus', 'Weekly Board Examination', 'Examination', 'Sunday Timed Weekly Board Examination (40/80 Marks)'],
            ['11:30', '13:00', '6. Science Part-1 / 7. Science Part-2', 'Sunday Mission 02', 'Sunday Deep Study', 'Sunday Midday Science Diagrams, Equations & Numericals'],
            ['14:30', '16:30', '8. Itihas / 9. Bhugol / 10. Rajyashastra', 'Sunday Mission 03', 'Sunday Deep Study', 'Sunday Afternoon Social Science Map & Long Answers'],
            ['16:30', '17:50', 'Spaced Repetition', 'Revision & Weak Topics', 'Revision', 'Late Afternoon Flashcard & Mistake Review'],
            ['17:50', '18:00', 'Live Class Prep', '5:50 PM Reminder Alert', 'Reminder', '10-Minute Prep Before 6:00 PM Live Online Class'],
            ['18:00', '21:00', 'Live Online Classes', 'Online Tuition & Test Series', 'Live Class', 'Live Online Classes (6:00 PM - 9:00 PM)'],
            ['21:15', '22:15', '1. Marathi / 2. English / 3. Hindi', 'Sunday Mission 04', 'Homework', 'Sunday Night Languages Writing Skills & Homework Photo Upload'],
            ['22:15', '22:30', 'Marathi / English / Hindi', 'HANDWRITING-15M (Photo Required)', 'Handwriting', 'Permanent 15-Minute Board Handwriting Practice & Photo Upload'],
          ]
        : [
            ['06:30', '08:00', '4. Math Part-1 / 5. Math Part-2', 'Morning Mission 01', 'Study', 'Morning Math Problem Solving (Before 10:30 AM School)'],
            ['08:15', '09:30', '6. Science Part-1 / 7. Science Part-2', 'Morning Mission 02', 'Study', 'Morning Science Concepts & Numericals (Before School)'],
            ['10:30', '17:30', 'School Hours', 'Dr. Radhakrishnan Vidyalaya, Sawalapur', 'School', 'Regular School Hours (10:30 AM - 5:30 PM)'],
            ['17:50', '18:00', 'Live Class Prep', '5:50 PM Reminder Alert', 'Reminder', '10-Minute Prep Before 6:00 PM Live Online Class'],
            ['18:00', '21:00', 'Live Online Classes', 'Online Tuition & Board Batch', 'Live Class', 'Live Online Classes (6:00 PM - 9:00 PM)'],
            ['21:15', '22:15', 'Languages & Social Science', 'Night Mission 03', 'Homework', 'Post-Class Night Study & Handwritten Homework Upload'],
            ['22:15', '22:30', 'Marathi / English / Hindi', 'HANDWRITING-15M (Photo Required)', 'Handwriting', 'Permanent 15-Minute Board Handwriting Practice & Photo Upload'],
          ]);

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
  res.json({ today: dateStr, isSunday, scheduleMode, tasks });
});"""

    if planner_pattern.search(content):
        content = planner_pattern.sub(upgraded_planner, content, count=1)

    with open(server_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("  [UPDATED] backend/src/server.ts (Timetable API, Dashboard/Calendar Sync & Exam Gap-Day Planner)")


def patch_frontend_api():
    api_path = os.path.join(BASE_DIR, "frontend/src/services/api.ts")
    if not os.path.exists(api_path):
        print("  [ERROR]   frontend/src/services/api.ts not found.")
        return

    with open(api_path, "r", encoding="utf-8") as f:
        content = f.read()

    if "getBoardTimetable" not in content:
        target = "  getCalendar: () => request<any>('/calendar'),"
        replacement = """  getCalendar: () => request<any>('/calendar'),
  getBoardTimetable: () => request<{ timetable: any[] }>('/timetable'),
  updateBoardTimetableItem: (id: number, data: Record<string, any>) =>
    request<{ ok: boolean; timetable: any[] }>(`/timetable/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),"""
        if target in content:
            content = content.replace(target, replacement, 1)
            with open(api_path, "w", encoding="utf-8", newline="\n") as f:
                f.write(content)
            print("  [UPDATED] frontend/src/services/api.ts (Added getBoardTimetable & updateBoardTimetableItem)")


def write_frontend_views():
    countdown_path = os.path.join(BASE_DIR, "frontend/src/components/common/CountdownCard.tsx")
    with open(countdown_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(UPDATED_COUNTDOWN_CARD_TSX.lstrip("\n"))
    print("  [UPDATED] frontend/src/components/common/CountdownCard.tsx (Live Feb 15 Countdown + Practical & 9-Paper Strip)")

    planner_path = os.path.join(BASE_DIR, "frontend/src/pages/PlannerCalendarSessionsPage.tsx")
    with open(planner_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(UPDATED_PLANNER_CALENDAR_TSX.lstrip("\n"))
    print("  [UPDATED] frontend/src/pages/PlannerCalendarSessionsPage.tsx (Official 2027 Timetable Table & Gap-Day Planner)")


def main():
    print("=" * 76)
    print("  SYNCING OFFICIAL MAHARASHTRA SSC 2027 TIMETABLE (FEB 15 – MAR 15, 2027)")
    print("=" * 76)
    write_timetable_seed()
    patch_env_and_seed_defaults()
    patch_server()
    patch_frontend_api()
    write_frontend_views()
    print("=" * 76)
    print("  SYNC COMPLETE!")
    print("  1. Restart backend if needed (or double-click STOP.bat then START.bat).")
    print("  2. Open http://localhost:3000/dashboard -> See live countdown to Feb 15,")
    print("     Practical Window (Jan 28 - Feb 13), and all 9 subject countdown cards.")
    print("  3. Open http://localhost:3000/calendar -> Click any paper to jump to its")
    print("     auto-generated Gap-Day Revision timetable in Study Planner.")
    print("=" * 76)


if __name__ == "__main__":
    main()