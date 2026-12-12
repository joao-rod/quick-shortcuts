"""Mostrar/ocultar/fechar a janela principal (sempre na thread principal do Qt)."""

from __future__ import annotations

from collections.abc import Callable

import webview


class WindowController:
    """Usa o QMainWindow nativo: os wrappers do pywebview podem bloquear esperando "shown"."""

    def __init__(
        self,
        window: webview.Window,
        close_to_tray: Callable[[], bool],
        on_visibility: Callable[[bool], None],
        visible: bool = True,
    ) -> None:
        self.window = window
        self._close_to_tray = close_to_tray
        self._on_visibility = on_visibility
        self._visible = visible
        self._quitting = False
        window.events.closing += self._on_closing

    @property
    def visible(self) -> bool:
        return self._visible

    def show(self) -> None:
        native = self.window.native
        if native is not None:
            native.showNormal()
            native.raise_()
            native.activateWindow()
            self._set_visible(True)

    def hide(self) -> None:
        native = self.window.native
        if native is not None:
            native.hide()
            self._set_visible(False)

    def toggle(self) -> None:
        self.hide() if self._visible else self.show()

    def quit(self) -> None:
        self._quitting = True
        native = self.window.native
        if native is not None:
            native.close()

    def _set_visible(self, visible: bool) -> None:
        self._visible = visible
        self._on_visibility(visible)

    def _on_closing(self):
        if self._quitting or not self._close_to_tray():
            return True

        self.hide()
        return False
