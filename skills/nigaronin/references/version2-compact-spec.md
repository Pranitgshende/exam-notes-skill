# Version 2 Specification — Compact Exam-Ready Notes (Format A & Format B)

Output filename pattern: `<SUBJECT>_V2_Exam_Ready_Notes.pdf`

Version 2 supports **two selectable layouts**. Ask the user in Step 0 which format, page limit, numerical mode, and theme they want.

---

## Format A: A4 Portrait Compact Exam-Ready Booklet (Classic Easy-to-Write Format)

### Inclusion vs Exclusion Rules
| MUST INCLUDE (Only These) | MUST EXCLUDE (Zero Exceptions) |
|---|---|
| Unit Name (`add_compact_unit_header`) | Cover page & course intro blurbs |
| Question ID & Text (`add_compact_question_header`) | Index / Table of Contents |
| Crisp Vector Diagrams (`11–12 pt` labels) | Priority, Probability %, PYQ counts, or marks badges |
| Easy-to-Write Strict-Marks Answers (`11 pt` body) | Syllabus scope blurbs, top running headers, Quick Revision appendix |

### Typography & Page Budget (Format A)
- **Page Setup**: A4 Portrait, `30 pt` margins, `CompactCanvas` minimal `Page X of Y` footer only, chosen theme (`classic-bw` default).
- **Fonts**: Unit Heading `14 pt` Bold | Question `12 pt` Bold | Subheading `11 pt` Bold | Body & Bullets **`11 pt`** (`13.5 pt` leading) | Tables `10.5 pt` | Diagram Labels `11–12 pt` (`Figure: <Title>`, no fig numbers).
- **Numerical Handling**:
  - If user opted **YES for numericals**: include clear step-by-step solved numerical examples right after the formula/theory (respecting page budget if set).
  - If user opted **Formula + Tip only**: skip multi-step calculation traces; provide theory + **exact Formula(s)** + a **2-line Solving Tip**.
- **Page Limit**: Enforce exact `--max-pages <N>` chosen by user (e.g., `25` pages; `0` if "No Limit"). Never drop body/diagram text below `11 pt` — tighten repetitive phrasing if over limit.

---

## Format B: A3 Landscape 5-Column Revision Sheet (Ultra-Dense One-Glance Cards)

Matches the **5-Column Landscape Revision Sheet** layout (e.g., 2 sheets per unit = ~10 A3 pages):

### Page & Grid Geometry
- **Page Setup**: **A3 Landscape (`1190.55 x 841.89 pt`)** via `A3SheetCanvas` + `get_a3_sheet_styles(theme)` + `add_a3_5col_sheet(...)`.
- **Top Banner**: `UNIT <N>: <UNIT TITLE> (<COURSE> — Sheet <K>: Q<start> to Q<end>)` left, `Format: A3 Landscape | 5-Column Revision Sheet` right.
- **5 Equal Columns (`~230.9 pt` each, `~216 pt` inner width)** separated by thin vertical divider rules. Each column holds **1 complete question card** without snaking across columns.

### Structured Card Anatomy (Per Column)
1. **Header**: `Qn. Short Question Title.` (`9.5 pt` bold) + `[Exam Ref, Marks | PYQ×Count]` (`7.8 pt` bold, optional if user wants minimal tags).
2. **`Def:`** Concise 1–2 line definition (`7.6 pt` body).
3. **Core Mechanism / Rules**: 3–5 numbered short items (`1) ... 2) ...`).
4. **Compact Table &/or Formula/Solved-Example Highlight Box** (`make_a3_highlight_box`, `make_a3_table` at `7.0–7.5 pt`). Include step-by-step worked numerical mini-examples inside highlight boxes when user requested numericals!
5. **Embedded Vector Diagram** (`DIAG_A3_W = 216 pt`, labels `7.5–9.5 pt` using `add_diagram(..., min_fs=7.5, max_fs=12.0)`).
6. **Practical Takeaways** (compact bullet summary): **`Practical Applications`**, **`Advantages`**, **`Disadvantages`**.

### Overflow Gate (Format B)
- `add_a3_5col_sheet()` automatically wraps the 5-column table and raises an error if column height exceeds `A3_BODY_H` (`~777.9 pt`), preventing clipped bottom text.
