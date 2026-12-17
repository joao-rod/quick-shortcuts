"""Modelos do catálogo de atalhos."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Any

DEFAULT_START = "docker compose up -d"
DEFAULT_STOP = "docker compose stop"
DEFAULT_STATUS = "docker compose ps --status running --quiet"
DEFAULT_LOGS = "docker compose logs --tail 100"

ICON_KINDS = ("builtin", "image")
HEX_COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")


def _pick(cls, data: dict[str, Any]) -> dict[str, Any]:
    known = {f.name for f in fields(cls)}
    return {k: v for k, v in (data or {}).items() if k in known}


def _clean(value: Any) -> str:
    return str(value or "").strip()


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "atalho"


@dataclass
class Icon:
    kind: str = "builtin"
    name: str = "box"
    color: str = "#3ddc97"
    file: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> Icon:
        return cls(**_pick(cls, data or {}))

    def errors(self) -> list[str]:
        errs = []
        if self.kind not in ICON_KINDS:
            errs.append("Tipo de ícone inválido.")
        if self.kind == "image" and not self.file:
            errs.append("Escolha uma imagem ou um ícone embutido.")
        if not HEX_COLOR.match(self.color or ""):
            errs.append("Cor do ícone inválida.")

        return errs


@dataclass
class Shortcut:
    id: str
    name: str
    workdir: str
    icon: Icon = field(default_factory=Icon)
    description: str = ""
    start_cmd: str = DEFAULT_START
    stop_cmd: str = DEFAULT_STOP
    status_cmd: str | None = None
    logs_cmd: str | None = None
    web_url: str = ""
    open_in_vscode: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Shortcut:
        values = _pick(cls, data)
        values["icon"] = Icon.from_dict(values.get("icon"))
        for key in (
            "name",
            "workdir",
            "description",
            "start_cmd",
            "stop_cmd",
            "web_url",
        ):
            if key in values:
                values[key] = _clean(values[key])

        for key in ("status_cmd", "logs_cmd"):
            values[key] = _clean(values.get(key)) or None

        values["open_in_vscode"] = bool(values.get("open_in_vscode"))

        values.setdefault("id", "")
        values.setdefault("name", "")
        values.setdefault("workdir", "")

        return cls(**values)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @property
    def cwd(self) -> Path:
        return Path(self.workdir).expanduser()

    @property
    def effective_status_cmd(self) -> str:
        return self.status_cmd or DEFAULT_STATUS

    @property
    def effective_logs_cmd(self) -> str:
        return self.logs_cmd or DEFAULT_LOGS

    def command(self, action: str) -> str:
        return {
            "start": self.start_cmd,
            "stop": self.stop_cmd,
            "logs": self.effective_logs_cmd,
        }[action]

    def errors(self) -> dict[str, str]:
        """Erros de validação por campo (vazio = válido)."""
        errs: dict[str, str] = {}

        if not self.name:
            errs["name"] = "Informe um nome."

        if not self.workdir:
            errs["workdir"] = "Informe o diretório do projeto."
        elif not self.cwd.is_dir():
            errs["workdir"] = "Diretório não encontrado."

        if not self.start_cmd:
            errs["start_cmd"] = "Informe o comando para iniciar."

        if not self.stop_cmd:
            errs["stop_cmd"] = "Informe o comando para parar."

        if self.web_url and not re.match(r"^https?://", self.web_url):
            errs["web_url"] = "Use um endereço http:// ou https://."

        icon_errs = self.icon.errors()
        if icon_errs:
            errs["icon"] = icon_errs[0]

        return errs


@dataclass
class Settings:
    close_to_tray: bool = True

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> Settings:
        return cls(**_pick(cls, data or {}))


@dataclass
class Catalog:
    VERSION = 1

    shortcuts: list[Shortcut] = field(default_factory=list)
    settings: Settings = field(default_factory=Settings)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Catalog:
        return cls(
            shortcuts=[Shortcut.from_dict(s) for s in data.get("shortcuts", [])],
            settings=Settings.from_dict(data.get("settings")),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.VERSION,
            "settings": asdict(self.settings),
            "shortcuts": [s.to_dict() for s in self.shortcuts],
        }

    def get(self, shortcut_id: str) -> Shortcut | None:
        return next((s for s in self.shortcuts if s.id == shortcut_id), None)

    def unique_id(self, name: str) -> str:
        base = slugify(name)
        taken = {s.id for s in self.shortcuts}
        candidate, n = base, 2

        while candidate in taken:
            candidate, n = f"{base}-{n}", n + 1

        return candidate
