"""Ícone na bandeja (Qt): Mostrar/Ocultar janela, Interromper apps, Sair."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from qtpy.QtCore import QObject, QRectF, Signal
from qtpy.QtGui import QColor, QIcon, QPainter, QPen
from qtpy.QtWidgets import QMenu, QSystemTrayIcon

from ..meta import APP_NAME
from ..services.controller import ShortcutController
from .window import WindowController

DOT_COLORS = {"running": "#3ddc97", "busy": "#ffb547", "idle": "#8a919c"}


class TrayIconFactory:
    """Ícone do app com um ponto colorido de status."""

    def __init__(self, base: Path, size: int = 64) -> None:
        self._base = QIcon(str(base))
        self._size = size
        self._cache: dict[str, QIcon] = {}

    def get(self, state: str) -> QIcon:
        if state not in self._cache:
            self._cache[state] = self._render(DOT_COLORS[state])

        return self._cache[state]

    def _render(self, color: str) -> QIcon:
        size = self._size
        pix = self._base.pixmap(size, size)
        painter = QPainter(pix)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        d = size * 0.40
        painter.setPen(QPen(QColor("#0e1013"), size * 0.07))
        painter.setBrush(QColor(color))
        painter.drawEllipse(QRectF(size - d - 1, size - d - 1, d, d))
        painter.end()

        return QIcon(pix)


class Tray(QObject):
    # Eventos chegam de threads de trabalho; sinais Qt os levam à thread principal.
    _changed = Signal()
    _finished = Signal(str, str, bool)

    def __init__(
        self,
        controller: ShortcutController,
        window: WindowController,
        icon_file: Path,
        on_quit: Callable[[], None],
    ) -> None:
        super().__init__()

        self._controller = controller
        self._window = window
        self._icons = TrayIconFactory(icon_file)

        self._tray = QSystemTrayIcon(self._icons.get("idle"))
        self._tray.setToolTip(APP_NAME)
        self._tray.activated.connect(self._on_activated)

        self._menu = QMenu()
        self._toggle = self._menu.addAction("Mostrar janela", window.toggle)
        self._stop_all = self._menu.addAction("Interromper apps", controller.stop_all)
        self._menu.addSeparator()
        self._menu.addAction("Sair", on_quit)
        self._menu.aboutToShow.connect(self._sync_menu)
        self._tray.setContextMenu(self._menu)

        self._changed.connect(self._refresh)
        self._finished.connect(self._notify)
        controller.events.subscribe(self._on_event)
        self._tray.show()

    @staticmethod
    def available() -> bool:
        return QSystemTrayIcon.isSystemTrayAvailable()

    def hide(self) -> None:
        self._tray.hide()

    def _on_event(self, name: str, payload: dict[str, Any]) -> None:
        if name in ("status", "busy", "catalog"):
            self._changed.emit()
        elif name == "finished":
            self._finished.emit(payload["name"], payload["label"], payload["ok"])

    def _on_activated(self, reason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self._window.toggle()

    def _sync_menu(self) -> None:
        self._toggle.setText(
            "Ocultar janela" if self._window.visible else "Mostrar janela"
        )
        self._stop_all.setEnabled(bool(self._controller.running()))

    def _refresh(self) -> None:
        running = len(self._controller.running())
        busy = bool(self._controller.runners.busy_ids())
        state = "busy" if busy else "running" if running else "idle"
        self._tray.setIcon(self._icons.get(state))

        if busy:
            summary = "executando…"
        elif running:
            summary = f"{running} rodando"
        else:
            summary = "nenhum app rodando"

        self._tray.setToolTip(f"{APP_NAME} — {summary}")

    def _notify(self, name: str, label: str, ok: bool) -> None:
        if self._window.visible:
            return
        if ok:
            icon, msg = (
                QSystemTrayIcon.MessageIcon.Information,
                f"{name}: {label} concluído.",
            )
        else:
            icon, msg = QSystemTrayIcon.MessageIcon.Warning, f"{name}: {label} falhou."

        self._tray.showMessage(APP_NAME, msg, icon, 4000)
