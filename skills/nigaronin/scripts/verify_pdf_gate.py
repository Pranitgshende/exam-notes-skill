#!/usr/bin/env python3
"""
verify_pdf_gate.py - Automated QA gate for Version 1 (Master) & Version 2 (Compact) PDFs.

Usage:
  python verify_pdf_gate.py output_v2.pdf --mode v2 --max-pages 25 \
      --expected-q "Q1.1,Q1.2,Q2.1" --forbidden "8085,8051,Virtual 8086"

  python verify_pdf_gate.py output_v1.pdf --mode v1 \
      --expected-q "Q1.1,Q1.2,Q2.1" --forbidden "8085,8051" --ignore-removed-audit
"""

import argparse
import re
import sys

try:
    import pypdf
except ImportError:
    print("ERROR: 'pypdf' is required. Install with: pip install pypdf", file=sys.stderr)
    sys.exit(2)


XML_LEAKS = ["&amp;", "&lt;", "&gt;", "&quot;", "&apos;"]
V2_FORBIDDEN_CLUTTER = [
    "TABLE OF CONTENTS",
    "Probability:",
    "[VERY HIGH]",
    "[HIGH]",
    "QUICK REVISION SECTION",
]


def main():
    parser = argparse.ArgumentParser(description="Validate generated SPPU exam PDFs before delivery.")
    parser.add_argument("pdf_path", help="Path to generated PDF file")
    parser.add_argument("--mode", choices=["v1", "v2"], required=True, help="v1=Master Guide, v2=Compact Exam Notes")
    parser.add_argument("--max-pages", type=int, default=0, help="Maximum allowed pages (e.g., 25 for v2)")
    parser.add_argument("--min-pages", type=int, default=1, help="Minimum expected pages")
    parser.add_argument("--expected-q", default="", help="Comma-separated question IDs (e.g., Q1.1,Q1.2)")
    parser.add_argument("--forbidden", default="", help="Comma-separated removed/out-of-syllabus terms")
    parser.add_argument(
        "--ignore-removed-audit",
        action="store_true",
        help="For V1: exclude explicit 'Removed Topics' section pages from --forbidden checks",
    )
    args = parser.parse_args()

    reader = pypdf.PdfReader(args.pdf_path)
    num_pages = len(reader.pages)
    failures = []
    warnings = []

    if num_pages < args.min_pages:
        failures.append(f"Page count {num_pages} < min-pages {args.min_pages}")
    if args.max_pages > 0 and num_pages > args.max_pages:
        failures.append(f"Page count {num_pages} exceeds max-pages {args.max_pages}")

    page_texts = [(p.extract_text() or "") for p in reader.pages]
    full_text = "\n".join(page_texts)

    # 1. Question ID completeness
    expected_qs = [q.strip() for q in args.expected_q.split(",") if q.strip()]
    missing_qs = [q for q in expected_qs if not re.search(rf"\b{re.escape(q)}\b", full_text)]
    if missing_qs:
        failures.append(f"Missing expected Question IDs: {missing_qs}")

    # 2. Unescaped XML entities or replacement box characters
    for leak in XML_LEAKS:
        if leak in full_text:
            failures.append(f"Unescaped XML entity found in rendered text: {leak}")
    if "\ufffd" in full_text:
        failures.append("Unicode replacement glyph (U+FFFD) found in text — font missing glyph")

    # 3. Forbidden out-of-syllabus / removed terms
    forbidden_terms = [t.strip() for t in args.forbidden.split(",") if t.strip()]
    if forbidden_terms:
        if args.mode == "v1" and args.ignore_removed_audit:
            # Skip explicit Removed-Topics audit blocks & legacy-audit lines
            audit_active = False
            kept_lines = []
            for ln in full_text.splitlines():
                if re.search(r"removed topics|deleted topics|2019-to-2024 mapping", ln, re.IGNORECASE):
                    audit_active = True
                    continue
                if audit_active and re.search(r"^\s*(UNIT\s+[IVX0-9]+|PART\s+\d+|QUICK REVISION|2\.\s+IMPORTANT)", ln):
                    audit_active = False
                if audit_active or re.search(r"\bremoved\b|2019 pattern|excluded from 2024", ln, re.IGNORECASE):
                    continue
                kept_lines.append(ln)
            scan_text = "\n".join(kept_lines)
        else:
            scan_text = full_text

        for term in forbidden_terms:
            pattern = rf"\b{re.escape(term)}\b" if re.match(r"^[\w\s-]+$", term) else re.escape(term)
            if re.search(pattern, scan_text, re.IGNORECASE):
                failures.append(f"Out-of-syllabus / removed term detected: '{term}'")

    # 4. Version 2 negative checks (no cover/index/priority clutter)
    if args.mode == "v2":
        for marker in V2_FORBIDDEN_CLUTTER:
            if marker.lower() in full_text.lower():
                failures.append(f"Version 2 contains forbidden V1 metadata/clutter: '{marker}'")

    # 5. Version 1 Index & Quick Revision presence check
    if args.mode == "v1":
        if "index" not in full_text.lower() and "table of contents" not in full_text.lower():
            warnings.append("Version 1 does not contain 'Index' or 'Table of Contents' heading")

    # Report summary
    print(f"PDF: {args.pdf_path} | Mode: {args.mode.upper()} | Pages: {num_pages}")
    if expected_qs:
        print(f"Question IDs verified: {len(expected_qs) - len(missing_qs)}/{len(expected_qs)}")
    for w in warnings:
        print(f"WARNING: {w}")
    if failures:
        for f in failures:
            print(f"FAIL: {f}", file=sys.stderr)
        sys.exit(1)

    print("PASS: All automated PDF quality gates succeeded.")


if __name__ == "__main__":
    main()
