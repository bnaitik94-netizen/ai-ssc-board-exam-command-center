import { db } from './database';

export interface BoardPaperSeed {
  code: string;
  event_type: 'Practical' | 'Theory';
  subject_name: string;
  paper_title: string;
  exam_date: string;
  end_date: string;
  day_name: string;
  exam_timing: string;
  marks: number;
  gap_days: number;
  notes: string;
  display_order: number;
}

export const OFFICIAL_SSC_2027_TIMETABLE: BoardPaperSeed[] = [
  {
    code: 'PRAC-2027',
    event_type: 'Practical',
    subject_name: 'All Subjects (Practicals & Orals)',
    paper_title: 'Practical, Oral & Internal Assessments Window',
    exam_date: '2027-01-28',
    end_date: '2027-02-13',
    day_name: 'Thu – Sat',
    exam_timing: 'School Schedule (20 Marks Internal)',
    marks: 20,
    gap_days: 0,
    notes: 'Complete Science journals, Math assignments, and Marathi/English/Hindi orals before Feb 13.',
    display_order: 1,
  },
  {
    code: 'SSC-01',
    event_type: 'Theory',
    subject_name: '1. Marathi',
    paper_title: 'First Language: Marathi (Index 01)',
    exam_date: '2027-02-15',
    end_date: '2027-02-15',
    day_name: 'Monday',
    exam_timing: '11:00 AM – 02:00 PM',
    marks: 80,
    gap_days: 1,
    notes: 'Opening Board Paper. Revise स्थूलवाचन, काव्यरसग्रहण, व्याकरण (16M) & उपयोजित लेखन (24M).',
    display_order: 2,
  },
  {
    code: 'SSC-17',
    event_type: 'Theory',
    subject_name: '2. English',
    paper_title: 'English — Third / First Language',
    exam_date: '2027-02-22',
    end_date: '2027-02-22',
    day_name: 'Monday',
    exam_timing: '11:00 AM – 02:00 PM',
    marks: 80,
    gap_days: 6,
    notes: '6 Full Gap Days! Master Poem Appreciation, Language Study, and Writing Skills (25M).',
    display_order: 3,
  },
  {
    code: 'SSC-15',
    event_type: 'Theory',
    subject_name: '3. Hindi',
    paper_title: 'Hindi — Second / Third Language',
    exam_date: '2027-02-24',
    end_date: '2027-02-24',
    day_name: 'Wednesday',
    exam_timing: '11:00 AM – 02:00 PM',
    marks: 80,
    gap_days: 1,
    notes: '1 Gap Day (Feb 23). Pre-revise Hindi grammar & writing formats during the English gap.',
    display_order: 4,
  },
  {
    code: 'SSC-71A',
    event_type: 'Theory',
    subject_name: '4. Math Part-1',
    paper_title: 'Mathematics Part I – Algebra (Code 71)',
    exam_date: '2027-03-02',
    end_date: '2027-03-02',
    day_name: 'Tuesday',
    exam_timing: '11:00 AM – 01:00 PM',
    marks: 40,
    gap_days: 5,
    notes: '5 Full Gap Days! Solve Q4 & Q5 HOTS, Cramer’s Rule, Quadratic word problems, and Statistics graphs.',
    display_order: 5,
  },
  {
    code: 'SSC-71B',
    event_type: 'Theory',
    subject_name: '5. Math Part-2',
    paper_title: 'Mathematics Part II – Geometry (Code 71)',
    exam_date: '2027-03-04',
    end_date: '2027-03-04',
    day_name: 'Thursday',
    exam_timing: '11:00 AM – 01:00 PM',
    marks: 40,
    gap_days: 1,
    notes: '1 Gap Day (Mar 3). Revise BPT, Circle theorems, Geometric Constructions, Trigonometry & Mensuration formulas.',
    display_order: 6,
  },
  {
    code: 'SSC-72A',
    event_type: 'Theory',
    subject_name: '6. Science Part-1',
    paper_title: 'Science and Technology Part I (Code 72)',
    exam_date: '2027-03-08',
    end_date: '2027-03-08',
    day_name: 'Monday',
    exam_timing: '11:00 AM – 01:00 PM',
    marks: 40,
    gap_days: 3,
    notes: '3 Gap Days! Practice Physics numericals, Ray Diagrams, Chemical Equations, Metallurgy & Carbon IUPAC.',
    display_order: 7,
  },
  {
    code: 'SSC-72B',
    event_type: 'Theory',
    subject_name: '7. Science Part-2',
    paper_title: 'Science and Technology Part II (Code 72)',
    exam_date: '2027-03-11',
    end_date: '2027-03-11',
    day_name: 'Thursday',
    exam_timing: '11:00 AM – 01:00 PM',
    marks: 40,
    gap_days: 2,
    notes: '2 Gap Days! Revise Biology diagrams, Life Processes cycles, Animal Classification & Green Energy flowcharts.',
    display_order: 8,
  },
  {
    code: 'SSC-73A',
    event_type: 'Theory',
    subject_name: '8. Itihas & 10. Rajyashastra',
    paper_title: 'Social Sciences Paper I – History & Political Science (Code 73)',
    exam_date: '2027-03-13',
    end_date: '2027-03-13',
    day_name: 'Saturday',
    exam_timing: '11:00 AM – 01:00 PM',
    marks: 40,
    gap_days: 1,
    notes: '1 Gap Day (Mar 12). Focus on concept charts (संकल्पनाचित्र), Give Reasons, and Political Science short notes.',
    display_order: 9,
  },
  {
    code: 'SSC-73B',
    event_type: 'Theory',
    subject_name: '9. Bhugol',
    paper_title: 'Social Sciences Paper II – Geography (Code 73)',
    exam_date: '2027-03-15',
    end_date: '2027-03-15',
    day_name: 'Monday',
    exam_timing: '11:00 AM – 01:00 PM',
    marks: 40,
    gap_days: 1,
    notes: 'Final Board Paper! Practice India & Brazil Map Marking, Graph Reading/Drawing, and Geographical Reasons.',
    display_order: 10,
  },
];

export function ensureBoardTimetableInitialized(): void {
  db.exec(`
    CREATE TABLE IF NOT EXISTS board_timetable (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      code TEXT NOT NULL UNIQUE,
      event_type TEXT NOT NULL DEFAULT 'Theory',
      subject_name TEXT NOT NULL,
      paper_title TEXT NOT NULL,
      exam_date TEXT NOT NULL,
      end_date TEXT NOT NULL,
      day_name TEXT NOT NULL,
      exam_timing TEXT NOT NULL,
      marks INTEGER NOT NULL DEFAULT 40,
      gap_days INTEGER NOT NULL DEFAULT 1,
      status TEXT NOT NULL DEFAULT 'Upcoming',
      notes TEXT NOT NULL DEFAULT '',
      display_order INTEGER NOT NULL DEFAULT 1
    );
  `);

  const countRow = db.prepare('SELECT COUNT(*) as c FROM board_timetable').get() as { c: number };
  if (!countRow || countRow.c === 0) {
    for (const item of OFFICIAL_SSC_2027_TIMETABLE) {
      db.prepare(`
        INSERT INTO board_timetable (
          code, event_type, subject_name, paper_title, exam_date, end_date,
          day_name, exam_timing, marks, gap_days, status, notes, display_order
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Upcoming', ?, ?)
      `).run(
        item.code,
        item.event_type,
        item.subject_name,
        item.paper_title,
        item.exam_date,
        item.end_date,
        item.day_name,
        item.exam_timing,
        item.marks,
        item.gap_days,
        item.notes,
        item.display_order
      );
    }
  }

  // Update default exam date in student_profile if still on old placeholder date
  const prof = db.prepare('SELECT exam_date FROM student_profile WHERE id = 1').get() as
    | { exam_date: string }
    | undefined;
  if (prof && (prof.exam_date === '2027-03-01T10:30:00' || !prof.exam_date)) {
    db.prepare("UPDATE student_profile SET exam_date = '2027-02-15T11:00:00' WHERE id = 1").run();
  }
}

export function getEnrichedBoardTimetable() {
  const rows = db
    .prepare('SELECT * FROM board_timetable ORDER BY display_order ASC')
    .all() as any[];

  const nowMs = Date.now();
  return rows.map((row) => {
    const startTarget = new Date(`${row.exam_date}T11:00:00`).getTime();
    const diffMs = startTarget - nowMs;
    const daysRemaining = Math.max(0, Math.ceil(diffMs / (1000 * 60 * 60 * 24)));
    return {
      ...row,
      daysRemaining,
      isPast: diffMs < 0 && row.status !== 'Upcoming',
    };
  });
}

export function getGapDayScheduleForDate(dateStr: string): Array<string[]> | null {
  // Practical window: Jan 28 - Feb 13, 2027
  if (dateStr >= '2027-01-28' && dateStr <= '2027-02-13') {
    return [
      ['06:30', '08:30', '1. Marathi / 2. English / 3. Hindi', 'Language Practicals & Orals', 'Practical Prep', 'Oral Reading, Listening Skill & Viva Revision (Practical Window)'],
      ['09:00', '10:30', '6. Science Part-1 & Part-2', 'Science Practical Experiments', 'Practical Prep', 'Revise Practical Journal Diagrams, Observations & Viva Questions'],
      ['11:00', '16:00', 'School Practical / Internal Exams', 'MSBSHSE Practical Window (Jan 28 – Feb 13)', 'Practical', 'Attend Scheduled School Practical, Oral & Internal Assessments'],
      ['17:50', '18:00', 'Live Class Prep', '5:50 PM Reminder Alert', 'Reminder', '10-Minute Prep Before 6:00 PM Live Online Revision Class'],
      ['18:00', '21:00', 'Live Online Classes', 'Final Board Marathon Batch', 'Live Class', 'Live Online Revision Classes (6:00 PM – 9:00 PM)'],
      ['21:15', '22:15', '1. Marathi (Feb 15 Opening Paper)', 'Pre-Exam Countdown Prep', 'Revision', 'Solve 1 Marathi Section / Writing Skill for Feb 15 Opening Paper'],
      ['22:15', '22:30', 'Marathi / English / Hindi', 'HANDWRITING-15M (Photo Required)', 'Handwriting', 'Permanent 15-Minute Board Presentation Drill & Photo Upload'],
    ];
  }

  // Official Theory Exam & Gap-Day Window: Feb 14 - Mar 15, 2027
  if (dateStr >= '2027-02-14' && dateStr <= '2027-03-15') {
    const papers = db
      .prepare("SELECT * FROM board_timetable WHERE event_type = 'Theory' ORDER BY exam_date ASC")
      .all() as any[];

    const examToday = papers.find((p) => p.exam_date === dateStr);
    const nextPaper = papers.find((p) => p.exam_date > dateStr);

    if (examToday) {
      return [
        ['06:30', '08:30', examToday.subject_name, examToday.paper_title, 'Final Revision', `Morning Formula / Keyword Quick Scan for Today's Board Exam (${examToday.subject_name})`],
        ['08:30', '10:00', 'Exam Hall Prep', 'Hall Ticket, Pens, Geometry Box & Light Breakfast', 'Break', 'Calm Preparation & Travel to Board Exam Center (Reach by 10:30 AM)'],
        ['11:00', examToday.marks === 80 ? '14:00' : '13:00', examToday.subject_name, `OFFICIAL BOARD PAPER (${examToday.marks} Marks)`, 'Board Exam', `${examToday.paper_title} — ${examToday.exam_timing}`],
        ['15:30', '17:30', 'Post-Exam Recovery', 'Rest & Mental Reset', 'Break', 'Avoid over-discussing past paper; rest well before next paper prep'],
        ['18:30', '21:00', nextPaper ? nextPaper.subject_name : 'Celebration!', nextPaper ? `Next Paper: ${nextPaper.exam_date}` : 'All SSC Exams Completed', 'Gap-Day Revision', nextPaper ? `Start Light Revision for Next Paper: ${nextPaper.subject_name} (${nextPaper.exam_date})` : 'All Official SSC 2027 Theory Exams Completed!'],
      ];
    }

    if (nextPaper) {
      return [
        ['07:00', '09:30', nextPaper.subject_name, `Gap-Day Focus (${nextPaper.exam_date})`, 'Gap-Day Revision', `High-Weightage Chapters & Board PYQs for ${nextPaper.subject_name}`],
        ['10:00', '12:30', nextPaper.subject_name, `${nextPaper.marks}-Mark Timed Paper Practice`, 'Mock Paper', `Write 1 Full Timed Paper (${nextPaper.exam_timing}) Matching Official Board Shift`],
        ['14:30', '17:00', nextPaper.subject_name, 'Weak Chapters & Diagrams / Formulas', 'Gap-Day Revision', `${nextPaper.notes}`],
        ['18:00', '20:30', nextPaper.subject_name, 'Live Doubt / Marathon Revision', 'Live Class', `Targeted Board Marathon Revision for ${nextPaper.subject_name}`],
        ['21:00', '22:15', nextPaper.subject_name, 'Rapid Flashcards & Paper Presentation Check', 'Revision', 'Final Checklist Review + Sleep Early for Peak Exam Recall'],
      ];
    }
  }

  return null;
}
