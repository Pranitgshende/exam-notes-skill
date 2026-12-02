# nigaronin — Dual-PDF Exam Analysis & Notes Skill

`nigaronin` is a cross-platform [Agent Skill](https://agentskills.io) that audits Previous Year Question Papers (PYQs) against an official target syllabus and builds **two synchronized, verified PDFs** across **Claude Code**, **OpenAI Codex**, **Google Antigravity**, **Cursor**, **Gemini CLI**, and **OpenCode**.

---

## Interactive Prompt Flow (Input Gate)

Every time `nigaronin` starts, it scans your workspace and **asks you first** for:
1. **Official Syllabus & PYQs**: Target syllabus PDF/text (primary authority) + old/new PYQs.
2. **Strict Marks Rubric**: Target marks per question (`6M`, `7M`, `8M`, etc.).
3. **Numericals Preference**: Include **step-by-step solved numericals** in both V1 & V2, or keep full step-by-step numericals in V1 only and **Formula + Solving Tip** in V2.
4. **Version 2 Format Choice**:
   - **Format A — A4 Portrait Exam-Ready Booklet**: Unit Name, Questions, B&W Diagrams (`11–12 pt`), and easy-to-write `11 pt` strict-marks answers (zero cover/index/priority clutter).
   - **Format B — A3 Landscape 5-Column Revision Sheet**: Ultra-dense 5 side-by-side question cards per A3 sheet (`Def`, numbered core rules/tables, formula/solved box, compact vector diagram, practical applications, advantages, disadvantages).
5. **Version 2 Page Limit**: Choose your max page budget for V2 (e.g., `20–25 pages` for Format A, `10 pages` for Format B, or `No Limit`). **Version 1 is NEVER compressed by V2's page limit.**
6. **Theme Selection (5 Contrast-Safe Presets)**:
   - `classic-bw` — Pure Academic Black & White (toner-free laser print default)
   - `academic-navy` — Deep Navy & Slate (`#1A365D` / `#2B6CB0`)
   - `solarized-paper` — Solarized Light Paper (warm `#FDF6E3` cream highlights, zero glare)
   - `nord-frost` — Nord Frost Minimal (`#2E3440` / `#5E81AC` Arctic calm)
   - `emerald-scholar` — Emerald Scholar (`#0B5334` forest green / `#EAF7F0` soft mint)

---

## Two PDF Deliverables

| Deliverable | Layout & Compression | Contents |
|---|---|---|
| **Version 1 (`<SUBJECT>_V1_Master_Revision_Guide.pdf`)** | **Uncompressed** A4 Portrait, **Strict Marks Format** | Cover page, **Dynamic Two-Pass Index** (auto exact page numbers), Syllabus Mapping & Removed Topics Audit, PYQ Priority Matrix, Complete Strict-Marks Answers + **Step-by-Step Solved Numericals**, Diagrams, Quick Revision Cheat Sheet. |
| **Version 2 (`<SUBJECT>_V2_Exam_Ready_Notes.pdf`)** | **User's Choice**: Format A (`A4`) **or** Format B (`A3 Landscape 5-Column`) + custom Page Limit | Pure focused study/exam booklet respecting your chosen page limit, theme, and numericals mode (Step-by-Step Numericals or Formula + Tip). |

---

## Setup & Installation (Select Apps + Auto-Install Prerequisites)

### Option 1: Interactive Installer (Installs Prerequisites + Lets You Pick Apps) — Recommended

Clone once and run `setup.py`. It **automatically checks & installs `reportlab` and `pypdf`** and lets you interactively choose which apps to install `nigaronin` into:

```bash
git clone https://github.com/Pranitgshende/exam-notes-skill.git
cd exam-notes-skill
python setup.py
```

Non-interactive flags also supported:
```bash
# Install prerequisites + install ONLY for Claude Code & Codex CLI:
python setup.py --apps claude,codex

# Install prerequisites + install for ALL detected apps:
python setup.py --all
```

Supported `--apps` keys: `antigravity` (`.agents`), `claude` (`.claude`), `codex` (`.codex`), `cursor` (`.cursor`), `gemini` (`.gemini`), `opencode` (`.config/opencode`).

---

### Option 2: One-Command `npx skills` (Select Apps via CLI)

`npx skills add` supports selecting exact apps interactively or with `-a`:

```bash
# Interactive app picker (prompts you to select Claude Code, Codex, Antigravity, Cursor, etc.):
npx skills add Pranitgshende/exam-notes-skill -g

# Or select specific apps directly:
npx skills add Pranitgshende/exam-notes-skill -g -a claude-code -a codex -a antigravity -y

# Or install for ALL supported apps:
npx skills add Pranitgshende/exam-notes-skill -g -a "*" -y
```

> **Windows PowerShell tip:** If PowerShell blocks `npx.ps1`, use `npx.cmd skills add ...` instead.
> **Prerequisites note for Option 2:** Because `npx skills` only installs markdown/script skill files without running package managers automatically, install the two Python libraries once with:
> ```bash
> pip install reportlab pypdf
> ```
> *(Or run `python <installed-skill-path>/scripts/install_deps.py` — the skill also checks and offers to install them on first run.)*

---

## How to Use

1. Open your project folder containing your **Syllabus PDF** and **PYQ PDFs/images**.
2. Start a **new chat** in your selected app (Claude Code, Codex, Antigravity, Cursor, etc.) and ask:
   - `"Use the nigaronin skill on this syllabus and PYQs"` *(or `/nigaronin` in supported CLIs)*
3. Answer the Step 0 prompts (Syllabus/PYQs, Marks rubric, Step-by-step Numericals Yes/No, V2 Format A vs Format B A3 5-Col, V2 Page Limit, and Theme `1–5`).
4. Get both verified PDFs directly in your workspace (temporary scripts remain isolated in `scratch/`).

---

## Repository Structure

```text
exam-notes-skill/
├── README.md
├── LICENSE
├── .gitignore
├── setup.py                              # Interactive app-picker + pip prerequisite installer
└── skills/
    └── nigaronin/
        ├── SKILL.md                      # Skill entry point & 6-question Input Gate
        ├── references/
        │   ├── themes.md                 # 5 contrast-safe theme palettes
        │   ├── version1-master-spec.md   # Uncompressed strict-marks Master Guide spec
        │   ├── version2-compact-spec.md  # Format A (A4) & Format B (A3 5-Column) specs
        │   └── diagram-standards.md      # Vector drawing sizing rules for A4 & A3
        └── scripts/
            ├── install_deps.py           # Cross-platform reportlab + pypdf checker/installer
            ├── pyq_scanner.py            # PYQ/syllabus text + scanned-OCR scanner
            ├── pdf_base.py               # Multi-theme ReportLab A4 & A3 5-Col engine
            └── verify_pdf_gate.py        # Automated QA & page-limit gate
```

---

## License

MIT License — see [LICENSE](LICENSE).
