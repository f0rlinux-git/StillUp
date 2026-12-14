# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for building standalone StillUp.exe (by f0rlinux)."""

from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent

a = Analysis(
    [str(ROOT / "scripts" / "stillup_entry.py")],
    pathex=[str(ROOT / "src")],
    binaries=[],
    datas=[
        (str(ROOT / "src" / "stillup" / "web"), "stillup/web"),
        (str(ROOT / "config.yaml"), "."),
    ],
    hiddenimports=[
        "stillup",
        "stillup.cli",
        "stillup.alerts",
        "stillup.analyzer",
        "stillup.collector",
        "stillup.config",
        "stillup.connections",
        "stillup.demo",
        "stillup.diagnostics",
        "stillup.monitor",
        "stillup.reporter",
        "stillup.storage",
        "stillup.tray",
        "stillup.web_server",
        "icmplib",
        "psutil",
        "typer",
        "rich",
        "yaml",
        "jinja2",
        "pystray",
        "pystray._win32",
        "PIL",
        "PIL.Image",
        "PIL.ImageDraw",
        "matplotlib.backends.backend_agg",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="StillUp",
    icon=str(ROOT / "assets" / "stillup.ico"),
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
