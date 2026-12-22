export interface StudentProfile {
  id: number;
  name: string;
  class_name: string;
  board: string;
  medium: string;
  school_name: string;
  school_start_time: string;
  school_end_time: string;
  academic_year: string;
  target_percentage: number;
  target_marks: number;
  exam_date: string;
  daily_study_hours: number;
  preferred_study_time: string;
}

export interface SyllabusMaterial {
  id: number;
  subject_id: number;
  chapter_id: number;
  material_type: string;
  title: string;
  file_path: string;
  file_name: string;
  uploaded_at: string;
}

export type ChapterStatus =
  | 'Not Started'
  | 'Learning'
  | 'Practicing'
  | 'Revision Completed'
  | 'Test Completed'
  | 'Fully Completed';

export interface Chapter {
  id: number;
  subject_id: number;
  class_level: string;
  chapter_number: number;
  title: string;
  pdf_filename: string;
  weightage_marks: number;
  importance: string;
  status: ChapterStatus;
  completion_percentage: number;
  notes_uploaded: number;
  exercise_completed: number;
  test_completed: number;
  revision_count: number;
  confidence_level: number;
  last_studied_date: string | null;
  next_revision_date: string | null;
  summary_notes: string;
  materials?: SyllabusMaterial[];
}

export interface Subject {
  id: number;
  class_level: string;
  code: string;
  name: string;
  category: string;
  icon: string;
  color: string;
  total_marks: number;
  board_paper_marks: number;
  internal_marks: number;
  display_order: number;
  totalChapters: number;
  completedChapters: number;
  inProgressChapters: number;
  remainingChapters: number;
  percentage: number;
  chapters?: Chapter[];
}

export interface DailyMission {
  id: number;
  mission_date: string;
  mission_code: string;
  subject_id: number;
  subject_name: string;
  chapter_id: number;
  chapter_name: string;
  topic: string;
  task_description: string;
  detailed_instructions: string;
  learning_objectives: string;
  required_questions: string;
  question_count: number;
  estimated_minutes: number;
  actual_minutes_spent: number;
  difficulty: string;
  priority: string;
  deadline: string;
  proof_type: string;
  status: 'Pending' | 'In Progress' | 'Completed' | 'Missed';
  is_recovery: number;
  marked_for_review: number;
}

export interface HandwritingEvaluation {
  overall_presentation_score: number;
  neatness_legibility_score: number;
  shirorekha_baseline_score: number;
  margins_spacing_score: number;
  board_presentation_score: number;
  handwriting_tips: string[];
}

export interface AIVerification {
  id: number;
  submission_id: number;
  homework_id: number;
  verification_status: string;
  is_relevant: number;
  is_clear_image: number;
  completion_percentage: number;
  unanswered_questions: string;
  identified_mistakes: string;
  constructive_feedback: string;
  recommended_corrections: string;
  manually_reviewed: number;
  verified_at: string;
  handwriting_evaluation?: HandwritingEvaluation | null;
}

export interface UploadedImage {
  id: number;
  submission_id: number;
  homework_id: number;
  file_name: string;
  relative_path: string;
  uploaded_at: string;
}

export interface HomeworkSubmission {
  id: number;
  homework_id: number;
  submitted_at: string;
  student_notes: string;
  page_count: number;
  verification_status: string;
  xp_awarded: number;
  images: UploadedImage[];
  verification: AIVerification | null;
}

export interface HomeworkTask {
  id: number;
  mission_id: number | null;
  assigned_date: string;
  subject_id: number;
  subject_name: string;
  chapter_id: number;
  chapter_name: string;
  title: string;
  instructions: string;
  questions_json: string;
  expected_pages: number;
  deadline: string;
  submission_status: string;
  verification_status: string;
  completion_estimate: number;
  is_recovery: number;
  submissions: HomeworkSubmission[];
  latestVerification: AIVerification | null;
}

export interface RecoveryMission {
  id: number;
  assigned_date: string;
  recovery_level: number;
  missed_homework_ids: string;
  title: string;
  description: string;
  quiz_questions_json: string;
  pending_recovery_minutes: number;
  recovery_points: number;
  completion_percentage: number;
  status: string;
}

export interface NotificationItem {
  id: number;
  category: string;
  title: string;
  message: string;
  action_route: string;
  is_read: number;
  created_at: string;
}
