import React from 'react';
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
  ShieldAlert,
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
      { name: 'Mistake Vault', path: '/mistake-vault', icon: ShieldAlert },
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
