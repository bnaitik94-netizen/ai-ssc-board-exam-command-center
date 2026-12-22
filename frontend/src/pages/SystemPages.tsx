import React, { useState, useEffect } from 'react';
import { History, Bell, Settings, CheckCircle2, Database, KeyRound, Trash2 } from 'lucide-react';
import { api } from '../services/api';
import { useApp } from '../context/AppContext';

export const HistoryPage: React.FC = () => {
  const [logs, setLogs] = useState<any[]>([]);
  const [cat, setCat] = useState('All');

  useEffect(() => {
    api.getHistory().then((r) => setLogs(r.logs || []));
  }, []);

  const categories = [
    'All',
    'Daily Missions',
    'Homework History',
    'Examination History',
    'Study Sessions',
    'Syllabus Changes',
    'Achievement History',
    'AI Activity',
  ];

  return (
    <div className="space-y-6">
      <div className="flex gap-2 flex-wrap">
        {categories.map((c) => (
          <button
            key={c}
            onClick={() => setCat(c)}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold ${
              cat === c ? 'bg-[#356DF3] text-white' : 'bg-white dark:bg-[#171F30] text-[#758197]'
            }`}
          >
            {c}
          </button>
        ))}
      </div>

      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-3 text-xs">
        {logs
          .filter((l) => cat === 'All' || l.category === cat)
          .map((l) => (
            <div
              key={l.id}
              className="p-3.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] flex items-center justify-between"
            >
              <div>
                <span className="font-bold text-[#356DF3]">[{l.category}]</span>{' '}
                <strong className="text-[#172033] dark:text-white">{l.title}</strong>
                <div className="text-[#758197] mt-0.5">{l.details}</div>
              </div>
              <span className="font-mono text-[11px] text-[#758197]">{l.event_date}</span>
            </div>
          ))}
      </div>
    </div>
  );
};

export const NotificationsPage: React.FC = () => {
  const { notifications, refreshAll } = useApp();

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-extrabold">Notifications Center</h1>
        <button
          onClick={async () => {
            await api.markAllNotificationsRead();
            refreshAll();
          }}
          className="px-4 py-2 rounded-xl bg-[#356DF3] text-white text-xs font-bold"
        >
          Mark All as Read
        </button>
      </div>

      <div className="space-y-2.5">
        {notifications.map((n) => (
          <div
            key={n.id}
            className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-4 flex items-center justify-between text-xs"
          >
            <div>
              <div className="font-bold text-[#172033] dark:text-white">{n.title}</div>
              <div className="text-[#758197] mt-0.5">{n.message}</div>
            </div>
            <div className="flex items-center gap-2">
              {!n.is_read && (
                <button
                  onClick={async () => {
                    await api.markNotificationRead(n.id);
                    refreshAll();
                  }}
                  className="px-3 py-1 rounded-lg bg-[#16A477]/15 text-[#16A477] font-bold"
                >
                  Mark Read
                </button>
              )}
              <button
                onClick={async () => {
                  await api.deleteNotification(n.id);
                  refreshAll();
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

export const SettingsPage: React.FC = () => {
  const { theme, setThemeMode, refreshAll } = useApp();
  const [subtab, setSubtab] = useState('Profile Settings');
  const [profile, setProfile] = useState<any>({});
  const [settings, setSettings] = useState<any>({});
  const [backups, setBackups] = useState<any[]>([]);
  const [apiKeyInput, setApiKeyInput] = useState('');
  const [geminiStatus, setGeminiStatus] = useState<string>('');
  const [saving, setSaving] = useState(false);

  const loadSettings = async () => {
    const res = await api.getSettings();
    setProfile(res.profile || {});
    setSettings(res.settings || {});
    setBackups(res.backups || []);
  };

  useEffect(() => {
    loadSettings();
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await api.saveSettings({
        profile,
        settings: {
          ...settings,
          ...(apiKeyInput.trim() ? { gemini_api_key: apiKeyInput.trim() } : {}),
        },
      });
      setApiKeyInput('');
      await loadSettings();
      await refreshAll();
      alert('Settings saved successfully!');
    } finally {
      setSaving(false);
    }
  };

  const handleTestGemini = async () => {
    setGeminiStatus('Testing connection to Google Gemini...');
    const res = await api.testGemini({
      apiKey: apiKeyInput.trim() || undefined,
      model: settings.gemini_model || 'gemini-2.5-flash',
    });
    setGeminiStatus(`${res.ok ? 'SUCCESS' : 'ERROR'}: ${res.message}`);
  };

  const subtabs = [
    'Profile Settings',
    'Examination Settings',
    'Study Preferences',
    'AI Settings',
    'Appearance',
    'Data Management',
  ];

  return (
    <div className="space-y-6">
      <div className="flex gap-2 flex-wrap">
        {subtabs.map((st) => (
          <button
            key={st}
            onClick={() => setSubtab(st)}
            className={`px-3.5 py-2 rounded-xl text-xs font-bold ${
              subtab === st
                ? 'bg-[#356DF3] text-white'
                : 'bg-white dark:bg-[#171F30] text-[#758197]'
            }`}
          >
            {st}
          </button>
        ))}
      </div>

      <form
        onSubmit={handleSave}
        className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-4 text-xs"
      >
        {subtab === 'Profile Settings' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block font-bold mb-1">Student Name</label>
              <input
                value={profile.name || ''}
                onChange={(e) => setProfile({ ...profile, name: e.target.value })}
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>
            <div>
              <label className="block font-bold mb-1">School Name</label>
              <input
                value={profile.school_name || ''}
                onChange={(e) => setProfile({ ...profile, school_name: e.target.value })}
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>
          </div>
        )}

        {subtab === 'Examination Settings' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block font-bold mb-1">Maharashtra SSC Board Exam Date</label>
              <input
                type="datetime-local"
                value={(profile.exam_date || '2027-03-01T10:30:00').slice(0, 16)}
                onChange={(e) => setProfile({ ...profile, exam_date: e.target.value })}
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>
            <div>
              <label className="block font-bold mb-1">Target Percentage (%)</label>
              <input
                type="number"
                value={profile.target_percentage || 95}
                onChange={(e) =>
                  setProfile({ ...profile, target_percentage: Number(e.target.value) })
                }
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>
          </div>
        )}

        {subtab === 'Study Preferences' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block font-bold mb-1">Daily Available Study Hours</label>
              <input
                type="number"
                step="0.5"
                value={profile.daily_study_hours || 4.5}
                onChange={(e) =>
                  setProfile({ ...profile, daily_study_hours: Number(e.target.value) })
                }
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>
            <div>
              <label className="block font-bold mb-1">Daily Homework Deadline</label>
              <input
                type="time"
                value={settings.homework_deadline || '22:45'}
                onChange={(e) =>
                  setSettings({ ...settings, homework_deadline: e.target.value })
                }
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>
            <div className="md:col-span-2">
              <label className="block font-bold mb-1">
                Live Online Class URL (Opens in New Tab from 5:50 PM Banner & Header)
              </label>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={settings.live_class_url || ''}
                  onChange={(e) =>
                    setSettings({ ...settings, live_class_url: e.target.value })
                  }
                  placeholder="https://www.vedantu.com/... (or your Zoom / Google Meet class link)"
                  className="flex-1 p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
                />
                {settings.live_class_url && (
                  <a
                    href={
                      /^https?:\/\//i.test(settings.live_class_url)
                        ? settings.live_class_url
                        : `https://${settings.live_class_url}`
                    }
                    target="_blank"
                    rel="noopener noreferrer"
                    className="px-4 py-2.5 rounded-xl bg-[#16A477] text-white font-bold whitespace-nowrap"
                  >
                    Test Link
                  </a>
                )}
              </div>
            </div>
          </div>
        )}

        {subtab === 'AI Settings' && (
          <div className="space-y-4">
            <div>
              <label className="block font-bold mb-1">
                Google Gemini API Key (Stored securely on backend only)
              </label>
              <input
                type="password"
                value={apiKeyInput}
                onChange={(e) => setApiKeyInput(e.target.value)}
                placeholder={
                  settings.gemini_api_key_configured === 'true'
                    ? '•••••••••••••••• (API Key Configured — enter new key to update)'
                    : 'Paste your Gemini API Key (AIzaSy...)'
                }
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              />
            </div>
            <div>
              <label className="block font-bold mb-1">Gemini Model</label>
              <select
                value={settings.gemini_model || 'gemini-2.5-flash'}
                onChange={(e) => setSettings({ ...settings, gemini_model: e.target.value })}
                className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
              >
                <option value="gemini-2.5-flash">gemini-2.5-flash (Recommended Fast & Multimodal)</option>
                <option value="gemini-2.5-pro">gemini-2.5-pro (Deep Reasoning)</option>
              </select>
            </div>
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={handleTestGemini}
                className="px-4 py-2 rounded-xl bg-[#16A477] text-white font-bold flex items-center gap-1.5"
              >
                <KeyRound className="w-4 h-4" /> Test Gemini Connection
              </button>
              {geminiStatus && <span className="font-semibold">{geminiStatus}</span>}
            </div>
          </div>
        )}

        {subtab === 'Appearance' && (
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setThemeMode('light')}
              className={`px-4 py-2.5 rounded-xl font-bold ${
                theme === 'light' ? 'bg-[#356DF3] text-white' : 'bg-[#F6F8FC] dark:bg-[#202B40]'
              }`}
            >
              Sophisticated Light Mode
            </button>
            <button
              type="button"
              onClick={() => setThemeMode('dark')}
              className={`px-4 py-2.5 rounded-xl font-bold ${
                theme === 'dark' ? 'bg-[#356DF3] text-white' : 'bg-[#F6F8FC] dark:bg-[#202B40]'
              }`}
            >
              Deep Dark Mode
            </button>
          </div>
        )}

        {subtab === 'Data Management' && (
          <div className="space-y-4">
            <button
              type="button"
              onClick={async () => {
                const res = await api.createBackup();
                setBackups(res.backups || []);
                alert(`Created backup: ${res.filename}`);
              }}
              className="px-4 py-2 rounded-xl bg-[#356DF3] text-white font-bold flex items-center gap-1.5"
            >
              <Database className="w-4 h-4" /> Create SQLite Database Backup Now
            </button>
            <div className="space-y-2">
              {backups.map((b) => (
                <div
                  key={b.filename}
                  className="p-3 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] flex items-center justify-between"
                >
                  <span className="font-mono">{b.filename}</span>
                  <button
                    type="button"
                    onClick={async () => {
                      await api.restoreBackup(b.filename);
                      await refreshAll();
                      alert('Database backup restored!');
                    }}
                    className="px-3 py-1 rounded-lg bg-[#E9A23B] text-white font-bold"
                  >
                    Restore
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="pt-4 border-t border-[#E7EBF2] dark:border-[#2A364F]">
          <button
            type="submit"
            disabled={saving}
            className="px-6 py-2.5 rounded-xl bg-[#356DF3] text-white font-bold"
          >
            {saving ? 'Saving...' : 'Save All Changes'}
          </button>
        </div>
      </form>
    </div>
  );
};
