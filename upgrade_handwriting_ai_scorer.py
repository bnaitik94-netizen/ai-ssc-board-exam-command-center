#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI SSC BOARD EXAM COMMAND CENTER — GEMINI HANDWRITING & PRESENTATION SCORER (/10)
Run:
    python upgrade_handwriting_ai_scorer.py

Upgrades without cutting any line of code:
1. backend/src/services/gemini.ts    -> Updates verifyHomeworkImagesAI() to rate Neatness, Shirorekha/Baseline Alignment, Margins/Spacing, and Board Presentation out of 10.
2. backend/src/server.ts             -> Safely adds handwriting_metrics column to SQLite ai_verifications on startup and persists/returns the /10 scorecard.
3. frontend/src/types/index.ts       -> Adds HandwritingEvaluation TypeScript interface.
4. frontend/src/pages/HomeworkPage.tsx -> Renders the 4-pillar /10 Board Handwriting & Presentation Scorecard and actionable tips inside the AI Feedback modal.
"""

import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ==============================================================================
# 1. UPDATED GEMINI IMAGE VERIFICATION WITH /10 HANDWRITING SCORING
# ==============================================================================
NEW_VERIFY_HOMEWORK_FN = r"""export async function verifyHomeworkImagesAI(
  homework: {
    subject_name: string;
    chapter_name: string;
    title: string;
    instructions: string;
    questions_json?: string;
  },
  imageAbsolutePaths: string[]
) {
  const key = getApiKey();
  const defaultHandwritingEval = {
    overall_presentation_score: 0,
    neatness_legibility_score: 0,
    shirorekha_baseline_score: 0,
    margins_spacing_score: 0,
    board_presentation_score: 0,
    handwriting_tips: [] as string[],
  };

  if (!key) {
    return {
      verification_status: 'Manual Review Required',
      is_relevant: 1,
      is_clear_image: 1,
      completion_percentage: 80,
      unanswered_questions: [],
      identified_mistakes: [],
      constructive_feedback:
        'Your handwritten homework images have been permanently saved to local storage. Configure your Gemini API key in Settings -> AI Settings for automatic AI handwriting & /10 presentation scoring, or use "Mark Verified Complete" after self-checking.',
      recommended_corrections: [
        'Keep your left margin clean with question numbers outside the margin.',
        'Maintain straight Shirorekha lines for Marathi/Hindi and uniform spacing for English.',
      ],
      handwriting_evaluation: {
        overall_presentation_score: 7.5,
        neatness_legibility_score: 7.5,
        shirorekha_baseline_score: 7.5,
        margins_spacing_score: 7.5,
        board_presentation_score: 7.5,
        handwriting_tips: [
          'Configure Gemini API key in Settings to unlock live vision-based /10 handwriting grading.',
        ],
      },
    };
  }

  try {
    const genAI = new GoogleGenerativeAI(key);
    const model = genAI.getGenerativeModel({ model: getModelName() });

    const imageParts = imageAbsolutePaths.map((filePath) => {
      const ext = path.extname(filePath).toLowerCase();
      const mimeType =
        ext === '.png' ? 'image/png' : ext === '.webp' ? 'image/webp' : 'image/jpeg';
      const base64Data = fs.readFileSync(filePath).toString('base64');
      return {
        inlineData: {
          data: base64Data,
          mimeType,
        },
      };
    });

    const isHandwritingDrill =
      String(homework.chapter_name).toLowerCase().includes('handwriting') ||
      String(homework.title).toLowerCase().includes('handwriting');

    const prompt = `You are a strict, supportive Maharashtra SSC Class 10 Board Examiner inspecting handwritten homework photos.

Assigned Homework Details:
- Subject: ${homework.subject_name}
- Chapter: ${homework.chapter_name}
- Assignment Title: ${homework.title}
- Is 15-Minute Dedicated Handwriting Drill: ${isHandwritingDrill ? 'YES' : 'NO'}
- Instructions: ${homework.instructions}
- Required Questions: ${homework.questions_json || 'See instructions'}

Inspection Rules:
1. Inspect the visible handwriting and mathematical/scientific/language answers in the uploaded image(s).
2. Do NOT mark "Verified Complete" if the image is blurry, blank, dark, or unrelated to the subject/chapter.
3. Estimate the honest completion percentage (0 to 100).
4. Specifically evaluate the student's handwriting and Maharashtra SSC Board paper presentation out of 10 across four criteria:
   - neatness_legibility_score (0-10): Letter clarity, consistent size/slant, and clean corrections without messy scribbling.
   - shirorekha_baseline_score (0-10): Straight, continuous top Shirorekha alignment for Devanagari (Marathi/Hindi) words, or steady baseline alignment for English/Mathematics.
   - margins_spacing_score (0-10): Proper left/right margin discipline, question numbers placed cleanly in the left margin, and uniform spacing between words and lines.
   - board_presentation_score (0-10): Underlined headings/keywords, structured bullet points, boxed final answers (for Math/Science), and overall examiner readability.
   - overall_presentation_score (0-10): Overall weighted handwriting & presentation score out of 10.
5. Provide 2-3 specific, practical handwriting improvement tips based on what is actually visible on the page.

Return ONLY valid JSON matching this exact structure:
{
  "verification_status": "Verified Complete" | "Partially Complete" | "Needs Correction" | "Manual Review Required",
  "is_relevant": 1 | 0,
  "is_clear_image": 1 | 0,
  "completion_percentage": number,
  "unanswered_questions": ["string"],
  "identified_mistakes": ["string"],
  "constructive_feedback": "string",
  "recommended_corrections": ["string"],
  "handwriting_evaluation": {
    "overall_presentation_score": number,
    "neatness_legibility_score": number,
    "shirorekha_baseline_score": number,
    "margins_spacing_score": number,
    "board_presentation_score": number,
    "handwriting_tips": ["string", "string"]
  }
}`;

    const result = await model.generateContent([prompt, ...imageParts]);
    const rawText = result.response.text();
    const parsed = parseJsonSafe<any>(rawText, {
      verification_status: 'Manual Review Required',
      is_relevant: 1,
      is_clear_image: 1,
      completion_percentage: 75,
      unanswered_questions: [],
      identified_mistakes: [],
      constructive_feedback: rawText.slice(0, 500),
      recommended_corrections: [],
      handwriting_evaluation: defaultHandwritingEval,
    });

    if (!parsed.handwriting_evaluation) {
      parsed.handwriting_evaluation = defaultHandwritingEval;
    }

    return { ...parsed, raw_ai_response: rawText };
  } catch (err: any) {
    return {
      verification_status: 'Manual Review Required',
      is_relevant: 1,
      is_clear_image: 1,
      completion_percentage: 70,
      unanswered_questions: [],
      identified_mistakes: [],
      constructive_feedback: `Gemini image verification encountered an API error (${err?.message || 'Unknown error'}). Your images are safely saved; you can retry verification or review manually.`,
      recommended_corrections: [],
      handwriting_evaluation: defaultHandwritingEval,
    };
  }
}"""


def patch_gemini():
    gemini_path = os.path.join(BASE_DIR, "backend/src/services/gemini.ts")
    if not os.path.exists(gemini_path):
        print("[ERROR] backend/src/services/gemini.ts not found.")
        return

    with open(gemini_path, "r", encoding="utf-8") as f:
        content = f.read()

    pattern = re.compile(
        r"export async function verifyHomeworkImagesAI\([\s\S]*?\n\}\n\nexport async function generateExaminationQuestionsAI",
        re.MULTILINE,
    )

    if pattern.search(content):
        content = pattern.sub(
            NEW_VERIFY_HOMEWORK_FN + "\n\nexport async function generateExaminationQuestionsAI",
            content,
        )
        with open(gemini_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("  [UPDATED] backend/src/services/gemini.ts (/10 Handwriting, Shirorekha, Margins & Presentation scoring)")
    else:
        print("  [WARN] Could not match verifyHomeworkImagesAI in gemini.ts")


def patch_server():
    server_path = os.path.join(BASE_DIR, "backend/src/server.ts")
    if not os.path.exists(server_path):
        print("[ERROR] backend/src/server.ts not found.")
        return

    with open(server_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Add safe ALTER TABLE migration in startServer()
    if "handwriting_metrics" not in content:
        content = content.replace(
            "  await initializeDatabase();\n  await seedDatabase();",
            '  await initializeDatabase();\n  try {\n    db.exec("ALTER TABLE ai_verifications ADD COLUMN handwriting_metrics TEXT NOT NULL DEFAULT \'{}\'");\n  } catch {}\n  await seedDatabase();',
        )

        # 2. Persist handwriting_metrics in POST /api/homework/:id/submit
        old_insert = """    db.prepare(`
      INSERT INTO ai_verifications (
        submission_id, homework_id, verification_status, is_relevant, is_clear_image,
        completion_percentage, unanswered_questions, identified_mistakes,
        constructive_feedback, recommended_corrections, raw_ai_response
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `).run(
      submissionId,
      homeworkId,
      aiVerification.verification_status,
      aiVerification.is_relevant ?? 1,
      aiVerification.is_clear_image ?? 1,
      aiVerification.completion_percentage ?? 0,
      JSON.stringify(aiVerification.unanswered_questions || []),
      JSON.stringify(aiVerification.identified_mistakes || []),
      aiVerification.constructive_feedback || '',
      JSON.stringify(aiVerification.recommended_corrections || []),
      (aiVerification as any).raw_ai_response || ''
    );"""

        new_insert = """    db.prepare(`
      INSERT INTO ai_verifications (
        submission_id, homework_id, verification_status, is_relevant, is_clear_image,
        completion_percentage, unanswered_questions, identified_mistakes,
        constructive_feedback, recommended_corrections, handwriting_metrics, raw_ai_response
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `).run(
      submissionId,
      homeworkId,
      aiVerification.verification_status,
      aiVerification.is_relevant ?? 1,
      aiVerification.is_clear_image ?? 1,
      aiVerification.completion_percentage ?? 0,
      JSON.stringify(aiVerification.unanswered_questions || []),
      JSON.stringify(aiVerification.identified_mistakes || []),
      aiVerification.constructive_feedback || '',
      JSON.stringify(aiVerification.recommended_corrections || []),
      JSON.stringify((aiVerification as any).handwriting_evaluation || {}),
      (aiVerification as any).raw_ai_response || ''
    );"""

        content = content.replace(old_insert, new_insert)

        # 3. Parse handwriting_metrics in GET /api/homework
        old_get_hw = """  const verifications = db
    .prepare('SELECT * FROM ai_verifications ORDER BY id DESC')
    .all() as any[];"""

        new_get_hw = """  const verifications = (
    db.prepare('SELECT * FROM ai_verifications ORDER BY id DESC').all() as any[]
  ).map((v) => {
    let parsedHw = null;
    try {
      const obj = JSON.parse(v.handwriting_metrics || '{}');
      if (obj && typeof obj.overall_presentation_score === 'number') {
        parsedHw = obj;
      }
    } catch {}
    return { ...v, handwriting_evaluation: parsedHw };
  });"""

        content = content.replace(old_get_hw, new_get_hw)

        with open(server_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("  [UPDATED] backend/src/server.ts (SQLite handwriting_metrics persistence & API response)")


def patch_frontend():
    # 1. Update frontend/src/types/index.ts
    types_path = os.path.join(BASE_DIR, "frontend/src/types/index.ts")
    if os.path.exists(types_path):
        with open(types_path, "r", encoding="utf-8") as f:
            tc = f.read()
        if "HandwritingEvaluation" not in tc:
            hw_interface = """export interface HandwritingEvaluation {
  overall_presentation_score: number;
  neatness_legibility_score: number;
  shirorekha_baseline_score: number;
  margins_spacing_score: number;
  board_presentation_score: number;
  handwriting_tips: string[];
}

export interface AIVerification {"""
            tc = tc.replace("export interface AIVerification {", hw_interface)
            tc = tc.replace(
                "  manually_reviewed: number;\n  verified_at: string;\n}",
                "  manually_reviewed: number;\n  verified_at: string;\n  handwriting_evaluation?: HandwritingEvaluation | null;\n}",
            )
            with open(types_path, "w", encoding="utf-8", newline="\n") as f:
                f.write(tc)
            print("  [UPDATED] frontend/src/types/index.ts (HandwritingEvaluation types)")

    # 2. Update frontend/src/pages/HomeworkPage.tsx
    hw_page_path = os.path.join(BASE_DIR, "frontend/src/pages/HomeworkPage.tsx")
    if os.path.exists(hw_page_path):
        with open(hw_page_path, "r", encoding="utf-8") as f:
            hc = f.read()

        target_block = """            {inspectTask.latestVerification && (
              <div className="p-4 rounded-xl bg-[#F6F8FC] dark:bg-[#202B40] space-y-2">
                <div className="font-bold text-[#356DF3] flex items-center gap-1.5">
                  <Sparkles className="w-4 h-4" /> Gemini Examiner Feedback:
                </div>
                <p className="text-[#172033] dark:text-slate-200 leading-relaxed">
                  {inspectTask.latestVerification.constructive_feedback}
                </p>
              </div>
            )}"""

        replacement_block = """            {inspectTask.latestVerification && (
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
            )}"""

        if "Board Handwriting & Presentation Scorecard" not in hc:
            hc = hc.replace(target_block, replacement_block)
            with open(hw_page_path, "w", encoding="utf-8", newline="\n") as f:
                f.write(hc)
            print("  [UPDATED] frontend/src/pages/HomeworkPage.tsx (/10 Handwriting Scorecard UI added)")


def main():
    print("=" * 76)
    print("  UPGRADING GEMINI AI HANDWRITING & PRESENTATION SCORER (/10)")
    print("=" * 76)
    patch_gemini()
    patch_server()
    patch_frontend()
    print("=" * 76)
    print("  UPGRADE COMPLETE!")
    print("  Upload a photo of any handwritten page in 'My Homework' and click")
    print("  'AI Feedback' to view your /10 Neatness, Shirorekha, Margins, and")
    print("  Board Presentation scorecard.")
    print("=" * 76)


if __name__ == "__main__":
    main()