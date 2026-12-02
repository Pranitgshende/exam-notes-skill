---
name: nigaronin
description: "Use when creating SPPU or university exam analysis and study PDFs from syllabus and PYQs. Audits PYQs against the official syllabus and builds two synchronized PDFs: V1 (uncompressed Master Guide in strict marks format with dynamic Index, priority matrix, solved numericals, and revision notes) and V2 (selectable A4 Booklet or A3 5-Column Revision Sheet with custom page limit, numericals toggle, and selectable readability theme)."
license: MIT
metadata:
  category: education
  triggers: nigaronin, sppu, pyq, syllabus, exam notes, revision pdf, question paper analysis
---

# nigaronin — Dual-PDF Exam Analysis & Notes Architect

Generate **two synchronized, verified PDF deliverables** from an official syllabus and Previous Year Question Papers (PYQs):
- **Version 1 (`<SUBJECT>_V1_Master_Revision_Guide.pdf`)**: Uncompressed Master Guide following **strict marks format** (Cover, Dynamic Two-Pass Index, Syllabus Mapping & Removed Topics Audit, Priority Matrix, Complete Answers + Step-by-Step Solved Numericals, Quick Revision Sheet). Never restricted by V2's page limit.
- **Version 2 (`<SUBJECT>_V2_Exam_Ready_Notes.pdf`)**: Compact printable notes in user's chosen format (**Format A: A4 Exam-Ready Q&A Booklet** OR **Format B: A3 Landscape 5-Column Revision Sheet**), respecting user's page limit, numericals choice, and theme.

---

## Step 0: Mandatory Input Gate (Always Ask First)

1. Scan the workspace to detect existing syllabus/PYQ files:
   ```bash
   python "<SKILL_DIR>/scripts/pyq_scanner.py" "<WORKSPACE_DIR>"
   ```
2. **Pause and ask the user** for any missing inputs and all customization choices before drafting content:
   1. **Official Target Syllabus & PYQs**: Target syllabus PDF/text (primary authority) and old/new PYQs (or confirm if new-pattern PYQs are unavailable).
   2. **Strict Marks Format**: Target mark weight per question (e.g., `6 Marks`, `7 Marks`, `8 Marks`).
   3. **Numericals Preference**:
      - Include **step-by-step solved numericals** in **both V1 and V2**, OR
      - Keep **step-by-step solved numericals in V1 only**, and show **Theory + Formula + Solving Tip only** in V2?
   4. **Version 2 Format Choice**:
      - **Format A — A4 Portrait Exam-Ready Booklet**: Unit Name -> Question -> Diagram (`11–12 pt`) -> Easy-to-Write `11 pt` Strict-Marks Answer (no cover/index/priority clutter).
      - **Format B — A3 Landscape 5-Column Revision Sheet**: 5 side-by-side question cards per sheet (`Def`, `Core Working/Tables`, `Formula/Solved Box`, `Compact Vector Diagram`, `Practical Applications`, `Advantages`, `Disadvantages`).
   5. **Version 2 Page Limit**: Exact max page budget for V2 (e.g., `20–25 pages` for Format A, `10 pages` for Format B, or `No Limit`). *(Clarify to user that V1 is never compressed by V2's page limit).*
   6. **Theme Selection** (present all 5 options from `references/themes.md`):
      1) `classic-bw` — Pure Academic Black & White (toner-free print default for V2)
      2) `academic-navy` — Academic Navy & Slate (default for V1 Master Guide)
      3) `solarized-paper` — Solarized Light Paper (warm cream low-glare reading)
      4) `nord-frost` — Nord Frost Minimal (calm Arctic slate/blue)
      5) `emerald-scholar` — Emerald Scholar (forest green & soft mint)

Never guess syllabus units, marks rubrics, themes, or unseen PYQ papers.

---

## Step 1: Audit Inputs & Prerequisites (Zero Hallucination)

1. Check Python prerequisites (`reportlab`, `pypdf`):
   ```bash
   python "<SKILL_DIR>/scripts/install_deps.py" --check
   ```
   If missing, ask confirmation and run `python "<SKILL_DIR>/scripts/install_deps.py"` (or `pip install reportlab pypdf`).
2. Extract & inspect inputs:
   - `TEXT_READY` PDFs: `python "<SKILL_DIR>/scripts/pyq_scanner.py" --dump "<FILE>"`.
   - `NEEDS_VISUAL_OCR` (scanned PDFs or images): inspect page-by-page using your file/image reading tool (e.g., `Read`, `read_file`, or `view_image`).
3. Classify every topic against the **Official Target Syllabus** into **Retained**, **Modified**, **Newly Added**, and **Removed**. Build `FORBIDDEN_TERMS` from Removed topics so they never appear in V2 or predicted questions.
4. Never fabricate paper counts, historical frequencies, or unseen statistics.

---

## Step 2: Load Exact Format & Theme Specs

Read the matching references inside this skill folder before coding:
- V1 rules -> `references/version1-master-spec.md`
- V2 rules (Format A & Format B) -> `references/version2-compact-spec.md`
- Diagrams -> `references/diagram-standards.md`
- Theme palettes -> `references/themes.md`

---

## Step 3: Build Both Versions from One Shared Source

Keep all intermediate Python scripts and build files inside `scratch/`, leaving **only the final PDFs** in the user's output folder.

1. Import shared themes, typography, dynamic TOC, A3 5-col grid, and diagram primitives from `scripts/pdf_base.py`.
2. Define one shared **Question Bank + Vector Diagrams Module** (`diagrams.py`) so Question IDs and syllabus coverage stay synchronized across V1 and V2.
3. Build **Version 1** with `MasterDocTemplate.multiBuild(..., canvasmaker=MasterCanvas)` (uncompressed, strict marks rubric, step-by-step solved numericals, dynamic Index, Quick Revision).
4. Build **Version 2**:
   - **Format A**: `SimpleDocTemplate(..., canvasmaker=CompactCanvas)` with `get_compact_styles(theme)` and `add_diagram(..., min_fs=11, max_fs=12)`.
   - **Format B**: `SimpleDocTemplate(..., pagesize=landscape(A3), canvasmaker=A3SheetCanvas)` with `get_a3_sheet_styles(theme)`, `add_a3_5col_sheet(...)`, and `add_diagram(..., min_fs=7.5, max_fs=12)`.

---

## Step 4: Mandatory Verification & Visual QA Loop

Run `scripts/verify_pdf_gate.py` on **every** generated PDF after the final edit:

```bash
# Version 1 (uncompressed strict marks check)
python "<SKILL_DIR>/scripts/verify_pdf_gate.py" "<V1_PDF>" --mode v1 \
  --expected-q "Q1.1,Q1.2,..." --forbidden "REMOVED_TERMS" --ignore-removed-audit

# Version 2 (Format A 'a4' or Format B 'a3_5col' with user's exact --max-pages)
python "<SKILL_DIR>/scripts/verify_pdf_gate.py" "<V2_PDF>" --mode v2 --v2-format a4 --max-pages 25 \
  --expected-q "Q1.1,Q1.2,..." --forbidden "REMOVED_TERMS"
```

After CLI checks pass:
1. Visually inspect both rendered PDFs with your file/PDF viewer tool (`Read` / `read_file`) to catch overlapping labels, mid-word table wraps, clipped A3 cards, or orphan headings.
2. Fix -> Rebuild -> Re-verify until both PDFs pass cleanly.
