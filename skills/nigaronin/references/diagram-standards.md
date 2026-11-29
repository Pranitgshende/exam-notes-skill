# Vector Diagram Standards — Reproducible B&W Exam Diagrams

All diagrams shared between Version 1 and Version 2 MUST use ReportLab `Drawing` primitives (`scripts/pdf_base.py`) so text stays sharp at any zoom and renders identically in print.

## 1. Non-Negotiable Rules
1. **Canvas Width**: `DIAG_W = 530 pt` (fits cleanly inside `535 pt` V2 and `539 pt` V1 content widths). Outer border `0.8 pt` black on white fill.
2. **Font Size Lock (`11–12 pt`)**: Every `String` node inside every `Drawing` MUST have `fontSize` between `11` and `12` (`add_diagram()` asserts this automatically at build time). Never use `8 pt` or `9 pt` labels inside diagrams.
3. **Strict Black & White**: White fill (`colors.white`), crisp black strokes (`0.8–1.1 pt`), solid black arrowheads (`diag_arrow`). Students should be able to redraw every diagram with a pen in 2 minutes.
4. **Zero Overlap / Clipping**:
   - Compute exact box width from the widest line (~`6.2 pt` per char at `11 pt` Arial + `16 pt` horizontal padding).
   - Keep vertical line gap at `13.5 pt` for multi-line boxes; give `2-line` boxes height `>= 36 pt` and `3-line` boxes height `>= 50 pt`.
   - Leave `>= 18 pt` vertical/horizontal clear corridor around every arrow label so arrows never cross text.
5. **Cross-Reference Consistency**:
   - In Version 1: pass `fig_prefix="Figure 5.7:"` and reference `"see Fig. 5.7"`.
   - In Version 2: pass `fig_prefix="Figure:"` and reference `"see Q5.7 diagram"` (matching the shared manifest/helper automatically).

## 2. Helper Primitives in `scripts/pdf_base.py`
Use `diag_canvas(h)`, `diag_box(d, x, y, w, h, lines, ...)`, `diag_diamond(...)`, `diag_lbl(...)`, and `diag_arrow(...)`, then embed via `add_diagram(story, fn, caption, styles, fig_prefix=...)`.
