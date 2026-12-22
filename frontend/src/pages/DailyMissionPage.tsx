import React, { useState, useEffect } from 'react';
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
