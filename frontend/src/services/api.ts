const BASE = '/api';

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, {
    headers: options?.body instanceof FormData ? undefined : { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const errBody = await res.json().catch(() => ({}));
    throw new Error(errBody.error || `Request failed with status ${res.status}`);
  }
  return res.json();
}

export const api = {
  getDashboard: () => request<any>('/dashboard'),

  // Syllabus
  getSyllabus: (classLevel?: string) =>
    request<{ classLevel: string; subjects: any[] }>(
      `/syllabus${classLevel ? `?classLevel=${encodeURIComponent(classLevel)}` : ''}`
    ),
  setClassLevel: (classLevel: string) =>
    request<{ ok: boolean; classLevel: string }>('/syllabus/class-level', {
      method: 'PUT',
      body: JSON.stringify({ classLevel }),
    }),
  updateChapter: (id: number, data: Record<string, any>) =>
    request<any>(`/syllabus/chapters/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  addChapter: (data: { subject_id: number; class_level: string; title: string; pdf_filename: string }) =>
    request<any>('/syllabus/chapters', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  uploadChapterMaterial: (chapterId: number, formData: FormData) =>
    request<{ ok: boolean; file_path: string }>(`/syllabus/chapters/${chapterId}/materials`, {
      method: 'POST',
      body: formData,
    }),

  // Daily Missions
  getMissions: (date?: string) =>
    request<{ today: string; missions: any[] }>(`/missions${date ? `?date=${date}` : ''}`),
  generateMissions: (date?: string) =>
    request<{ ok: boolean; missions: any[] }>('/missions/generate', {
      method: 'POST',
      body: JSON.stringify({ date }),
    }),
  updateMissionStatus: (id: number, data: { status?: string; marked_for_review?: number; actual_minutes_spent?: number }) =>
    request<any>(`/missions/${id}/status`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),

  // Homework & Recovery
  getHomework: () => request<{ tasks: any[]; recovery: any[] }>('/homework'),
  submitHomeworkImages: (homeworkId: number, formData: FormData) =>
    request<{ ok: boolean; submissionId: number; verification: any }>(`/homework/${homeworkId}/submit`, {
      method: 'POST',
      body: formData,
    }),
  manualVerifyHomework: (homeworkId: number, data: { verification_status: string; completion_percentage?: number }) =>
    request<any>(`/homework/${homeworkId}/manual-verify`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  completeRecoveryMission: (id: number) =>
    request<{ ok: boolean }>(`/recovery/${id}/complete`, { method: 'POST' }),

  // Examinations & Mock Tests
  getExaminations: () => request<{ examinations: any[] }>('/examinations'),
  getExaminationById: (id: number) => request<any>(`/examinations/${id}`),
  generateExamination: (data: Record<string, any>) =>
    request<{ ok: boolean; examId: number }>('/examinations/generate', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  saveExamAnswer: (examId: number, data: { question_id: number; student_answer: string; marked_for_review?: boolean }) =>
    request<{ ok: boolean }>(`/examinations/${examId}/save-answer`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  submitExamination: (examId: number, data: { answers: Record<number, string>; time_taken_minutes?: number }) =>
    request<{ ok: boolean; evaluation: any }>(`/examinations/${examId}/submit`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  // Question Bank
  getQuestionBank: () => request<{ questions: any[] }>('/question-bank'),
  generateQuestions: (data: { subject_name: string; chapter_name: string; question_type: string; difficulty: string }) =>
    request<{ ok: boolean; questions: any[] }>('/question-bank/generate', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  toggleBookmarkQuestion: (id: number) =>
    request<{ ok: boolean; is_bookmarked: number }>(`/question-bank/${id}/bookmark`, { method: 'PUT' }),
  markQuestionPracticed: (id: number) =>
    request<{ ok: boolean }>(`/question-bank/${id}/practice`, { method: 'PUT' }),

  // Planner, Calendar & Study Sessions
  getPlanner: (date?: string) =>
    request<{ today: string; tasks: any[] }>(`/planner${date ? `?date=${date}` : ''}`),
  addPlannerTask: (data: Record<string, any>) =>
    request<any>('/planner', { method: 'POST', body: JSON.stringify(data) }),
  updatePlannerTask: (id: number, data: Record<string, any>) =>
    request<any>(`/planner/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deletePlannerTask: (id: number) =>
    request<{ ok: boolean }>(`/planner/${id}`, { method: 'DELETE' }),
  getCalendar: () => request<any>('/calendar'),
  getBoardTimetable: () => request<{ timetable: any[] }>('/timetable'),
  updateBoardTimetableItem: (id: number, data: Record<string, any>) =>
    request<{ ok: boolean; timetable: any[] }>(`/timetable/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  getStudySessions: () => request<{ sessions: any[] }>('/study-sessions'),
  createStudySession: (data: Record<string, any>) =>
    request<any>('/study-sessions', { method: 'POST', body: JSON.stringify(data) }),

  // AI Mentor
  getConversations: () => request<{ conversations: any[] }>('/mentor/conversations'),
  createConversation: (data: { title: string; subject_tag: string }) =>
    request<any>('/mentor/conversations', { method: 'POST', body: JSON.stringify(data) }),
  getMessages: (convId: number) => request<{ messages: any[] }>(`/mentor/conversations/${convId}/messages`),
  sendChatMessage: (formData: FormData) =>
    request<{ ok: boolean; message: any }>('/mentor/chat', { method: 'POST', body: formData }),

  // Analytics, Weakness & Revision
  getAnalytics: () => request<any>('/analytics'),
  generateWeeklyAiReport: (data: any) =>
    request<{ ok: boolean; report: string }>('/analytics/ai-report', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  getWeakness: () => request<{ weakChapters: any[]; verifications: any[] }>('/weakness'),
  getMistakeVault: () => request<any>('/mistake-vault'),
  addManualMistake: (data: {
    subject_name: string;
    chapter_name: string;
    mistake_summary: string;
    correct_concept: string;
  }) => request<any>('/mistake-vault', { method: 'POST', body: JSON.stringify(data) }),
  prepareMistakeRetest: (id: number) =>
    request<{ ok: boolean; mistake: any }>(`/mistake-vault/${id}/prepare-retest`, {
      method: 'POST',
    }),
  submitMistakeRetest: (id: number, data: { student_answer: string; self_marked_pass?: boolean }) =>
    request<any>(`/mistake-vault/${id}/submit-retest`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  deleteMistake: (id: number) =>
    request<{ ok: boolean }>(`/mistake-vault/${id}`, { method: 'DELETE' }),
  getRevisions: () => request<{ revisions: any[] }>('/revision'),
  completeRevision: (id: number) => request<{ ok: boolean }>(`/revision/${id}/complete`, { method: 'POST' }),

  // Gamification, History, Notifications, Settings
  getGamification: () => request<any>('/gamification'),
  getHistory: () => request<{ logs: any[] }>('/history'),
  getNotifications: () => request<{ notifications: any[] }>('/notifications'),
  markNotificationRead: (id: number) => request<{ ok: boolean }>(`/notifications/${id}/read`, { method: 'PUT' }),
  markAllNotificationsRead: () => request<{ ok: boolean }>('/notifications/read-all', { method: 'PUT' }),
  deleteNotification: (id: number) => request<{ ok: boolean }>(`/notifications/${id}`, { method: 'DELETE' }),
  getSettings: () => request<any>('/settings'),
  saveSettings: (data: { profile?: any; settings?: any }) =>
    request<{ ok: boolean }>('/settings', { method: 'PUT', body: JSON.stringify(data) }),
  testGemini: (data?: { apiKey?: string; model?: string }) =>
    request<{ ok: boolean; model: string; message: string }>('/settings/test-gemini', {
      method: 'POST',
      body: JSON.stringify(data || {}),
    }),
  createBackup: () => request<{ ok: boolean; filename: string; backups: any[] }>('/settings/backup', { method: 'POST' }),
  restoreBackup: (filename: string) =>
    request<{ ok: boolean }>('/settings/restore', { method: 'POST', body: JSON.stringify({ filename }) }),
};
