import React, { useState } from 'react';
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
