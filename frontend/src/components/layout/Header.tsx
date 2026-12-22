import React, { useState, useEffect } from 'react';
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
  '/mistake-vault': 'Automated Mistake Vault & Re-Test Loop',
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
