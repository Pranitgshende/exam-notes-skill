# Vector Diagram Standards — Reproducible Exam Diagrams

All diagrams across Version 1 and Version 2 MUST use ReportLab `Drawing` primitives (`scripts/pdf_base.py`) so text stays sharp at any zoom and renders cleanly in print.

## 1. Layout-Specific Sizing Rules
- **A4 Portrait (Version 1 & Version 2 Format A)**:
  - Canvas Width: `DIAG_W = 530 pt`.
  - Label Font Lock: **`11–12 pt`** (`min_fs=11.0, max_fs=12.0`, enforced automatically by `add_diagram()`). Never use `8–9 pt` labels in A4 mode.
  - Cross-References: Use `"Figure X.Y: <Title>"` (`"see Fig. 5.7"`) in V1 and `"Figure: <Title>"` (`"see Q5.7 diagram"`) in V2 Format A.
- **A3 Landscape 5-Column (Version 2 Format B)**:
  - Column Diagram Width: `DIAG_A3_W = 216 pt` (fits inside `~221 pt` inner column width).
  - Label Font Lock: **`7.5–12 pt`** (`min_fs=7.5, max_fs=12.0`) with proportional compact box widths and `>= 10 pt` line gaps.
  - Captions: `"Fig <N>: <Title>"`.

## 2. Geometry & Theme Safety
- Zero overlap or clipping: calculate box widths from widest text line (`~6.2 pt/char` at `11 pt`, `~4.4 pt/char` at `8 pt`) + horizontal padding.
- Respect the active theme (`classic-bw` = pure `#000000` strokes on white; themed variants keep high-contrast black text on white/subtle box fills).
- Helper primitives in `scripts/pdf_base.py`: `diag_canvas`, `diag_box`, `diag_diamond`, `diag_lbl`, `diag_arrow`, and `add_diagram`.
