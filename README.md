# nigaronin — Dual-PDF Exam Analysis & Notes Skill

`nigaronin` is an open-standard [Agent Skill](https://agentskills.io) that audits Previous Year Question Papers (PYQs) against an official target syllabus and generates **two synchronized, verified PDF study guides** — built to work seamlessly across **Claude Code**, **OpenAI Codex**, **Google Antigravity**, **Cursor**, **Gemini CLI**, and **OpenCode**.

---

## Two PDF Outputs From One Source

| Deliverable | File Pattern | What It Includes | Best Used For |
|---|---|---|---|
| **Version 1: Master Guide** | `<SUBJECT>_V1_Master_Revision_Guide.pdf` | Cover page, **Dynamic Two-Pass Index** (exact page numbers), **Syllabus Mapping & Removed Topics Audit**, PYQ Priority Matrix (`[VERY HIGH]` / `[HIGH]` / `[MODERATE]` / `[LOW]`), detailed answers with **step-by-step solved numericals**, diagrams, and a **Quick Revision Cheat Sheet** at the end. | Planning study order, checking weightage/trends, understanding solved numericals, last-minute formula revision. |
| **Version 2: Exam-Ready Booklet** | `<SUBJECT>_V2_Exam_Ready_Notes.pdf` | **ONLY**: Unit Name, Question, crisp **Black-and-White Vector Diagram (`11–12 pt` labels)**, and **easy-to-write strict-marks answer** (`11 pt` body). No cover, no index, no priority clutter, no long numerical traces (keeps **Formula + 2-line Solving Tip**), compact `20–25 page` printable target. | Memorizing, rapid revision, and printing neat exam-ready 6/7/8-mark answers. |

---

## Key Features & Safety Gates

- **Mandatory Input Gate**: Always checks your folder first and **asks you for your Official Syllabus, PYQs (old + new patterns), and strict mark scheme** before generating anything.
- **Zero-Hallucination Audit (`pyq_scanner.py`)**: Scans PDFs for extracted text density and automatically flags scanned image-only PDFs or JPGs for visual inspection — never invents unseen PYQ frequencies.
- **Removed-Topic Isolation**: Extracts deprecated/removed topics into a `FORBIDDEN` blocklist so legacy syllabus content never leaks into predicted questions or Version 2 notes.
- **Universal Unicode PDF Engine (`pdf_base.py`)**: Supports TrueType fonts across **Windows** (`Arial` / `Segoe UI`), **macOS** (`Arial`), and **Linux** (`DejaVuSans` / `LiberationSans`), dynamic two-pass `TableOfContents`, automatic XML escaping, and automated `11–12 pt` diagram font assertions.
- **Pre-Delivery QA Gate (`verify_pdf_gate.py`)**: Validates page budget limits, question ID completeness, zero leaked XML entities or glyph boxes, zero removed-topic leakage, and V2 anti-clutter compliance.

---

## Prerequisites

1. **Python 3.9+** with `reportlab` and `pypdf`:
   ```bash
   pip install reportlab pypdf
   ```
2. *(Optional, for one-command installation)* **Node.js 18+** (`npx`).

---

## Setup & Installation (All Apps)

### Option A: One-Command Universal Install (Recommended)

After publishing to GitHub, run in your terminal (`Command Prompt`, `Git Bash`, macOS/Linux Terminal; on Windows PowerShell use `npx.cmd`):

```bash
# Install globally across ALL detected agents (Claude Code, Codex, Antigravity, Cursor, etc.)
npx skills add <YOUR_GITHUB_USERNAME>/nigaronin -g -a "*" -y
```

Or install only for specific apps:

```bash
npx skills add <YOUR_GITHUB_USERNAME>/nigaronin -g -a claude-code -a codex -a antigravity -y
```

> **Windows PowerShell note:** If PowerShell blocks `npx.ps1` due to script execution policy, run `npx.cmd skills add <YOUR_GITHUB_USERNAME>/nigaronin -g -a "*" -y` instead.

### Option B: Manual Git Clone / Copy (Per App)

Clone this repository, then copy (or symlink) the **`skills/nigaronin`** folder (not the whole repo root) into the target app's skills directory so `SKILL.md` sits directly inside `<skills-dir>/nigaronin/SKILL.md`:

```bash
git clone https://github.com/<YOUR_GITHUB_USERNAME>/nigaronin.git
```

| App | Global Skills Path (macOS / Linux) | Global Skills Path (Windows) |
|---|---|---|
| **Antigravity / Codex / Universal** | `~/.agents/skills/nigaronin/` | `%USERPROFILE%\.agents\skills\nigaronin\` |
| **Claude Code** | `~/.claude/skills/nigaronin/` | `%USERPROFILE%\.claude\skills\nigaronin\` |
| **Codex CLI** | `~/.codex/skills/nigaronin/` | `%USERPROFILE%\.codex\skills\nigaronin\` |
| **Cursor** | `~/.cursor/skills/nigaronin/` | `%USERPROFILE%\.cursor\skills\nigaronin\` |

**Quick copy example (PowerShell):**
```powershell
# Antigravity / Universal
Copy-Item -Recurse .\nigaronin\skills\nigaronin "$env:USERPROFILE\.agents\skills\"
# Claude Code
Copy-Item -Recurse .\nigaronin\skills\nigaronin "$env:USERPROFILE\.claude\skills\"
# Codex
Copy-Item -Recurse .\nigaronin\skills\nigaronin "$env:USERPROFILE\.codex\skills\"
```

**Verify directory structure:** `SKILL.md` must live at `...\skills\nigaronin\SKILL.md` (avoid double nesting like `nigaronin\nigaronin\SKILL.md`). Restart or open a new session in your AI app so the newly installed skill is loaded.

---

## How to Use

1. Create or open a folder containing your subject's **Official Syllabus PDF** and **PYQ PDFs/images**.
2. Start a **new chat** in Antigravity, Claude Code, Codex, or Cursor and run one of these prompts:

- **Natural prompt (all apps):**
  > `"Use the nigaronin skill on this syllabus and PYQs to generate both PDF versions."`
- **Slash invocation (Claude Code / supported CLIs):**
  > `"/nigaronin create exam analysis and study notes for Computer Networks"`
- **Without attaching files upfront:**
  > `"Use nigaronin to prepare my SPPU exam PDFs"` *(the skill's Input Gate will ask you to upload or point to your syllabus, PYQs, and marks format).*

3. Answer the quick Input Gate prompts (e.g., `7 Marks`, `Generate both V1 & V2`, `V2 max 25 pages`).
4. Retrieve your two verified PDFs directly in your project folder (intermediate scripts remain isolated in `scratch/`).

---

## Repository Structure

```text
nigaronin/
├── README.md
├── LICENSE
├── .gitignore
└── skills/
    └── nigaronin/
        ├── SKILL.md
        ├── references/
        │   ├── diagram-standards.md
        │   ├── version1-master-spec.md
        │   └── version2-compact-spec.md
        └── scripts/
            ├── pdf_base.py
            ├── pyq_scanner.py
            └── verify_pdf_gate.py
```

---

## License

MIT License — see [LICENSE](LICENSE).
