# Version 1 Specification — Complete Master Study, Priority & Revision PDF

Output filename pattern: `<SUBJECT>_V1_Master_Revision_Guide.pdf`

## 1. Non-Negotiable Principle: Uncompressed Strict-Marks Completeness
- **NO Page Limit Compression:** Version 1 MUST NEVER be compressed, summarized, or trimmed to satisfy Version 2's page budget (`verify_pdf_gate.py` ignores `--max-pages` for V1).
- **Strict Marks Format:** Every answer MUST match the exact university mark rubric (e.g., 6M, 7M, or 8M breakdown: Definition -> Core Concept/Architecture -> Step-by-Step Working -> Diagram/Table -> Advantages/Disadvantages/Applications -> Conclusion).
- **Step-by-Step Solved Numericals:** Whenever a topic involves calculations, conversions, timing, or algorithms (or whenever the user requests numericals), include complete worked numerical examples showing given data, formula, substitution steps, and verified final answer.

## 2. Required Sections (In Order)
1. **Cover & Pattern Authority Summary** (Page 1, no header/footer via `MasterCanvas`):
   - University, Program, Course Code, Exam Pattern (e.g., 2024 NEP-2020: CCE + ESE).
   - Exam scheme comparison table (Old Pattern vs Target Pattern, unit weights, marks per question).
   - Explicit PYQ dataset summary & limitations (never invent unseen papers/frequencies).
2. **Dynamic Index / Table of Contents**:
   - Heading: `INDEX / TABLE OF CONTENTS`
   - Generated automatically via `build_toc_flowable(styles)` + `multiBuild` using `_toc_level = 0` (Units) and `_toc_level = 1` (Questions with `[PRIORITY - PROB%]`).
   - Optionally accompany with a **Master Priority Matrix Table** summarizing unit weights and PYQ hit counts.
3. **Syllabus Mapping & Historical Trend Analysis**:
   - Classify topics into: **Retained**, **Modified**, **Newly Added**, **Removed** (isolated in a clear *Removed Topics — Excluded from Question Bank* table).
4. **Unit-Wise Comprehensive Question Bank & Model Answers**:
   - Use `add_master_unit_header(...)` and `add_master_question_header(...)` (Priority badge via `prio_badge()`, Probability %, Marks Format, PYQ trend reference).
   - Sort questions within each unit by Priority (`VERY HIGH` -> `HIGH` -> `MODERATE` -> `LOW`).
   - Include full model answers + step-by-step solved numericals + crisp vector diagrams (`Figure X.Y: ...`) + comparison tables + memory tips.
5. **Quick Revision & Last-Minute Cheat Sheet (End Appendix)**:
   - Master Formula Sheet across all units, Master Comparison Table, Pin/Diagram Cheat Sheet, and Exam-Day Strategy.

## 3. Styling & Theme Support
- Pass the user's selected theme (`classic-bw`, `academic-navy`, `solarized-paper`, `nord-frost`, or `emerald-scholar`) to `get_master_styles(theme)` and set `MasterCanvas.theme_name = theme`.
- Print-safe text priority tags (`\u2022 VERY HIGH`, never emojis) and TrueType Unicode fonts (`Arial`/`Segoe UI`/`DejaVuSans`) via `pdf_base.py`.
