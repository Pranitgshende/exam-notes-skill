---
name: nigaronin
description: "Use when creating SPPU or university exam analysis and study PDFs from syllabus and PYQs. Audits PYQs against the official syllabus and builds two synchronized PDFs: V1 (Master Guide with dynamic Index, priority matrix, solved numericals, and revision notes) and V2 (compact printable B&W Q&A booklet in simple strict-marks format with 11-12pt diagrams). Always asks for syllabus and PYQs first; isolates removed topics strictly."
license: MIT
metadata:
  category: education
  triggers: nigaronin, sppu, pyq, syllabus, exam notes, revision pdf, question paper analysis
---

# nigaronin — Dual-PDF Exam Analysis & Notes Architect

Generate **two synchronized, verified PDF deliverables** from an official syllabus and Previous Year Question Papers (PYQs):
- **Version 1 (`<SUBJECT>_V1_Master_Revision_Guide.pdf`)**: Cover, Dynamic Index (auto page numbers), PYQ Priority Analysis, Syllabus Mapping & Removed Topics Audit, Rich Solved Answers, and Quick Revision Notes.
- **Version 2 (`<SUBJECT>_V2_Exam_Ready_Notes.pdf`)**: Clean printable B&W Q&A booklet containing **ONLY** Unit Name, Questions, B&W Diagrams (`11–12 pt` labels), and easy-to-write strict-marks answers (`11 pt` body, formula + tip for numericals, target `20–25 pages`).

---

## Step 0: Mandatory Input Gate (Ask Before Acting)

1. Scan the workspace to see if syllabus or PYQ files are already present using relative skill tool `scripts/pyq_scanner.py`:
   ```bash
   python "<SKILL_DIR>/scripts/pyq_scanner.py" "<WORKSPACE_DIR>"
   ```
2. **Stop and ask the user** if Syllabus or PYQs are missing, or to confirm key exam settings before building:
   - **Official Target Syllabus** (PDF/text — treated as **primary authority** over older PYQ patterns).
   - **Previous Year Question Papers (PYQs)** (old-pattern and/or new-pattern PDFs/images, or confirmation if new-pattern PYQs are unavailable).
   - **Exam & Output Confirmation**:
     - Subquestion mark scheme (`6M`, `7M`, `8M`, or mixed) for strict-marks answers.
     - Generate **both Version 1 & Version 2** (default) or only one.
     - Version 2 page budget (default `<= 25 pages`).

Never guess syllabus units, mark schemes, or unseen PYQ papers.

---

## Step 1: Audit Inputs (Zero Hallucination)

1. Inspect `pyq_scanner.py` output:
   - For `TEXT_READY` PDFs: extract exact text using `pyq_scanner.py --dump <file>`.
   - For `NEEDS_VISUAL_OCR` (scanned PDFs or `.jpg`/`.png` question papers): inspect visually page-by-page using your file/image reading tool (e.g., `Read`, `read_file`, or `view_image`).
2. Verify dependencies before building:
   ```bash
   python -c "import reportlab, pypdf; print('DEPS_OK')"
   ```
   If missing, ask the user before installing `reportlab` / `pypdf`.
3. Map every PYQ question to the **Official Target Syllabus** and classify topics into:
   - **Retained** | **Modified** | **Newly Added** | **Removed**
4. Record a strict `FORBIDDEN_TERMS` list of all **Removed** topics/chips/protocols (e.g., older microprocessors or dropped units). Never include removed topics in predicted questions or Version 2 notes.
5. Never fabricate historical appearances, paper counts, or probabilities. If an entire unit is new with zero PYQs in old papers, state `0 historical appearances (new in target syllabus)` honestly.

---

## Step 2: Load Output Specifications

Before writing any generator scripts, read the exact specs inside this skill folder:
- For Version 1 layout, Dynamic TOC, & Quick Revision appendix -> read `references/version1-master-spec.md`.
- For Version 2 B&W rules, `11 pt` typography, easy-language rubric, & Formula+Tip rule -> read `references/version2-compact-spec.md`.
- For shared B&W vector diagrams & `11–12 pt` label enforcement -> read `references/diagram-standards.md`.

---

## Step 3: Build Both Versions from One Shared Source

Keep all intermediate Python scripts, `.json` manifests, and temp files inside a scratch/build directory (`scratch/`), leaving **only the two final PDFs** in the user's output folder.

1. Import shared styles, canvas, tables, two-pass TOC, and diagram helpers from `scripts/pdf_base.py`.
2. Define one shared **Question Bank + Vector Diagram Module** (`diagrams.py`) so Question IDs (`Q1.1`..`Q5.N`), titles, syllabus boundaries, and diagrams match identically across both PDFs.
   - Maintain consistent cross-references: use `"see Fig. X.Y"` in V1 vs `"see Q<unit>.<num> diagram"` in V2.
3. Render **Version 1** with `MasterDocTemplate.multiBuild(..., canvasmaker=MasterCanvas)` so Index page numbers auto-resolve accurately in two passes.
4. Render **Version 2** with `SimpleDocTemplate(..., canvasmaker=CompactCanvas)` using `get_compact_styles()`, `add_compact_unit_header()`, `add_compact_question_header()`, and `make_bw_table()`.

---

## Step 4: Mandatory Verification & Visual QA Loop

Run `scripts/verify_pdf_gate.py` on **every** generated PDF after the final edit:

```bash
# Verify Version 1 (ignores explicit Removed Topics audit table while checking Q-bank & revision)
python "<SKILL_DIR>/scripts/verify_pdf_gate.py" "<V1_PDF>" --mode v1 \
  --expected-q "Q1.1,Q1.2,..." --forbidden "REMOVED_TERM_1,REMOVED_TERM_2" --ignore-removed-audit

# Verify Version 2 (strict page ceiling, zero clutter, zero removed terms)
python "<SKILL_DIR>/scripts/verify_pdf_gate.py" "<V2_PDF>" --mode v2 --max-pages 25 \
  --expected-q "Q1.1,Q1.2,..." --forbidden "REMOVED_TERM_1,REMOVED_TERM_2"
```

After CLI checks pass:
1. Open or inspect both PDFs visually using your file/PDF viewer tool (e.g., `Read`, `read_file`, or rendered page images) to catch overlapping diagram text, mid-word table wraps, orphan headings, or clipped tables.
2. **Failure recovery**:
   - If V2 exceeds `max-pages`: tighten repetitive wording and remove long numerical step traces (keep Formula + 2-line Tip), **never** shrink body text below `11 pt` or diagrams below `11 pt`.
   - If `verify_pdf_gate.py` flags `&amp;`/`&lt;` or missing glyphs (`■`): pass raw strings through `safe_xml()` / `p()` and replace emoji bullets with `\u2022`.
   - Fix -> Rebuild -> Re-verify until both PDFs pass cleanly.
