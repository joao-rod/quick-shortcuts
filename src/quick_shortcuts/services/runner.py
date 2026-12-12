"""Execução das ações (iniciar/parar/logs) de cada atalho, com saída guardada."""

from __future__ import annotations

import os
import signal
import subprocess
import threading
import time
from collections import deque
from datetime import datetime
from typing import Any

from ..core.models import Shortcut
from .events import EventBus
from .shell import Shell

ACTION_LABELS = {"start": "Iniciar", "stop": "Parar", "logs": "Logs"}


class OutputBuffer:
    def __init__(self, maxlen: int = 500) -> None:
        self._lines: deque[dict[str, str]] = deque(maxlen=maxlen)
        self._lock = threading.Lock()

    def append(self, text: str, kind: str = "out") -> dict[str, str]:
        line = {"ts": datetime.now().strftime("%H:%M:%S"), "text": text, "kind": kind}
        with self._lock:
            self._lines.append(line)

        return line

    def lines(self) -> list[dict[str, str]]:
        with self._lock:
            return list(self._lines)

    def clear(self) -> None:
        with self._lock:
            self._lines.clear()


class CommandRunner:
    def __init__(self, shortcut_id: str, events: EventBus) -> None:
        self.id = shortcut_id
        self.output = OutputBuffer()
        self._events = events
        self._lock = threading.Lock()
        self._proc: subprocess.Popen | None = None
        self._label = ""

    @property
    def busy(self) -> bool:
        return self._lock.locked()

    @property
    def label(self) -> str:
        return self._label if self.busy else ""

    def log(self, text: str, kind: str = "out") -> None:
        self._events.emit("output", id=self.id, line=self.output.append(text, kind))

    def run(self, shortcut: Shortcut, action: str) -> bool:
        """Bloqueante. Retorna False se já houver um comando rodando neste atalho."""
        if not self._lock.acquire(blocking=False):
            self.log("Já existe um comando em execução neste atalho.", "warn")
            return False

        label = ACTION_LABELS[action]
        ok = False
        try:
            self._label = label
            self._events.emit("busy", id=self.id, busy=True, label=label)
            ok = self._execute(shortcut, shortcut.command(action), label)
        finally:
            self._proc = None
            self._lock.release()
            self._events.emit("busy", id=self.id, busy=False, label="")

            if action != "logs":
                self._events.emit(
                    "finished", id=self.id, name=shortcut.name, label=label, ok=ok
                )

        return ok

    def _execute(self, shortcut: Shortcut, cmd: str, label: str) -> bool:
        cwd = shortcut.cwd
        if not cwd.is_dir():
            self.log(f"Diretório não encontrado: {cwd}", "err")
            return False

        self.log(f"$ {cmd}", "cmd")
        started = time.monotonic()
        try:
            self._proc = Shell.stream(cmd, cwd)
            assert self._proc.stdout is not None
            for raw in self._proc.stdout:
                self.log(Shell.clean(raw))
            code = self._proc.wait()
        except OSError as exc:
            self.log(f"Erro: {exc}", "err")
            return False

        elapsed = time.monotonic() - started
        if code == 0:
            self.log(f"✓ {label} concluído em {elapsed:.1f}s", "ok")
        else:
            self.log(f"✗ {label} falhou (código {code}) em {elapsed:.1f}s", "err")

        return code == 0

    def cancel(self) -> None:
        proc = self._proc
        if proc and proc.poll() is None:
            try:
                os.killpg(proc.pid, signal.SIGTERM)
                self.log("Cancelado pelo usuário.", "warn")
            except ProcessLookupError:
                pass


class RunnerPool:
    def __init__(self, events: EventBus) -> None:
        self._events = events
        self._runners: dict[str, CommandRunner] = {}
        self._lock = threading.Lock()

    def get(self, shortcut_id: str) -> CommandRunner:
        with self._lock:
            runner = self._runners.get(shortcut_id)
            if runner is None:
                runner = self._runners[shortcut_id] = CommandRunner(
                    shortcut_id, self._events
                )

            return runner

    def run_async(self, shortcut: Shortcut, action: str) -> bool:
        runner = self.get(shortcut.id)
        if runner.busy:
            return False

        threading.Thread(
            target=runner.run, args=(shortcut, action), daemon=True
        ).start()

        return True

    def is_busy(self, shortcut_id: str) -> bool:
        with self._lock:
            runner = self._runners.get(shortcut_id)

        return bool(runner and runner.busy)

    def busy_ids(self) -> set[str]:
        with self._lock:
            return {i for i, r in self._runners.items() if r.busy}

    def state(self, shortcut_id: str) -> dict[str, Any]:
        runner = self.get(shortcut_id)

        return {"busy": runner.busy, "label": runner.label}

    def discard(self, shortcut_id: str) -> None:
        with self._lock:
            runner = self._runners.pop(shortcut_id, None)

        if runner:
            runner.cancel()
