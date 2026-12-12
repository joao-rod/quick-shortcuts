from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")


class Shell:
    ENV = {"COMPOSE_ANSI": "never", "COMPOSE_PROGRESS": "plain"}  # noqa: RUF012

    @classmethod
    def _env(cls) -> dict[str, str]:
        return {**os.environ, **cls.ENV}

    @classmethod
    def stream(cls, cmd: str, cwd: Path) -> subprocess.Popen:
        return subprocess.Popen(
            ["bash", "-c", cmd],
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            text=True,
            bufsize=1,
            start_new_session=True,
            env=cls._env(),
        )

    @classmethod
    def capture(
        cls, cmd: str, cwd: Path, timeout: float = 10
    ) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["bash", "-c", cmd],
            check=False,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout,
            stdin=subprocess.DEVNULL,
            env=cls._env(),
        )

    @staticmethod
    def clean(line: str) -> str:
        return ANSI_RE.sub("", line.rstrip("\r\n")).replace("\r", "")
