import React, { useState, useEffect } from 'react';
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
