# Theme Options for Version 1 & Version 2 PDFs

Present these **5 contrast-safe, print-tested themes** during Step 0 and apply the chosen key in `scripts/pdf_base.py` (`get_master_styles(theme)`, `get_compact_styles(theme)`, `get_a3_sheet_styles(theme)`, and `Canvas.theme_name`):

| # | Theme Key | Name | Palette & Look | Best For |
|---|---|---|---|---|
| 1 | `classic-bw` | **Classic Pure Black & White** | Pure black (`#000000`) on white (`#FFFFFF`), zero shaded tints | Laser printing, handwriting exam copies, V2 Format A default |
| 2 | `academic-navy` | **Academic Navy & Slate** | Deep Navy (`#1A365D`), Steel Blue (`#2B6CB0`), soft ice-slate tints (`#F1F5F9`) | Structured textbooks, V1 Master Guide default |
| 3 | `solarized-paper` | **Solarized Light Paper** | Deep Cyan-Slate (`#073642`), Cerulean (`#268BD2`), warm cream highlights (`#FDF6E3`) | Long tablet/laptop study sessions with zero white glare |
| 4 | `nord-frost` | **Nord Frost Minimal** | Polar Slate (`#2E3440`), Frost Blue (`#5E81AC`), icy gray callouts (`#ECEFF4`) | Calm modern technical manuals and screen reading |
| 5 | `emerald-scholar` | **Emerald Scholar** | Forest Emerald (`#0B5334` / `#0E6B43`), Soft Mint boxes (`#EAF7F0`), Charcoal text (`#1F2937`) | High-contrast engineering revision sheets |

## Rules
- All 5 themes preserve WCAG `>= 4.5:1` text contrast and avoid dark-mode toner-draining backgrounds.
- Users can pick **different themes for V1 and V2** (e.g., `academic-navy` for V1, `classic-bw` for printable V2) or the **same theme** for both.
