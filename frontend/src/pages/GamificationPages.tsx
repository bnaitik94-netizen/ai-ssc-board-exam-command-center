import React, { useState, useEffect } from 'react';
import { Flame, Sparkles, Trophy, Medal, CheckCircle2, Lock } from 'lucide-react';
import { api } from '../services/api';

export const StreaksPage: React.FC = () => {
  const [data, setData] = useState<any | null>(null);
  useEffect(() => {
    api.getGamification().then(setData);
  }, []);

  if (!data) return <div className="text-xs">Loading streak data...</div>;

  const milestones = [3, 7, 14, 21, 30, 60, 100];
  const current = data.streak?.current_streak || 1;

  return (
    <div className="space-y-6">
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-extrabold flex items-center gap-2">
            <Flame className="w-7 h-7 text-[#E9A23B] fill-current" />
            {current}-Day Study Consistency Streak
          </h1>
          <p className="text-xs text-[#758197] mt-1">
            Longest Streak: {data.streak?.longest_streak || 1} Days • Total Active Days:{' '}
            {data.streak?.total_active_days || 1}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-7 gap-3">
        {milestones.map((m) => (
          <div
            key={m}
            className={`p-4 rounded-2xl border text-center ${
              current >= m
                ? 'bg-[#E9A23B]/15 border-[#E9A23B] text-[#E9A23B]'
                : 'bg-white dark:bg-[#171F30] border-[#E7EBF2] dark:border-[#2A364F] text-[#758197]'
            }`}
          >
            <div className="text-lg font-extrabold">{m} Days</div>
            <div className="text-[11px] font-semibold mt-0.5">
              {current >= m ? 'Unlocked' : 'Target'}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export const RewardsPage: React.FC = () => {
  const [data, setData] = useState<any | null>(null);
  useEffect(() => {
    api.getGamification().then(setData);
  }, []);

  if (!data) return <div className="text-xs">Loading XP & Levels...</div>;

  return (
    <div className="space-y-6">
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 flex items-center justify-between">
        <div>
          <span className="text-xs font-bold text-[#356DF3]">
            LEVEL {data.currentLevel?.level}
          </span>
          <h1 className="text-2xl font-extrabold text-[#172033] dark:text-white">
            {data.currentLevel?.title} — {data.totalXp} Total XP
          </h1>
          <p className="text-xs text-[#758197]">
            Next Level Target: {data.currentLevel?.nextXp} XP
          </p>
        </div>
        <Sparkles className="w-10 h-10 text-[#356DF3]" />
      </div>

      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-2.5 text-xs">
        <h3 className="text-sm font-bold mb-2">Recent XP Ledger</h3>
        {(data.xpLedger || []).map((x: any) => (
          <div
            key={x.id}
            className="p-3 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] flex justify-between"
          >
            <span>
              <strong>{x.source_type}:</strong> {x.description}
            </span>
            <span className="font-mono font-bold text-[#16A477]">+{x.xp_amount} XP</span>
          </div>
        ))}
      </div>
    </div>
  );
};

export const AchievementsPage: React.FC = () => {
  const [data, setData] = useState<any | null>(null);
  useEffect(() => {
    api.getGamification().then(setData);
  }, []);

  if (!data) return <div className="text-xs">Loading achievements...</div>;

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {(data.achievements || []).map((a: any) => (
        <div
          key={a.id}
          className={`p-5 rounded-2xl border ${
            a.is_unlocked
              ? 'bg-white dark:bg-[#171F30] border-[#16A477]'
              : 'bg-white/60 dark:bg-[#171F30]/60 border-[#E7EBF2] dark:border-[#2A364F] opacity-75'
          }`}
        >
          <div className="flex items-center justify-between mb-2">
            <Trophy
              className={`w-5 h-5 ${a.is_unlocked ? 'text-[#16A477]' : 'text-[#758197]'}`}
            />
            <span className="font-mono text-xs font-bold text-[#356DF3]">
              +{a.xp_reward} XP
            </span>
          </div>
          <div className="text-sm font-extrabold text-[#172033] dark:text-white">{a.title}</div>
          <p className="text-xs text-[#758197] mt-1">{a.description}</p>
          <div className="mt-3 text-[11px] font-bold flex items-center gap-1">
            {a.is_unlocked ? (
              <span className="text-[#16A477] flex items-center gap-1">
                <CheckCircle2 className="w-3.5 h-3.5" /> Unlocked
              </span>
            ) : (
              <span className="text-[#758197] flex items-center gap-1">
                <Lock className="w-3.5 h-3.5" /> {a.condition_text}
              </span>
            )}
          </div>
        </div>
      ))}
    </div>
  );
};

export const LeaderboardPage: React.FC = () => {
  const [data, setData] = useState<any | null>(null);
  useEffect(() => {
    api.getGamification().then(setData);
  }, []);

  return (
    <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-4">
      <div className="flex items-center gap-2">
        <Medal className="w-6 h-6 text-[#356DF3]" />
        <h1 className="text-xl font-extrabold">Local Personal Milestone Comparison</h1>
      </div>
      <p className="text-xs text-[#758197]">
        100% private local milestone tracker comparing your current XP against board preparation benchmarks.
      </p>
      <div className="space-y-2 text-xs">
        {[
          { name: 'Board Topper Target (95%+ Benchmark)', xp: 5000 },
          { name: 'SSC Distinction Milestone (85%+ Benchmark)', xp: 2500 },
          { name: 'Your Current Personal Score', xp: data?.totalXp || 100, highlight: true },
        ].map((row) => (
          <div
            key={row.name}
            className={`p-4 rounded-xl flex justify-between font-bold ${
              row.highlight
                ? 'bg-[#356DF3] text-white'
                : 'bg-[#F6F8FC] dark:bg-[#202B40]'
            }`}
          >
            <span>{row.name}</span>
            <span className="font-mono">{row.xp} XP</span>
          </div>
        ))}
      </div>
    </div>
  );
};
