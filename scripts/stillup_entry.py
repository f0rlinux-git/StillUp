"""Standalone executable entry point for StillUp (by f0rlinux)."""

from __future__ import annotations

import sys

from stillup.cli import app

if __name__ == "__main__":
    # Double-clicking StillUp.exe with no arguments launches the unified UI window.
    if len(sys.argv) == 1:
        sys.argv.append("ui")
    app()
