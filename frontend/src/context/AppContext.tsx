import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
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
  const [examDateStr, setExamDateStr] = useState<string>('2027-02-15T11:00:00');
  const [countdown, setCountdown] = useState<CountdownState>(() =>
    computeCountdown('2027-02-15T11:00:00')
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
