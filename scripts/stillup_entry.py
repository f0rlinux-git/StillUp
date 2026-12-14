"""Standalone executable entry point for StillUp (by f0rlinux)."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from stillup.cli import app

if __name__ == "__main__":
    # Double-clicking StillUp.exe with no arguments launches the unified UI window
    # and keeps config.yaml, data/, and reports/ inside the StillUp folder next to the exe.
    if len(sys.argv) == 1:
        if getattr(sys, "frozen", False):
            os.chdir(Path(sys.executable).resolve().parent)
        sys.argv.append("ui")
    app()
