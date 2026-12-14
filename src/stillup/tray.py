"""Optional lightweight system tray icon for StillUp (Windows/desktop)."""

from __future__ import annotations

import os
import platform
import subprocess
import sys
import threading
from pathlib import Path
from typing import Callable

_STATUS_COLORS = {
    "OK": (63, 185, 80, 255),          # Green (#3FB950)
    "DEGRADED": (210, 153, 34, 255),   # Amber (#D29922)
    "ISP_OUTAGE": (248, 81, 73, 255),  # Red (#F85149)
    "LOCAL_OUTAGE": (240, 136, 62, 255),  # Orange (#F0883E)
    "STARTING": (139, 148, 158, 255),  # Muted gray
}


def _open_folder(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    system = platform.system().lower()
    if system == "windows":
        os.startfile(str(path))  # type: ignore[attr-defined]
    elif system == "darwin":
        subprocess.Popen(["open", str(path)])
    else:
        subprocess.Popen(["xdg-open", str(path)])


class TrayController:
    """Manages a pystray system tray icon in a background daemon thread."""

    def __init__(
        self,
        reports_dir: Path,
        on_generate_report: Callable[[], None],
        on_quit: Callable[[], None],
        on_open_dashboard: Callable[[], None] | None = None,
    ) -> None:
        try:
            import pystray
            from PIL import Image, ImageDraw
        except ImportError as exc:
            raise RuntimeError(
                "System tray support requires optional dependencies: pip install 'stillup[tray]'"
            ) from exc

        self._pystray = pystray
        self._Image = Image
        self._ImageDraw = ImageDraw
        self._reports_dir = reports_dir
        self._on_generate_report = on_generate_report
        self._on_quit = on_quit
        self._on_open_dashboard = on_open_dashboard

        self._status_text = "StillUp: Starting..."
        self._status_key = "STARTING"
        self._icon: pystray.Icon | None = None
        self._thread: threading.Thread | None = None

    def _render_icon(self, status_key: str):
        color = _STATUS_COLORS.get(status_key, _STATUS_COLORS["STARTING"])
        logo_candidates = []
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            logo_candidates.append(Path(meipass) / "stillup" / "web" / "logo.png")
        logo_candidates.append(Path(__file__).resolve().parent / "web" / "logo.png")

        for candidate in logo_candidates:
            if candidate.is_file():
                try:
                    img = self._Image.open(candidate).convert("RGBA").resize(
                        (64, 64), self._Image.Resampling.LANCZOS
                    )
                    draw = self._ImageDraw.Draw(img)
                    draw.ellipse((42, 42, 62, 62), fill=color, outline=(11, 17, 32, 255), width=3)
                    return img
                except Exception:
                    break

        img = self._Image.new("RGBA", (64, 64), (13, 17, 23, 255))
        draw = self._ImageDraw.Draw(img)
        draw.ellipse((8, 8, 56, 56), fill=color, outline=(230, 237, 243, 220), width=3)
        return img

    def start(self) -> None:
        """Start the tray icon loop in a background daemon thread."""
        menu_items = [
            self._pystray.MenuItem(lambda _: self._status_text, lambda: None, enabled=False),
            self._pystray.Menu.SEPARATOR,
        ]
        if self._on_open_dashboard is not None:
            menu_items.append(
                self._pystray.MenuItem(
                    "Open Dashboard",
                    lambda _icon, _item: self._on_open_dashboard(),  # type: ignore[misc]
                    default=True,
                )
            )
        menu_items.extend(
            [
                self._pystray.MenuItem(
                    "Generate Report Now",
                    lambda _icon, _item: self._on_generate_report(),
                ),
                self._pystray.MenuItem(
                    "Open Reports Folder",
                    lambda _icon, _item: _open_folder(self._reports_dir),
                ),
                self._pystray.Menu.SEPARATOR,
                self._pystray.MenuItem("Quit StillUp", self._handle_quit),
            ]
        )
        menu = self._pystray.Menu(*menu_items)
        self._icon = self._pystray.Icon(
            "StillUp",
            self._render_icon(self._status_key),
            "StillUp",
            menu=menu,
        )
        self._thread = threading.Thread(target=self._icon.run, name="stillup-tray", daemon=True)
        self._thread.start()

    def update_status(self, status_key: str, summary_line: str) -> None:
        """Update the tray icon color and tooltip/menu text."""
        self._status_key = status_key
        self._status_text = summary_line
        if self._icon is not None:
            self._icon.icon = self._render_icon(status_key)
            self._icon.title = summary_line[:120]
            self._icon.update_menu()

    def _handle_quit(self, _icon: object, _item: object) -> None:
        self._on_quit()
        self.stop()

    def stop(self) -> None:
        """Stop the tray icon if running."""
        if self._icon is not None:
            try:
                self._icon.stop()
            except Exception:
                pass
            self._icon = None
