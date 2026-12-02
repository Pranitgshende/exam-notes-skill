#!/usr/bin/env python3
"""
setup.py - Interactive cross-app installer & prerequisite manager for nigaronin.

Features:
  1. Checks and installs Python prerequisites (reportlab, pypdf).
  2. Lets you select which AI apps to install 'nigaronin' into:
     Antigravity (.agents), Claude Code (.claude), Codex CLI (.codex),
     Cursor (.cursor), Gemini CLI (.gemini), or OpenCode (.config/opencode).

Usage:
  python setup.py                           # Interactive app picker + auto dep install
  python setup.py --apps antigravity,claude # Non-interactive specific apps
  python setup.py --all                     # Install into all detected apps
  python setup.py --project ./my-repo       # Install project-local (.agents + .claude)
  python setup.py --list --dry-run          # Preview detected targets without writing
"""

import argparse
import os
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
SKILL_SRC = REPO_ROOT / "skills" / "nigaronin"
sys.path.insert(0, str(SKILL_SRC / "scripts"))
import install_deps  # noqa: E402


def get_app_catalog(home: Path):
    return [
        ("1", "antigravity", "Antigravity / Universal (.agents)", home / ".agents", home / ".agents" / "skills"),
        ("2", "claude", "Claude Code", home / ".claude", home / ".claude" / "skills"),
        ("3", "codex", "OpenAI Codex CLI", home / ".codex", home / ".codex" / "skills"),
        ("4", "cursor", "Cursor", home / ".cursor", home / ".cursor" / "skills"),
        ("5", "gemini", "Gemini CLI", home / ".gemini", home / ".gemini" / "skills"),
        ("6", "opencode", "OpenCode", home / ".config" / "opencode", home / ".config" / "opencode" / "skills"),
    ]


def ensure_prerequisites(skip_deps: bool, dry_run: bool) -> bool:
    missing = install_deps.missing_packages()
    if not missing:
        print("[OK] Python prerequisites already installed: reportlab, pypdf")
        return True
    print(f"[INFO] Missing Python prerequisites: {', '.join(missing)}")
    if skip_deps or dry_run:
        print("[SKIP] Skipped automatic pip installation (--skip-deps / --dry-run).")
        return True
    print(f"[INSTALL] Installing {', '.join(missing)} via pip...")
    ok = install_deps.install_packages(missing)
    if not ok or install_deps.missing_packages():
        print("[ERROR] Could not install prerequisites automatically. Run: pip install reportlab pypdf", file=sys.stderr)
        return False
    print("[OK] Prerequisites installed cleanly.")
    return True


def select_targets(catalog, args):
    if args.project:
        proj = Path(args.project).resolve()
        return [
            ("project-agents", proj / ".agents" / "skills"),
            ("project-claude", proj / ".claude" / "skills"),
        ]

    by_key = {key: (label, skills_dir) for _, key, label, _, skills_dir in catalog}
    by_num = {num: (key, label, skills_dir) for num, key, label, _, skills_dir in catalog}
    detected = [(key, label, skills_dir) for _, key, label, home_dir, skills_dir in catalog if home_dir.exists()]

    if args.all:
        if detected:
            return [(label, skills_dir) for _, label, skills_dir in detected]
        return [(label, skills_dir) for _, _, label, _, skills_dir in catalog]

    if args.apps:
        chosen = []
        for raw in args.apps.split(","):
            k = raw.strip().lower()
            aliases = {"claude-code": "claude", "codex-cli": "codex", "gemini-cli": "gemini", "agents": "antigravity"}
            k = aliases.get(k, k)
            if k not in by_key:
                raise SystemExit(f"Unknown app key '{raw}'. Valid keys: {', '.join(by_key)}")
            chosen.append(by_key[k])
        return chosen

    if args.list:
        return [(label, skills_dir) for _, _, label, _, skills_dir in catalog]

    # Interactive selection menu
    print("\nSelect which app(s) to install 'nigaronin' into:")
    for num, key, label, home_dir, skills_dir in catalog:
        tag = "[Detected]" if home_dir.exists() else "[Will create]"
        print(f"  [{num}] {label:<36} {tag:<14} -> {skills_dir / 'nigaronin'}")
    print("  [A] All detected apps")
    print("  [E] Every listed app above")

    raw = input("\nEnter numbers comma-separated (e.g. 1,2), 'A', or 'E' [A]: ").strip().lower()
    if not raw or raw == "a":
        targets = detected if detected else [by_key["antigravity"]]
        return [(t[1], t[2]) if len(t) == 3 else t for t in targets]
    if raw == "e":
        return [(label, skills_dir) for _, _, label, _, skills_dir in catalog]

    chosen = []
    for tok in raw.split(","):
        tok = tok.strip()
        if tok in by_num:
            _, label, skills_dir = by_num[tok]
            chosen.append((label, skills_dir))
        elif tok in by_key:
            chosen.append(by_key[tok])
        else:
            raise SystemExit(f"Invalid selection: '{tok}'")
    return chosen


def copy_skill(target_skills_dir: Path, dry_run: bool):
    dest = target_skills_dir / "nigaronin"
    if dry_run:
        print(f"[DRY-RUN] Would install to: {dest}")
        return
    target_skills_dir.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(SKILL_SRC, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    assert (dest / "SKILL.md").exists(), f"Missing SKILL.md at {dest}"
    print(f"[INSTALLED] {dest}")


def main():
    parser = argparse.ArgumentParser(description="Install nigaronin skill & Python prerequisites across AI apps.")
    parser.add_argument("--apps", help="Comma-separated apps: antigravity,claude,codex,cursor,gemini,opencode")
    parser.add_argument("--all", action="store_true", help="Install for all detected apps without prompting")
    parser.add_argument("--project", help="Install into a specific project folder (.agents/skills & .claude/skills)")
    parser.add_argument("--skip-deps", action="store_true", help="Skip installing Python packages (reportlab, pypdf)")
    parser.add_argument("--list", action="store_true", help="List supported app paths")
    parser.add_argument("--dry-run", action="store_true", help="Preview installation without writing files")
    args = parser.parse_args()

    if not SKILL_SRC.exists():
        raise SystemExit(f"ERROR: Skill source not found at {SKILL_SRC}")

    home = Path.home()
    catalog = get_app_catalog(home)
    if args.list and not args.apps and not args.all:
        print("Supported apps for 'nigaronin':")
        for num, key, label, home_dir, skills_dir in catalog:
            status = "DETECTED" if home_dir.exists() else "NOT FOUND"
            print(f"  {num}. {key:<12} ({status:<9}) -> {skills_dir / 'nigaronin'}")
        if args.dry_run:
            return

    if not ensure_prerequisites(args.skip_deps, args.dry_run):
        sys.exit(1)

    targets = select_targets(catalog, args)
    for _, skills_dir in targets:
        copy_skill(skills_dir, args.dry_run)

    print("\nDone! Restart or start a fresh chat in the selected app(s) to load 'nigaronin'.")


if __name__ == "__main__":
    main()
