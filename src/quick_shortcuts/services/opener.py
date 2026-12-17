"""Abre o diretório de um atalho em programas externos (gerenciador de arquivos, VS Code)."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path


class OpenError(Exception):
    pass


class FolderOpener:
    @classmethod
    def file_manager(cls, folder: Path) -> None:
        cls._launch(["xdg-open", "."], folder, "xdg-open não encontrado no sistema.")

    @classmethod
    def vscode(cls, folder: Path) -> None:
        cls._launch(
            ["code", "."],
            folder,
            "Comando “code” não encontrado. O VS Code está instalado?",
        )

    @classmethod
    def _launch(cls, args: list[str], folder: Path, missing: str) -> None:
        if not folder.is_dir():
            raise OpenError(f"Diretório não encontrado: {folder}")

        env = cls._env()
        program = shutil.which(args[0], path=env.get("PATH"))
        if program is None:
            raise OpenError(missing)

        try:
            subprocess.Popen(
                [program, *args[1:]],
                cwd=folder,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
                env=env,
            )
        except OSError as exc:
            raise OpenError(f"Não foi possível abrir: {exc}") from exc

    @staticmethod
    def _env() -> dict[str, str]:
        """Ambiente sem o virtualenv deste app (ativado pelo `uv run`), para que os
        terminais do VS Code não o herdem."""
        env = dict(os.environ)
        venv = env.pop("VIRTUAL_ENV", None)

        if venv and "PATH" in env:
            venv_bin = os.path.join(venv, "bin")
            env["PATH"] = os.pathsep.join(
                p for p in env["PATH"].split(os.pathsep) if p != venv_bin
            )

        return env
