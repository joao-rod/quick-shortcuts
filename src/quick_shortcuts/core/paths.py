from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from ..meta import APP_ID


def _xdg(var: str, fallback: str) -> Path:
    return Path(os.environ.get(var) or Path.home() / fallback)


def tilde(path: Path | str) -> str:
    home = str(Path.home())
    text = str(path)

    return (
        "~" + text[len(home) :]
        if text == home or text.startswith(home + os.sep)
        else text
    )


@dataclass(frozen=True)
class Paths:
    config_dir: Path
    data_dir: Path

    @classmethod
    def default(cls) -> Paths:
        return cls(
            config_dir=_xdg("XDG_CONFIG_HOME", ".config") / APP_ID,
            data_dir=_xdg("XDG_DATA_HOME", ".local/share") / APP_ID,
        )

    @property
    def catalog_file(self) -> Path:
        return self.config_dir / "shortcuts.json"

    @property
    def icons_dir(self) -> Path:
        return self.data_dir / "icons"
