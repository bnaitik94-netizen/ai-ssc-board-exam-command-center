import React, { useState, useEffect } from 'react';
import {
  Upload,
  CheckCircle2,
  AlertTriangle,
  Eye,
  FileImage,
  ShieldAlert,
  Sparkles,
  X,
} from 'lucide-react';
import { api } from '../services/api';
import { HomeworkTask, RecoveryMission } from '../types';
import { useApp } from '../context/AppContext';

export const HomeworkPage: React.FC = () => {
  const { refreshAll } = useApp();
  const [tasks, setTasks] = useState<HomeworkTask[]>([]);
  const [recovery, setRecovery] = useState<RecoveryMission[]>([]);
  const [activeTab, setActiveTab] = useState<string>('All Homework');
  const [selectedTask, setSelectedTask] = useState<HomeworkTask | null>(null);
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [notes, setNotes] = useState<string>('');
  const [uploading, setUploading] = useState<boolean>(false);
  const [inspectTask, setInspectTask] = useState<HomeworkTask | null>(null);

  const loadHomework = async () => {
    const res = await api.getHomework();
    setTasks(res.tasks || []);
    setRecovery(res.recovery || []);
  };

  useEffect(() => {
    loadHomework();
  }, []);

  const handleUploadSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedTask || selectedFiles.length === 0) return;
    setUploading(true);
    try {
      const formData = new FormData();
      selectedFiles.forEach((f) => formData.append('images', f));
      formData.append('notes', notes);
      await api.submitHomeworkImages(selectedTask.id, formData);
      setSelectedFiles([]);
      setNotes('');
      setSelectedTask(null);
      await loadHomework();
      await refreshAll();
    } catch (err: any) {
      alert(err?.message || 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  const handleManualOverride = async (taskId: number, status: string) => {
    await api.manualVerifyHomework(taskId, {
      verification_status: status,
      completion_percentage: status === 'Verified Complete' ? 100 : 50,
    });
    await loadHomework();
    await refreshAll();
    setInspectTask(null);
  };

  const handleCompleteRecovery = async (recId: number) => {
    await api.completeRecoveryMission(recId);
    await loadHomework();
    await refreshAll();
  };

  const tabs = [
    'All Homework',
    'Pending',
    'Submitted',
    'Verified',
    'Needs Correction',
    'Missed',
    'Recovery Tasks',
  ];

  const filteredTasks = tasks.filter((t) => {
    if (activeTab === 'All Homework') return true;
    if (activeTab === 'Pending') return t.submission_status === 'Not Submitted';
    if (activeTab === 'Submitted') return t.submission_status === 'Submitted';
    if (activeTab === 'Verified') return t.verification_status === 'Verified Complete';
    if (activeTab === 'Needs Correction')
      return (
        t.verification_status === 'Needs Correction' ||
        t.verification_status === 'Partially Complete'
      );
    if (activeTab === 'Missed') return t.submission_status === 'Missed';
    return true;
  });

  return (
    <div className="space-y-6">
      {/* Overview Cards */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
        {[
          { label: 'Total Assignments', value: tasks.length, color: 'text-[#356DF3]' },
          {
            label: 'Submitted',
            value: tasks.filter((t) => t.submission_status === 'Submitted').length,
            color: 'text-[#6366F1]',
          },
          {
            label: 'AI Verified Complete',
            value: tasks.filter((t) => t.verification_status === 'Verified Complete').length,
            color: 'text-[#16A477]',
          },
          {
            label: 'Pending Upload',
            value: tasks.filter((t) => t.submission_status === 'Not Submitted').length,
            color: 'text-[#E9A23B]',
          },
          {
            label: 'Missed Assignments',
            value: tasks.filter((t) => t.submission_status === 'Missed').length,
            color: 'text-[#E45B64]',
          },
        ].map((c) => (
          <div
            key={c.label}
            className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-4"
          >
            <div className={`text-2xl font-extrabold ${c.color}`}>{c.value}</div>
            <div className="text-xs font-semibold text-[#758197] mt-1">{c.label}</div>
          </div>
        ))}
      </div>

      {/* Strict Accountability Recovery Banner if Pending */}
      {recovery.filter((r) => r.status === 'Pending').map((rec) => (
        <div
          key={rec.id}
          className="bg-[#E45B64]/10 border border-[#E45B64]/30 rounded-2xl p-5 flex flex-wrap items-center justify-between gap-4"
        >
          <div className="flex items-start gap-3">
            <ShieldAlert className="w-6 h-6 text-[#E45B64] shrink-0 mt-0.5" />
            <div>
              <div className="text-sm font-extrabold text-[#E45B64]">{rec.title}</div>
              <p className="text-xs text-[#172033] dark:text-slate-200 mt-0.5">
                {rec.description} • Pending Recovery Time: {rec.pending_recovery_minutes} mins •
                Reward: +{rec.recovery_points} XP
              </p>
            </div>
          </div>
          <button
            onClick={() => handleCompleteRecovery(rec.id)}
            className="px-4 py-2 rounded-xl bg-[#E45B64] text-white text-xs font-bold hover:bg-[#E45B64]/90"
          >
            Complete Recovery Mission
          </button>
        </div>
      ))}

      {/* Tabs */}
      <div className="flex items-center gap-2 flex-wrap">
        {tabs.map((t) => (
          <button
            key={t}
            onClick={() => setActiveTab(t)}
            className={`px-3.5 py-1.5 rounded-xl text-xs font-bold transition ${
              activeTab === t
                ? 'bg-[#356DF3] text-white'
                : 'bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] text-[#758197]'
            }`}
          >
            {t}
          </button>
        ))}
      </div>

      {/* Homework Assignments Table */}
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl overflow-hidden shadow-sm">
        <table className="w-full text-left border-collapse text-xs">
          <thead>
            <tr className="bg-[#F6F8FC] dark:bg-[#202B40] text-[#758197] font-bold border-b border-[#E7EBF2] dark:border-[#2A364F]">
              <th className="py-3.5 px-4">Assignment</th>
              <th className="py-3.5 px-4">Subject & Chapter</th>
              <th className="py-3.5 px-4">Assigned / Deadline</th>
              <th className="py-3.5 px-4">Submission</th>
              <th className="py-3.5 px-4">AI Verification</th>
              <th className="py-3.5 px-4 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#E7EBF2] dark:divide-[#2A364F]">
            {filteredTasks.map((task) => (
              <tr key={task.id} className="hover:bg-[#F6F8FC]/60 dark:hover:bg-[#202B40]/40">
                <td className="py-3.5 px-4 font-bold text-[#172033] dark:text-white max-w-xs">
                  <div className="truncate">{task.title}</div>
                  <div className="text-[11px] text-[#758197] font-normal truncate mt-0.5">
                    {task.instructions}
                  </div>
                </td>
                <td className="py-3.5 px-4">
                  <div className="font-bold text-[#356DF3] dark:text-[#5A8CFF]">
                    {task.subject_name}
                  </div>
                  <div className="text-[#758197]">{task.chapter_name}</div>
                </td>
                <td className="py-3.5 px-4 font-mono text-[11px] text-[#758197]">
                  <div>Assigned: {task.assigned_date}</div>
                  <div>Due: {task.deadline}</div>
                </td>
                <td className="py-3.5 px-4">
                  <span
                    className={`px-2.5 py-1 rounded-full font-bold text-[11px] ${
                      task.submission_status === 'Submitted'
                        ? 'bg-[#356DF3]/15 text-[#356DF3]'
                        : task.submission_status === 'Missed'
                        ? 'bg-[#E45B64]/15 text-[#E45B64]'
                        : 'bg-[#E9A23B]/15 text-[#E9A23B]'
                    }`}
                  >
                    {task.submission_status}
                  </span>
                </td>
                <td className="py-3.5 px-4">
                  <span
                    className={`px-2.5 py-1 rounded-full font-bold text-[11px] ${
                      task.verification_status === 'Verified Complete'
                        ? 'bg-[#16A477]/15 text-[#16A477]'
                        : task.verification_status === 'Needs Correction'
                        ? 'bg-[#E45B64]/15 text-[#E45B64]'
                        : 'bg-[#758197]/15 text-[#758197]'
                    }`}
                  >
                    {task.verification_status} ({task.completion_estimate}%)
                  </span>
                </td>
                <td className="py-3.5 px-4 text-right space-x-2">
                  <button
                    onClick={() => setSelectedTask(task)}
                    className="px-3 py-1.5 rounded-lg bg-[#356DF3] text-white font-semibold hover:bg-[#356DF3]/90 inline-flex items-center gap-1"
                  >
                    <Upload className="w-3.5 h-3.5" /> Upload Photos
                  </button>
                  {task.submissions?.length > 0 && (
                    <button
                      onClick={() => setInspectTask(task)}
                      className="px-3 py-1.5 rounded-lg bg-[#F6F8FC] dark:bg-[#202B40] font-semibold inline-flex items-center gap-1"
                    >
                      <Eye className="w-3.5 h-3.5" /> AI Feedback
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Upload Handwritten Homework Modal */}
      {selectedTask && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <form
            onSubmit={handleUploadSubmit}
            className="w-full max-w-lg bg-white dark:bg-[#171F30] rounded-2xl p-6 shadow-2xl space-y-4"
          >
            <div className="flex items-center justify-between border-b border-[#E7EBF2] dark:border-[#2A364F] pb-3">
              <div>
                <div className="text-xs font-bold text-[#356DF3]">{selectedTask.subject_name}</div>
                <h3 className="text-base font-extrabold text-[#172033] dark:text-white">
                  Upload Handwritten Homework — {selectedTask.chapter_name}
                </h3>
              </div>
              <button type="button" onClick={() => setSelectedTask(null)}>
                <X className="w-5 h-5" />
              </button>
            </div>

            <label className="block border-2 border-dashed border-[#356DF3]/40 rounded-2xl p-6 text-center cursor-pointer hover:bg-[#F6F8FC] dark:hover:bg-[#202B40]">
              <FileImage className="w-8 h-8 text-[#356DF3] mx-auto mb-2" />
              <div className="text-xs font-bold text-[#172033] dark:text-white">
                Click or Drag & Drop Handwritten Homework Photos (JPG, PNG, WEBP)
              </div>
              <div className="text-[11px] text-[#758197] mt-1">
                Saved automatically in Homework/{selectedTask.assigned_date}/
              </div>
              <input
                type="file"
                accept="image/*"
                multiple
                onChange={(e) => setSelectedFiles(Array.from(e.target.files || []))}
                className="hidden"
              />
            </label>

            {selectedFiles.length > 0 && (
              <div className="text-xs font-semibold text-[#16A477]">
                Selected {selectedFiles.length} image(s):{' '}
                {selectedFiles.map((f) => f.name).join(', ')}
              </div>
            )}

            <textarea
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Optional student note (e.g., Solved Q1 to Q8 on 3 pages)..."
              className="w-full p-3 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] text-xs"
              rows={2}
            />

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setSelectedTask(null)}
                className="px-4 py-2 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] text-xs font-bold"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={uploading || selectedFiles.length === 0}
                className="px-5 py-2 rounded-xl bg-[#356DF3] text-white text-xs font-bold disabled:opacity-50"
              >
                {uploading ? 'Inspecting Handwriting with Gemini AI...' : 'Submit & Verify with AI'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* AI Verification Result & Image Preview Modal */}
      {inspectTask && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="w-full max-w-2xl bg-white dark:bg-[#171F30] rounded-2xl p-6 max-h-[90vh] overflow-y-auto shadow-2xl space-y-4 text-xs">
            <div className="flex items-center justify-between border-b border-[#E7EBF2] dark:border-[#2A364F] pb-3">
              <div>
                <h3 className="text-base font-extrabold text-[#172033] dark:text-white">
                  AI Verification Report — {inspectTask.subject_name} ({inspectTask.chapter_name})
                </h3>
                <div className="text-[#758197]">
                  Status: <strong>{inspectTask.verification_status}</strong> • Estimated Completion:{' '}
                  <strong>{inspectTask.completion_estimate}%</strong>
                </div>
              </div>
              <button onClick={() => setInspectTask(null)}>
                <X className="w-5 h-5" />
              </button>
            </div>

            {inspectTask.latestVerification && (
              <div className="space-y-4">
                <div className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] space-y-2">
                  <div className="font-bold text-[#356DF3] flex items-center gap-1.5">
                    <Sparkles className="w-4 h-4" /> Gemini Examiner Feedback:
                  </div>
                  <p className="text-[#172033] dark:text-slate-200 leading-relaxed">
                    {inspectTask.latestVerification.constructive_feedback}
                  </p>
                </div>

                {inspectTask.latestVerification.handwriting_evaluation && (
                  <div className="p-4 rounded-xl bg-[#16A477]/10 border border-[#16A477]/25 space-y-3">
                    <div className="flex items-center justify-between">
                      <span className="font-extrabold text-[#16A477] text-xs uppercase tracking-wider">
                        Board Handwriting & Presentation Scorecard
                      </span>
                      <span className="px-2.5 py-0.5 rounded-lg bg-[#16A477] text-white font-mono font-extrabold text-xs">
                        Overall: {inspectTask.latestVerification.handwriting_evaluation.overall_presentation_score}/10
                      </span>
                    </div>

                    <div className="grid grid-cols-2 md:grid-cols-4 gap-2.5">
                      {[
                        {
                          label: 'Neatness & Legibility',
                          score: inspectTask.latestVerification.handwriting_evaluation.neatness_legibility_score,
                        },
                        {
                          label: 'Shirorekha / Baseline',
                          score: inspectTask.latestVerification.handwriting_evaluation.shirorekha_baseline_score,
                        },
                        {
                          label: 'Margins & Spacing',
                          score: inspectTask.latestVerification.handwriting_evaluation.margins_spacing_score,
                        },
                        {
                          label: 'Board Presentation',
                          score: inspectTask.latestVerification.handwriting_evaluation.board_presentation_score,
                        },
                      ].map((metric) => (
                        <div
                          key={metric.label}
                          className="p-2.5 rounded-lg bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F]"
                        >
                          <div className="font-mono text-sm font-extrabold text-[#356DF3]">
                            {metric.score}/10
                          </div>
                          <div className="text-[11px] font-semibold text-[#758197] mt-0.5">
                            {metric.label}
                          </div>
                        </div>
                      ))}
                    </div>

                    {(inspectTask.latestVerification.handwriting_evaluation.handwriting_tips || []).length > 0 && (
                      <div className="pt-1">
                        <div className="font-bold text-[#172033] dark:text-white mb-1">
                          Examiner Presentation Tips:
                        </div>
                        <ul className="list-disc pl-5 space-y-1 text-[#172033] dark:text-slate-300">
                          {inspectTask.latestVerification.handwriting_evaluation.handwriting_tips.map(
                            (tip: string, idx: number) => (
                              <li key={idx}>{tip}</li>
                            )
                          )}
                        </ul>
                      </div>
                    )}
                  </div>
                )}
              </div>
            )}

            {/* Uploaded Image Thumbnails */}
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
              {(inspectTask.submissions?.[0]?.images || []).map((img) => (
                <a
                  key={img.id}
                  href={img.relative_path}
                  target="_blank"
                  rel="noreferrer"
                  className="block border border-[#E7EBF2] dark:border-[#2A364F] rounded-xl overflow-hidden"
                >
                  <img
                    src={img.relative_path}
                    alt={img.file_name}
                    className="w-full h-36 object-cover"
                  />
                  <div className="p-2 text-[11px] truncate text-[#758197]">{img.file_name}</div>
                </a>
              ))}
            </div>

            {/* Manual Review Override Controls */}
            <div className="flex items-center justify-between pt-4 border-t border-[#E7EBF2] dark:border-[#2A364F]">
              <span className="text-[#758197]">Manual Review Override:</span>
              <div className="flex gap-2">
                <button
                  onClick={() => handleManualOverride(inspectTask.id, 'Verified Complete')}
                  className="px-3.5 py-1.5 rounded-lg bg-[#16A477] text-white font-bold"
                >
                  Mark Verified Complete (100%)
                </button>
                <button
                  onClick={() => handleManualOverride(inspectTask.id, 'Needs Correction')}
                  className="px-3.5 py-1.5 rounded-lg bg-[#E45B64] text-white font-bold"
                >
                  Mark Needs Correction
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
