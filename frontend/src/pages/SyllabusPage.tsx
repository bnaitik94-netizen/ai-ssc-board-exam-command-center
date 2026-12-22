import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import {
  BookOpen,
  FileText,
  Upload,
  Plus,
  CheckCircle2,
  X,
} from 'lucide-react';
import { api } from '../services/api';
import { Subject, Chapter, ChapterStatus } from '../types';
import { useApp } from '../context/AppContext';

const STATUS_OPTIONS: ChapterStatus[] = [
  'Not Started',
  'Learning',
  'Practicing',
  'Revision Completed',
  'Test Completed',
  'Fully Completed',
];

export const SyllabusPage: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const initialQuery = searchParams.get('q') || '';
  const { activeClass, setActiveClass, refreshAll } = useApp();

  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [selectedSubjectId, setSelectedSubjectId] = useState<number | null>(null);
  const [statusFilter, setStatusFilter] = useState<string>('All Chapters');
  const [search, setSearch] = useState<string>(initialQuery);
  const [activeChapter, setActiveChapter] = useState<Chapter | null>(null);
  const [chapterSubtab, setChapterSubtab] = useState<string>('Overview');
  const [showAddModal, setShowAddModal] = useState<boolean>(false);
  const [newChTitle, setNewChTitle] = useState<string>('');
  const [newChPdf, setNewChPdf] = useState<string>('');

  const loadSyllabus = async (cls = activeClass) => {
    const res = await api.getSyllabus(cls);
    const list = res.subjects || [];
    setSubjects(list);
    if (list.length > 0 && !selectedSubjectId) {
      setSelectedSubjectId(list[0].id);
    }
  };

  useEffect(() => {
    setSelectedSubjectId(null);
    loadSyllabus(activeClass);
  }, [activeClass]);

  const currentSubject =
    subjects.find((s) => s.id === selectedSubjectId) || subjects[0] || null;

  const handleStatusChange = async (ch: Chapter, status: ChapterStatus) => {
    await api.updateChapter(ch.id, { status });
    await loadSyllabus(activeClass);
    await refreshAll();
  };

  const handleMaterialUpload = async (chId: number, e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const fd = new FormData();
    fd.append('file', file);
    fd.append('material_type', 'Notes');
    fd.append('title', file.name);
    await api.uploadChapterMaterial(chId, fd);
    await loadSyllabus(activeClass);
  };

  const handleAddChapter = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!currentSubject || !newChTitle.trim()) return;
    await api.addChapter({
      subject_id: currentSubject.id,
      class_level: activeClass,
      title: newChTitle.trim(),
      pdf_filename: newChPdf.trim() || 'custom_notes.pdf',
    });
    setNewChTitle('');
    setNewChPdf('');
    setShowAddModal(false);
    await loadSyllabus(activeClass);
    await refreshAll();
  };

  const totalChapters = subjects.reduce((a, s) => a + s.totalChapters, 0);
  const completedChapters = subjects.reduce((a, s) => a + s.completedChapters, 0);
  const inProgressChapters = subjects.reduce((a, s) => a + s.inProgressChapters, 0);
  const overallPct = totalChapters > 0 ? Math.round((completedChapters / totalChapters) * 100) : 0;

  const displayedChapters = (currentSubject?.chapters || []).filter((c) => {
    const matchesSearch =
      !search.trim() ||
      c.title.toLowerCase().includes(search.toLowerCase()) ||
      (c.pdf_filename || '').toLowerCase().includes(search.toLowerCase());
    const matchesStatus =
      statusFilter === 'All Chapters' ||
      (statusFilter === 'Completed' && c.status === 'Fully Completed') ||
      (statusFilter === 'Revision' && c.status === 'Revision Completed') ||
      c.status === statusFilter;
    return matchesSearch && matchesStatus;
  });

  return (
    <div className="space-y-6">
      {/* Top Class Selector & Overall Progress */}
      <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-extrabold text-[#172033] dark:text-white">
            Maharashtra State Board Syllabus Tracker ({activeClass})
          </h1>
          <p className="text-xs text-[#758197] mt-0.5">
            Total Subjects: <strong>{subjects.length}</strong> • Total Chapters:{' '}
            <strong>{totalChapters}</strong> • Completed: <strong>{completedChapters}</strong> • In
            Progress: <strong>{inProgressChapters}</strong> • Overall: <strong>{overallPct}%</strong>
          </p>
        </div>

        <div className="flex items-center gap-2">
          {(['semiClass10', 'semiClass9', 'semiClass8'] as const).map((cls) => (
            <button
              key={cls}
              onClick={() => setActiveClass(cls)}
              className={`px-3.5 py-2 rounded-xl text-xs font-bold transition ${
                activeClass === cls
                  ? 'bg-[#356DF3] text-white'
                  : 'bg-[#F6F8FC] dark:bg-[#202B40] text-[#758197]'
              }`}
            >
              {cls}
            </button>
          ))}
        </div>
      </div>

      {/* Subject Cards Grid */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        {subjects.map((subj) => {
          const isSelected = currentSubject?.id === subj.id;
          return (
            <div
              key={subj.id}
              onClick={() => setSelectedSubjectId(subj.id)}
              className={`p-4 rounded-2xl border cursor-pointer transition ${
                isSelected
                  ? 'bg-[#356DF3] text-white border-[#356DF3] shadow-md'
                  : 'bg-white dark:bg-[#171F30] border-[#E7EBF2] dark:border-[#2A364F] hover:border-[#356DF3]'
              }`}
            >
              <div className="flex items-center justify-between mb-2">
                <BookOpen className="w-4 h-4" />
                <span className="font-mono text-xs font-bold">{subj.percentage}%</span>
              </div>
              <div className="text-xs font-extrabold truncate">{subj.name}</div>
              <div
                className={`text-[11px] mt-1 ${
                  isSelected ? 'text-white/80' : 'text-[#758197]'
                }`}
              >
                {subj.completedChapters}/{subj.totalChapters} Chapters
              </div>
            </div>
          );
        })}
      </div>

      {/* Selected Subject Chapters Panel */}
      {currentSubject && (
        <div className="bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] rounded-2xl p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <h2 className="text-lg font-extrabold text-[#172033] dark:text-white">
                {currentSubject.name} — Chapter Tracker ({currentSubject.completedChapters}/
                {currentSubject.totalChapters} Completed)
              </h2>
            </div>

            <div className="flex items-center gap-2">
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Filter chapters or PDF..."
                className="px-3 py-1.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] text-xs"
              />
              <button
                onClick={() => setShowAddModal(true)}
                className="px-3 py-1.5 rounded-xl bg-[#356DF3] text-white text-xs font-bold flex items-center gap-1"
              >
                <Plus className="w-3.5 h-3.5" /> Add Chapter
              </button>
            </div>
          </div>

          {/* Chapter Status Filter Tabs */}
          <div className="flex items-center gap-2 flex-wrap">
            {['All Chapters', 'Not Started', 'Learning', 'Practicing', 'Revision', 'Completed'].map(
              (tab) => (
                <button
                  key={tab}
                  onClick={() => setStatusFilter(tab)}
                  className={`px-3 py-1 rounded-lg text-xs font-bold ${
                    statusFilter === tab
                      ? 'bg-[#356DF3]/15 text-[#356DF3]'
                      : 'text-[#758197] hover:bg-[#F6F8FC] dark:hover:bg-[#202B40]'
                  }`}
                >
                  {tab}
                </button>
              )
            )}
          </div>

          {/* Chapter List */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {displayedChapters.map((ch) => (
              <div
                key={ch.id}
                className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F] flex flex-col justify-between gap-3"
              >
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono text-[11px] px-2 py-0.5 rounded bg-[#356DF3]/10 text-[#356DF3] font-bold">
                      {ch.pdf_filename || `Ch #${ch.chapter_number}`}
                    </span>
                    <select
                      value={ch.status}
                      onChange={(e) =>
                        handleStatusChange(ch, e.target.value as ChapterStatus)
                      }
                      className="px-2.5 py-1 rounded-lg bg-white dark:bg-[#171F30] border border-[#E7EBF2] dark:border-[#2A364F] text-xs font-bold"
                    >
                      {STATUS_OPTIONS.map((st) => (
                        <option key={st} value={st}>
                          {st}
                        </option>
                      ))}
                    </select>
                  </div>

                  <h3 className="text-sm font-bold text-[#172033] dark:text-white mt-2">
                    {ch.title}
                  </h3>

                  <div className="mt-2 flex items-center gap-2">
                    <div className="flex-1 h-1.5 rounded-full bg-white dark:bg-[#171F30] overflow-hidden">
                      <div
                        className="h-full bg-[#16A477]"
                        style={{ width: `${ch.completion_percentage}%` }}
                      />
                    </div>
                    <span className="font-mono text-[11px] font-bold text-[#16A477]">
                      {ch.completion_percentage}%
                    </span>
                  </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-[#E7EBF2] dark:border-[#2A364F] text-[11px]">
                  <button
                    onClick={() => {
                      setActiveChapter(ch);
                      setChapterSubtab('Overview');
                    }}
                    className="font-bold text-[#356DF3] hover:underline flex items-center gap-1"
                  >
                    <FileText className="w-3.5 h-3.5" /> Open 6-Tab Chapter Workspace
                  </button>

                  <label className="cursor-pointer font-semibold text-[#758197] hover:text-[#172033] dark:hover:text-white flex items-center gap-1">
                    <Upload className="w-3.5 h-3.5" /> Upload PDF/Notes
                    <input
                      type="file"
                      onChange={(e) => handleMaterialUpload(ch.id, e)}
                      className="hidden"
                    />
                  </label>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Chapter 6-Subtab Detail Modal */}
      {activeChapter && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="w-full max-w-2xl bg-white dark:bg-[#171F30] rounded-2xl p-6 max-h-[88vh] overflow-y-auto shadow-2xl space-y-4 text-xs">
            <div className="flex items-center justify-between border-b border-[#E7EBF2] dark:border-[#2A364F] pb-3">
              <div>
                <span className="font-mono text-[#356DF3] font-bold">
                  PDF: {activeChapter.pdf_filename}
                </span>
                <h3 className="text-base font-extrabold text-[#172033] dark:text-white">
                  {activeChapter.title}
                </h3>
              </div>
              <button onClick={() => setActiveChapter(null)}>
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="flex gap-2 flex-wrap border-b border-[#E7EBF2] dark:border-[#2A364F] pb-2">
              {[
                'Overview',
                'Chapter Notes',
                'Exercises',
                'Practice Questions',
                'Chapter Tests',
                'Revision History',
              ].map((st) => (
                <button
                  key={st}
                  onClick={() => setChapterSubtab(st)}
                  className={`px-3 py-1.5 rounded-lg font-bold ${
                    chapterSubtab === st
                      ? 'bg-[#356DF3] text-white'
                      : 'bg-[#F6F8FC] dark:bg-[#202B40] text-[#758197]'
                  }`}
                >
                  {st}
                </button>
              ))}
            </div>

            <div className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] space-y-3">
              <div>
                <strong>Current Status:</strong> {activeChapter.status} (
                {activeChapter.completion_percentage}%)
              </div>
              <div>
                <strong>Summary & Reference:</strong> {activeChapter.summary_notes}
              </div>
              {(activeChapter.materials || []).length > 0 && (
                <div>
                  <strong>Uploaded Study Materials:</strong>
                  <ul className="list-disc pl-5 mt-1">
                    {activeChapter.materials?.map((m) => (
                      <li key={m.id}>
                        <a
                          href={m.file_path}
                          target="_blank"
                          rel="noreferrer"
                          className="text-[#356DF3] underline"
                        >
                          {m.title}
                        </a>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              <div className="flex gap-2 pt-2">
                <button
                  onClick={() => {
                    handleStatusChange(activeChapter, 'Fully Completed');
                    setActiveChapter(null);
                  }}
                  className="px-4 py-2 rounded-xl bg-[#16A477] text-white font-bold flex items-center gap-1"
                >
                  <CheckCircle2 className="w-4 h-4" /> Mark Chapter Fully Completed
                </button>
                <button
                  onClick={() => {
                    setActiveChapter(null);
                    navigate('/mock-tests');
                  }}
                  className="px-4 py-2 rounded-xl bg-[#356DF3] text-white font-bold"
                >
                  Take Chapter Test
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Add Chapter Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <form
            onSubmit={handleAddChapter}
            className="w-full max-w-md bg-white dark:bg-[#171F30] rounded-2xl p-6 space-y-4 text-xs"
          >
            <h3 className="text-base font-extrabold text-[#172033] dark:text-white">
              Add New Chapter to {currentSubject?.name}
            </h3>
            <input
              type="text"
              required
              value={newChTitle}
              onChange={(e) => setNewChTitle(e.target.value)}
              placeholder="Chapter title..."
              className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
            />
            <input
              type="text"
              value={newChPdf}
              onChange={(e) => setNewChPdf(e.target.value)}
              placeholder="PDF filename (e.g. 10mar_extra.pdf)"
              className="w-full p-2.5 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] border border-[#E7EBF2] dark:border-[#2A364F]"
            />
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setShowAddModal(false)}
                className="px-4 py-2 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] font-bold"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-4 py-2 rounded-xl bg-[#356DF3] text-white font-bold"
              >
                Save Chapter
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};
