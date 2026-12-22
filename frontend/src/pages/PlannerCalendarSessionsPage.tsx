import React, { useState, useEffect } from 'react';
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
