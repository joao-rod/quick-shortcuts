"""Verificação periódica (em paralelo) do status de todos os atalhos."""

from __future__ import annotations

import subprocess
import threading
from concurrent.futures import CancelledError, ThreadPoolExecutor
from typing import Any

from ..core.models import Shortcut
from ..core.store import Store
from .events import EventBus
from .runner import RunnerPool
from .shell import Shell

RUNNING, STOPPED, UNKNOWN = "running", "stopped", "unknown"


class StatusMonitor:
    VISIBLE_INTERVAL = 4.0
    HIDDEN_INTERVAL = 15.0

    def __init__(self, store: Store, runners: RunnerPool, events: EventBus) -> None:
        self._store = store
        self._runners = runners
        self._events = events
        self._statuses: dict[str, str] = {}
        self._lock = threading.Lock()
        self._wake = threading.Event()
        self._stopped = threading.Event()
        self._visible = True
        self._pool = ThreadPoolExecutor(max_workers=6, thread_name_prefix="status")

        events.subscribe(self._on_event)

    def start(self) -> None:
        threading.Thread(target=self._loop, name="status-monitor", daemon=True).start()

    def stop(self) -> None:
        self._stopped.set()
        self._wake.set()
        self._pool.shutdown(wait=False, cancel_futures=True)

    def set_visible(self, visible: bool) -> None:
        self._visible = visible
        if visible:
            self._wake.set()

    def refresh(self) -> None:
        self._wake.set()

    def status(self, shortcut_id: str) -> str:
        with self._lock:
            return self._statuses.get(shortcut_id, UNKNOWN)

    def snapshot(self) -> dict[str, str]:
        with self._lock:
            return dict(self._statuses)

    def _on_event(self, name: str, payload: dict[str, Any]) -> None:
        if name == "catalog" or (name == "busy" and not payload.get("busy")):
            self.refresh()

    def _loop(self) -> None:
        while not self._stopped.is_set():
            self._check_all()
            interval = self.VISIBLE_INTERVAL if self._visible else self.HIDDEN_INTERVAL
            self._wake.wait(interval)
            self._wake.clear()

    def _check_all(self) -> None:
        shortcuts = self._store.shortcuts()
        ids = {s.id for s in shortcuts}

        with self._lock:
            for gone in set(self._statuses) - ids:
                del self._statuses[gone]

        pending = [s for s in shortcuts if not self._runners.is_busy(s.id)]
        try:
            results = list(self._pool.map(self._check, pending))
        except (RuntimeError, CancelledError):  # pool encerrado ao sair
            return

        for shortcut, status in zip(pending, results):
            self._set(shortcut.id, status)

    def _set(self, shortcut_id: str, status: str) -> None:
        with self._lock:
            changed = self._statuses.get(shortcut_id) != status
            self._statuses[shortcut_id] = status

        if changed:
            self._events.emit("status", id=shortcut_id, status=status)

    @staticmethod
    def _check(shortcut: Shortcut) -> str:
        if not shortcut.cwd.is_dir():
            return UNKNOWN

        try:
            res = Shell.capture(shortcut.effective_status_cmd, shortcut.cwd)
        except (OSError, subprocess.TimeoutExpired):
            return UNKNOWN

        if res.returncode != 0:
            return UNKNOWN

        return RUNNING if res.stdout.strip() else STOPPED
