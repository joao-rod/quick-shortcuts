"""Atalho no menu de aplicativos (arquivo .desktop do usuário)."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from ..core.paths import tilde
from ..meta import APP_DESCRIPTION, APP_ID, APP_NAME

INSTALLED, OUTDATED, MISSING = "installed", "outdated", "missing"


class DesktopLauncher:
    def __init__(self, icon_source: Path) -> None:
        data_home = Path.home() / ".local" / "share"
        self._icon_source = icon_source
        self.desktop_file = data_home / "applications" / f"{APP_ID}.desktop"
        self.icon_file = (
            data_home / "icons" / "hicolor" / "scalable" / "apps" / f"{APP_ID}.svg"
        )

    def entry(self) -> str:
        lines = [
            "[Desktop Entry]",
            "Type=Application",
            f"Name={APP_NAME}",
            f"Comment={APP_DESCRIPTION}",
            f'Exec="{sys.executable}" -m quick_shortcuts',
            f"Icon={self.icon_file}",
            "Terminal=false",
            "Categories=Development;",
            "Keywords=docker;compose;container;atalhos;shortcuts;",
            f"StartupWMClass={APP_ID}",
            "StartupNotify=true",
        ]

        return "\n".join(lines) + "\n"

    def status(self) -> str:
        if not self.desktop_file.is_file() or not self.icon_file.is_file():
            return MISSING

        try:
            return (
                INSTALLED if self.desktop_file.read_text() == self.entry() else OUTDATED
            )
        except OSError:
            return MISSING

    def info(self) -> dict[str, str]:
        return {"status": self.status(), "path": tilde(self.desktop_file)}

    def install(self) -> list[Path]:
        self.icon_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(self._icon_source, self.icon_file)
        self.desktop_file.parent.mkdir(parents=True, exist_ok=True)
        self.desktop_file.write_text(self.entry())
        self.desktop_file.chmod(0o755)
        self._refresh_menu()

        return [self.desktop_file, self.icon_file]

    def uninstall(self) -> list[Path]:
        removed = [f for f in (self.desktop_file, self.icon_file) if f.exists()]

        for f in removed:
            f.unlink()

        self._refresh_menu()

        return removed

    def _refresh_menu(self) -> None:
        if shutil.which("update-desktop-database"):
            subprocess.run(
                ["update-desktop-database", str(self.desktop_file.parent)],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
