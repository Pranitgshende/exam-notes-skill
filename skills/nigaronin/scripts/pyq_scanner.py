#!/usr/bin/env python3
"""
pyq_scanner.py - Batch inspect syllabus and PYQ documents (PDFs & images).

Usage:
    python pyq_scanner.py <path1> [<path2> ...] [--out inventory.json] [--preview 500]
    python pyq_scanner.py --dump <pdf_path> [--max-pages 10]

Reports page counts, extracted character density per page, and flags scanned
image-only PDFs or image files (NEEDS_VISUAL_OCR) so the agent inspects them
with read_file instead of guessing contents.
"""

import argparse
import json
import os
import sys
from pathlib import Path

try:
    import pypdf
except ImportError:
    print("ERROR: 'pypdf' is required. Install with: pip install pypdf", file=sys.stderr)
    sys.exit(2)

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
TEXT_EXTS = {".txt", ".md", ".csv", ".json"}
MIN_CHARS_PER_PAGE = 80


def collect_files(inputs):
    files = []
    for raw in inputs:
        p = Path(raw)
        if not p.exists():
            print(f"WARNING: Path not found: {raw}", file=sys.stderr)
            continue
        if p.is_file():
            files.append(p)
        elif p.is_dir():
            for child in sorted(p.rglob("*")):
                if child.is_file() and child.suffix.lower() in ({".pdf"} | IMAGE_EXTS | TEXT_EXTS):
                    files.append(child)
    # Deduplicate preserving order
    seen = set()
    unique = []
    for f in files:
        rp = str(f.resolve())
        if rp not in seen:
            seen.add(rp)
            unique.append(f)
    return unique


def inspect_pdf(path: Path, preview_chars: int):
    reader = pypdf.PdfReader(str(path))
    pages_info = []
    total_chars = 0
    low_text_pages = []
    preview_chunks = []

    for idx, page in enumerate(reader.pages, start=1):
        txt = (page.extract_text() or "").strip()
        n_chars = len(txt)
        total_chars += n_chars
        if n_chars < MIN_CHARS_PER_PAGE:
            low_text_pages.append(idx)
        pages_info.append({"page": idx, "chars": n_chars})
        if txt and len(" ".join(preview_chunks)) < preview_chars:
            preview_chunks.append(txt)

    num_pages = len(reader.pages)
    avg_chars = (total_chars / num_pages) if num_pages else 0
    needs_ocr = (num_pages == 0) or (len(low_text_pages) == num_pages) or (avg_chars < MIN_CHARS_PER_PAGE)
    preview = " ".join(preview_chunks).replace("\r", " ").replace("\n", " ")[:preview_chars]

    return {
        "file": str(path),
        "name": path.name,
        "type": "pdf",
        "size_bytes": path.stat().st_size,
        "pages": num_pages,
        "total_chars": total_chars,
        "low_text_pages": low_text_pages,
        "status": "NEEDS_VISUAL_OCR" if needs_ocr else "TEXT_READY",
        "preview": preview,
    }


def inspect_file(path: Path, preview_chars: int):
    ext = path.suffix.lower()
    if ext == ".pdf":
        try:
            return inspect_pdf(path, preview_chars)
        except Exception as exc:
            return {
                "file": str(path),
                "name": path.name,
                "type": "pdf",
                "status": "READ_ERROR",
                "error": str(exc),
            }
    if ext in IMAGE_EXTS:
        return {
            "file": str(path),
            "name": path.name,
            "type": "image",
            "size_bytes": path.stat().st_size,
            "status": "NEEDS_VISUAL_OCR",
        }
    if ext in TEXT_EXTS:
        txt = path.read_text(encoding="utf-8", errors="replace")
        return {
            "file": str(path),
            "name": path.name,
            "type": "text",
            "size_bytes": path.stat().st_size,
            "total_chars": len(txt),
            "status": "TEXT_READY",
            "preview": txt.replace("\n", " ")[:preview_chars],
        }
    return None


def dump_pdf_text(pdf_path: str, start_page: int, max_pages: int):
    reader = pypdf.PdfReader(pdf_path)
    total = len(reader.pages)
    end_page = min(total, start_page + max_pages - 1)
    print(f"=== {os.path.basename(pdf_path)} (Pages {start_page}-{end_page} of {total}) ===")
    for p in range(start_page, end_page + 1):
        txt = (reader.pages[p - 1].extract_text() or "").strip()
        print(f"\n--- PAGE {p} ({len(txt)} chars) ---")
        print(txt if txt else "[NO EXTRACTED TEXT - USE VISUAL READ_FILE]")


def main():
    parser = argparse.ArgumentParser(description="Scan syllabus and PYQ files for text readiness vs OCR need.")
    parser.add_argument("paths", nargs="*", help="Files or directories to scan")
    parser.add_argument("--out", help="Optional JSON output path for full inventory")
    parser.add_argument("--preview", type=int, default=260, help="Preview character count per text file")
    parser.add_argument("--dump", help="Dump extracted text of a specific PDF page range")
    parser.add_argument("--start-page", type=int, default=1, help="Start page for --dump (1-indexed)")
    parser.add_argument("--max-pages", type=int, default=12, help="Max pages for --dump")
    args = parser.parse_args()

    if args.dump:
        dump_pdf_text(args.dump, args.start_page, args.max_pages)
        return

    if not args.paths:
        parser.error("Provide at least one file/directory path or --dump <pdf_path>.")

    files = collect_files(args.paths)
    if not files:
        print("NO_FILES_FOUND: Check provided paths or ask user for Syllabus and PYQs.", file=sys.stderr)
        sys.exit(1)

    results = []
    for f in files:
        item = inspect_file(f, args.preview)
        if item:
            results.append(item)

    if args.out:
        Path(args.out).write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"{'NAME':<42} {'TYPE':<6} {'PAGES':<6} {'CHARS':<8} {'STATUS'}")
    print("-" * 82)
    for r in results:
        pages = str(r.get("pages", "-"))
        chars = str(r.get("total_chars", "-"))
        print(f"{r['name'][:41]:<42} {r['type']:<6} {pages:<6} {chars:<8} {r['status']}")

    ocr_list = [r["file"] for r in results if r["status"] == "NEEDS_VISUAL_OCR"]
    if ocr_list:
        print(f"\nVisual OCR required via read_file for {len(ocr_list)} file(s):")
        for path in ocr_list:
            print(f"  - {path}")


if __name__ == "__main__":
    main()
