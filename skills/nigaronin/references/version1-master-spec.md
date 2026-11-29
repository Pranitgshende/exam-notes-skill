# Version 1 Specification — Complete Master Study, Priority & Revision PDF

Output filename pattern: `<SUBJECT>_V1_Master_Revision_Guide.pdf`

## 1. Purpose & Audience
Complete all-in-one study, exam-strategy, and revision PDF. Uses `MasterDocTemplate` (`doc.multiBuild(story, canvasmaker=MasterCanvas)`) and `get_master_styles()` from `scripts/pdf_base.py`.

## 2. Required Sections (In Order)
1. **Cover & Pattern Authority Summary** (Page 1, no header/footer via `MasterCanvas`):
   - University, Program, Course Code, Exam Pattern (e.g., 2024 NEP-2020: CCE + ESE).
   - Exam scheme comparison table (Old Pattern vs Target Pattern, unit weights, marks per question).
   - Explicit PYQ dataset summary & limitations (never invent unseen papers/frequencies).
2. **Dynamic Index / Table of Contents**:
   - Heading: `INDEX / TABLE OF CONTENTS`
   - Generated automatically via `build_toc_flowable(styles)` + `multiBuild` using `_toc_level = 0` (Units) and `_toc_level = 1` (Questions with `[PRIORITY - PROB%]`).
   - Optionally accompany with a **Master Priority Matrix Table** summarizing all units, PYQ hit counts, and marks weights.
3. **Syllabus Mapping & Historical Trend Analysis**:
   - Classify topics into: **Retained**, **Modified**, **Newly Added**, **Removed** (isolated in a clear *Removed Topics — Excluded from Question Bank* table).
   - Summarize repeated numericals, recurring instruction sets, important diagrams, and topic-level frequency counts observed strictly from the scanned PYQs.
4. **Unit-Wise Comprehensive Question Bank & Model Answers**:
   - Use `add_master_unit_header(story, unit_title, toc_key, styles, syllabus_note)` and `add_master_question_header(...)` (shows Priority badge via `prio_badge()`, Probability %, Marks Format, PYQ trend reference).
   - Sort questions within each unit by Priority (`VERY HIGH` -> `HIGH` -> `MODERATE` -> `LOW`).
   - Answer depth: Full exam-ready model answers matching marks rubric + **step-by-step solved numerical walkthroughs**, assembly snippets, comparison tables, B&W vector diagrams (`Figure X.Y: ...`), memory tips, and conclusions.
5. **Quick Revision & Last-Minute Cheat Sheet (End Appendix)**:
   - Master Formula Sheet across all units.
   - Algorithm / Protocol / Component Master Comparison Table.
   - Important Pin/Register/Diagram quick recap & 1-line definitions.
   - Exam-Day Strategy (time allocation per question, diagram checklist, common traps to avoid).

## 3. Typography & Visual Discipline
- **Canvas & Palette**: Clean white pages, navy (`#1A365D`) headers/table banners, subtle zebra rows, print-safe text priority tags (`\u2022 VERY HIGH` — **never emojis**).
- **Fonts**: TrueType `Arial` / `Segoe UI` via `pdf_base.py` so arrows (`→`), math (`≈`, `≤`, `≥`, `×`), and symbols render cleanly.
- **No Unescaped XML**: Always pass text through `p(...)` or `make_styled_table(...)`.
