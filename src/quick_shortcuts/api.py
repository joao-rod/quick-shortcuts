"""API exposta ao JavaScript (`pywebview.api.*`)."""

from __future__ import annotations

import webbrowser
from collections.abc import Callable
from pathlib import Path
from typing import Any

import webview

from .core.icons import IMAGE_EXTENSIONS
from .core.models import DEFAULT_LOGS, DEFAULT_START, DEFAULT_STATUS, DEFAULT_STOP
from .core.paths import tilde
from .core.store import ValidationError
from .desktop.bridge import UiBridge
from .desktop.launcher import DesktopLauncher
from .meta import APP_DESCRIPTION, APP_NAME
from .services.controller import ShortcutController
from .services.opener import FolderOpener, OpenError


class Api:
    def __init__(
        self,
        controller: ShortcutController,
        bridge: UiBridge,
        launcher: DesktopLauncher,
        has_tray: bool,
    ) -> None:
        self._controller = controller
        self._bridge = bridge
        self._launcher = launcher
        self._has_tray = has_tray
        self._window: webview.Window | None = None

    def _attach(self, window: webview.Window) -> None:
        self._window = window

    @property
    def _store(self):
        return self._controller.store

    def ready(self) -> dict[str, Any]:
        self._bridge.enable()
        self._controller.monitor.refresh()

        return {
            "app": {"name": APP_NAME, "description": APP_DESCRIPTION},
            "shortcuts": self._controller.views(),
            "settings": self.get_settings(),
            "defaults": {
                "start_cmd": DEFAULT_START,
                "stop_cmd": DEFAULT_STOP,
                "status_cmd": DEFAULT_STATUS,
                "logs_cmd": DEFAULT_LOGS,
            },
        }

    def list_shortcuts(self) -> list[dict[str, Any]]:
        return self._controller.views()

    def run(self, shortcut_id: str, action: str) -> bool:
        return self._controller.run(shortcut_id, action)

    def cancel(self, shortcut_id: str) -> None:
        self._controller.runners.get(shortcut_id).cancel()

    def get_output(self, shortcut_id: str) -> list[dict[str, str]]:
        return self._controller.runners.get(shortcut_id).output.lines()

    def clear_output(self, shortcut_id: str) -> None:
        self._controller.runners.get(shortcut_id).output.clear()

    def open_url(self, shortcut_id: str) -> None:
        shortcut = self._store.get(shortcut_id)

        if shortcut and shortcut.web_url:
            webbrowser.open(shortcut.web_url)

    def open_folder(self, shortcut_id: str) -> dict[str, Any]:
        return self._open_with(shortcut_id, FolderOpener.file_manager)

    def open_vscode(self, shortcut_id: str) -> dict[str, Any]:
        return self._open_with(shortcut_id, FolderOpener.vscode)

    def _open_with(
        self, shortcut_id: str, opener: Callable[[Path], None]
    ) -> dict[str, Any]:
        shortcut = self._store.get(shortcut_id)
        if shortcut is None:
            return {"ok": False, "error": "Atalho não encontrado."}

        try:
            opener(shortcut.cwd)
        except OpenError as exc:
            return {"ok": False, "error": str(exc)}

        return {"ok": True}

    def save_shortcut(self, data: dict[str, Any]) -> dict[str, Any]:
        try:
            shortcut = self._controller.save(data)
        except ValidationError as exc:
            return {"ok": False, "errors": exc.errors}

        return {"ok": True, "shortcut": self._controller.view(shortcut)}

    def delete_shortcut(self, shortcut_id: str) -> dict[str, Any]:
        try:
            return {"ok": self._controller.delete(shortcut_id)}
        except RuntimeError as exc:
            return {"ok": False, "error": str(exc)}

    def cancel_edit(self) -> None:
        self._store.release_images()

    def pick_folder(self, current: str = "") -> dict[str, Any] | None:
        start = Path(current).expanduser() if current else Path.home()

        try:
            result = self._dialog(webview.FileDialog.FOLDER, directory=str(start))
        except (RuntimeError, ValueError) as exc:
            return {"error": f"Não foi possível abrir o seletor de pastas: {exc}"}

        return {"path": tilde(result[0])} if result else None

    def pick_image(self) -> dict[str, Any] | None:
        # Formato exigido pelo pywebview: "Descrição (*.a;*.b)" — separado por ";".
        patterns = ";".join(f"*{ext}" for ext in IMAGE_EXTENSIONS)

        try:
            result = self._dialog(
                webview.FileDialog.OPEN,
                file_types=(f"Imagens ({patterns})", "Todos os arquivos (*.*)"),
            )
        except (RuntimeError, ValueError) as exc:
            return {"error": f"Não foi possível abrir o seletor de imagens: {exc}"}
        if not result:
            return None

        icons = self._controller.icons

        try:
            filename = icons.import_image(result[0])
        except (OSError, ValueError) as exc:
            return {"error": str(exc)}

        self._store.hold_image(filename)

        return {"file": filename, "src": icons.data_uri(filename)}

    def _dialog(self, dialog_type: int, **kwargs: Any):
        if self._window is None:
            raise RuntimeError("janela indisponível")

        return self._window.create_file_dialog(dialog_type, **kwargs)

    def get_settings(self) -> dict[str, Any]:
        return {
            "close_to_tray": self._store.settings.close_to_tray,
            "has_tray": self._has_tray,
            "catalog_path": tilde(self._store.file),
        }

    def save_settings(self, data: dict[str, Any]) -> dict[str, Any]:
        self._store.update_settings({"close_to_tray": bool(data.get("close_to_tray"))})

        return self.get_settings()

    def launcher_info(self) -> dict[str, str]:
        return self._launcher.info()

    def launcher_install(self) -> dict[str, str]:
        self._launcher.install()

        return self._launcher.info()

    def launcher_uninstall(self) -> dict[str, str]:
        self._launcher.uninstall()

        return self._launcher.info()
