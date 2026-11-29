# Version 2 Specification — Compact Printable Exam-Ready Q&A PDF

Output filename pattern: `<SUBJECT>_V2_Exam_Ready_Notes.pdf`

## 1. Strict Inclusion vs Exclusion Rules

| MUST INCLUDE (Only These) | MUST EXCLUDE (Zero Exceptions) |
|---|---|
| Unit Name (`add_compact_unit_header`) | Cover page & course intro blurbs |
| Question ID & Text (`add_compact_question_header`) | Index / Table of Contents |
| Neat Black-and-White Diagrams (`11–12 pt` labels) | Priority, Probability %, PYQ counts, or marks badges |
| Strict-Marks Exam-Ready Answers (`11 pt` Arial) | Syllabus scope paragraphs or removed-topic tables |
| Minimal footer (`Page X of Y` via `CompactCanvas`) | Top running headers, colored boxes, shadows, Quick Revision appendix |

## 2. Typography & Print Setup
- **Page size & margins**: A4, `30 pt` left/right margins (`V2_WIDTH = 535.0`), `CompactCanvas` footer only.
- **Font hierarchy (`Arial` TTF)**:
  - Unit Heading: `14 pt` Bold
  - Question Heading: `12 pt` Bold (`keepWithNext=True`, paired with `CondPageBreak(85)`)
  - Subheadings: `11 pt` Bold
  - Answer Body & Bullets: **`11 pt`** Regular (`leading=13.5`)
  - Table Header / Body: `10.5 pt` (`make_bw_table`)
  - Diagram Labels & Captions: `11–12 pt` (`Figure: <Title>`, **no figure numbers** so captions match inline `"see Q5.7 diagram"` refs)
- **Strict Pure Black-and-White**: Zero colored text, zero tinted backgrounds, zero decorative borders.

## 3. Strict Marks Answer Rubric & Language Rules
Write in **simple, everyday English** that a student can memorize quickly and write neatly by hand within **10–14 minutes per question** (calibrate target length to the confirmed exam mark value):

- **For 5–6 Marks**: ~110–150 words + 1 compact diagram or 4-row table (`1. Definition/Intro`, `2. Diagram/Table`, `3. 3–4 Key Points / Working`).
- **For 7–8 Marks**: ~140–190 words + 1 diagram or 5–6 row comparison table (`1. Definition/Intro`, `2. Diagram/Architecture/Flowchart`, `3. Numbered Working / Steps / Characteristics`, `4. Formula + Tip` or `Advantages/Applications`).

### Writing Quality Checklist
- Short sentences (`<= 22 words`), active voice, bold only key technical terms.
- Numbered points & concise bullets (`•`) over dense 6-line paragraphs.
- **Numericals Rule (Space Saver)**: **Do NOT include multi-step worked numerical calculations or full register trace tables in Version 2.** Keep the core theory, write the **exact Formula(s)** clearly, and add a **2-line "Solving Tip"** telling the student how to plug in exam values.

## 4. Page Budget Target
- Aim for **20–25 pages total** (hard ceiling `<= 25 pages` enforced via `verify_pdf_gate.py --max-pages 25`, unless user specifies a different limit).
- Never shrink body font below `11 pt` or diagram labels below `11 pt` to save pages; tighten repetitive wording instead.
- Check narrow table columns (`>= 68–80 pt` for word cells) to prevent mid-word wrapping (`Present–Futur` / `e`).
