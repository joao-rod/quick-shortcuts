from __future__ import annotations

import logging
import threading
from collections.abc import Callable
from typing import Any

Handler = Callable[[str, dict[str, Any]], None]

log = logging.getLogger(__name__)


class EventBus:
    """Eventos emitidos:

    - output   {id, line: {ts, text, kind}}
    - busy     {id, busy, label}
    - status   {id, status}
    - finished {id, name, label, ok}
    - catalog  {}   (atalhos criados/alterados/removidos)
    """

    def __init__(self) -> None:
        self._handlers: list[Handler] = []
        self._lock = threading.Lock()

    def subscribe(self, handler: Handler) -> None:
        with self._lock:
            self._handlers.append(handler)

    def emit(self, event: str, /, **payload: Any) -> None:
        with self._lock:
            handlers = list(self._handlers)

        for handler in handlers:
            try:
                handler(event, payload)
            except Exception:
                log.exception("Erro ao tratar evento %s", event)
