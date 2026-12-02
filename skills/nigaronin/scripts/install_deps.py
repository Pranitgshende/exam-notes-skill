#!/usr/bin/env python3
"""
install_deps.py - Check and install Python prerequisites (reportlab, pypdf) for nigaronin.

Usage:
    python install_deps.py --check
    python install_deps.py
"""

import argparse
import importlib
import subprocess
import sys

REQUIRED_PACKAGES = ["reportlab", "pypdf"]


def missing_packages():
    missing = []
    for pkg in REQUIRED_PACKAGES:
        try:
            importlib.import_module(pkg)
        except ImportError:
            missing.append(pkg)
    return missing


def install_packages(pkgs):
    cmd = [sys.executable, "-m", "pip", "install", *pkgs]
    res = subprocess.run(cmd)
    if res.returncode == 0:
        return True
    # Fallback for restricted system site-packages
    print("Standard pip install failed; retrying with --user...")
    res_user = subprocess.run([sys.executable, "-m", "pip", "install", "--user", *pkgs])
    if res_user.returncode == 0:
        return True
    print("Retrying with --user --break-system-packages (PEP 668 Linux/macOS)...")
    res_bsp = subprocess.run([sys.executable, "-m", "pip", "install", "--user", "--break-system-packages", *pkgs])
    return res_bsp.returncode == 0


def main():
    parser = argparse.ArgumentParser(description="Verify or install reportlab and pypdf.")
    parser.add_argument("--check", action="store_true", help="Only check prerequisites without installing")
    args = parser.parse_args()

    missing = missing_packages()
    if not missing:
        print("DEPS_OK: reportlab and pypdf are already installed.")
        return

    print(f"Missing Python packages: {', '.join(missing)}")
    if args.check:
        sys.exit(1)

    print(f"Installing {', '.join(missing)} via {sys.executable} -m pip...")
    if not install_packages(missing):
        print("ERROR: Failed to install dependencies. Run manually: pip install reportlab pypdf", file=sys.stderr)
        sys.exit(1)

    still_missing = missing_packages()
    if still_missing:
        print(f"ERROR: Still unable to import: {', '.join(still_missing)}", file=sys.stderr)
        sys.exit(1)
    print("DEPS_OK: All prerequisites installed successfully.")


if __name__ == "__main__":
    main()
