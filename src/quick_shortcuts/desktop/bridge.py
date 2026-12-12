from __future__ import annotations

import json
import threading
import time
from typing import Any

import webview

from ..services.events import EventBus


class UiBridge:
    """Agrupa eventos por alguns ms e entrega numa única chamada `qs.receive([...])`."""

    FLUSH_DELAY = 0.05

    def __init__(self, events: EventBus) -> None:
        self._window: webview.Window | None = None
        self._queue: list[dict[str, Any]] = []
        self._lock = threading.Lock()
        self._pending = threading.Event()
        self._enabled = False

        events.subscribe(self._on_event)
        threading.Thread(target=self._loop, name="ui-bridge", daemon=True).start()

    def attach(self, window: webview.Window) -> None:
        self._window = window

    def enable(self) -> None:
        self._enabled = True

    def _on_event(self, name: str, payload: dict[str, Any]) -> None:
        if not self._enabled:
            return

        with self._lock:
            self._queue.append({"event": name, **payload})

        self._pending.set()

    def _loop(self) -> None:
        while True:
            self._pending.wait()
            time.sleep(self.FLUSH_DELAY)  # junta o que chegar logo em seguida
            self._pending.clear()

            with self._lock:
                batch, self._queue = self._queue, []

            if batch and self._window is not None:
                payload = json.dumps(batch, ensure_ascii=False)
                try:
                    self._window.evaluate_js(f"window.qs && qs.receive({payload})")
                except Exception:
                    pass  # janela fechando
