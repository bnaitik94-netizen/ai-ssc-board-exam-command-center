import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useApp } from './context/AppContext';
import { Sidebar } from './components/layout/Sidebar';
import { Header } from './components/layout/Header';
import { DashboardPage } from './pages/DashboardPage';
import { DailyMissionPage } from './pages/DailyMissionPage';
import { HomeworkPage } from './pages/HomeworkPage';
import { SyllabusPage } from './pages/SyllabusPage';
import { ExaminationsPage, QuestionBankPage } from './pages/ExaminationsPage';
import {
  StudyPlannerPage,
  StudyCalendarPage,
  StudySessionsPage,
} from './pages/PlannerCalendarSessionsPage';
import { MistakeVaultPage } from './pages/MistakeVaultPage';
import {
  AiMentorPage,
  AnalyticsPage,
  WeaknessAnalysisPage,
  RevisionCenterPage,
} from './pages/IntelligencePages';
import {
  StreaksPage,
  RewardsPage,
  AchievementsPage,
  LeaderboardPage,
} from './pages/GamificationPages';
import {
  HistoryPage,
  NotificationsPage,
  SettingsPage,
} from './pages/SystemPages';

export const App: React.FC = () => {
  const { sidebarCollapsed } = useApp();

  return (
    <div className="min-h-screen bg-[#F6F8FC] dark:bg-[#101522] text-[#172033] dark:text-slate-100">
      <Sidebar />
      <Header />
      <main
        className={`pt-20 pb-12 px-6 transition-all duration-200 ${
          sidebarCollapsed ? 'ml-[76px]' : 'ml-[256px]'
        }`}
      >
        <div className="max-w-[1600px] mx-auto">
          <Routes>
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/daily-mission" element={<DailyMissionPage />} />
            <Route path="/homework" element={<HomeworkPage />} />
            <Route path="/syllabus" element={<SyllabusPage />} />
            <Route path="/planner" element={<StudyPlannerPage />} />
            <Route path="/calendar" element={<StudyCalendarPage />} />
            <Route path="/study-sessions" element={<StudySessionsPage />} />
            <Route path="/examinations" element={<ExaminationsPage />} />
            <Route path="/mock-tests" element={<ExaminationsPage isMockMode />} />
            <Route path="/question-bank" element={<QuestionBankPage />} />
            <Route path="/ai-mentor" element={<AiMentorPage />} />
            <Route path="/analytics" element={<AnalyticsPage />} />
            <Route path="/weakness-analysis" element={<WeaknessAnalysisPage />} />
            <Route path="/mistake-vault" element={<MistakeVaultPage />} />
            <Route path="/revision" element={<RevisionCenterPage />} />
            <Route path="/streaks" element={<StreaksPage />} />
            <Route path="/rewards" element={<RewardsPage />} />
            <Route path="/achievements" element={<AchievementsPage />} />
            <Route path="/leaderboard" element={<LeaderboardPage />} />
            <Route path="/history" element={<HistoryPage />} />
            <Route path="/notifications" element={<NotificationsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </div>
      </main>
    </div>
  );
};

export default App;
