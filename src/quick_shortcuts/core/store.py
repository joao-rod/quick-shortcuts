from __future__ import annotations

import json
import os
import tempfile
import threading
from typing import Any

from .icons import IconLibrary
from .models import Catalog, Settings, Shortcut
from .paths import Paths


class ValidationError(Exception):
    def __init__(self, errors: dict[str, str]) -> None:
        super().__init__("Dados inválidos")
        self.errors = errors


class Store:
    def __init__(self, paths: Paths, icons: IconLibrary) -> None:
        self._paths = paths
        self._icons = icons
        self._lock = threading.RLock()
        self._pending_images: set[str] = set()
        self._catalog = self._load()

    @property
    def file(self):
        return self._paths.catalog_file

    def shortcuts(self) -> list[Shortcut]:
        with self._lock:
            return list(self._catalog.shortcuts)

    def get(self, shortcut_id: str) -> Shortcut | None:
        with self._lock:
            return self._catalog.get(shortcut_id)

    @property
    def settings(self) -> Settings:
        return self._catalog.settings

    def save_shortcut(self, data: dict[str, Any]) -> Shortcut:
        with self._lock:
            shortcut = Shortcut.from_dict(data)
            errors = shortcut.errors()

            if errors:
                raise ValidationError(errors)
            existing = self._catalog.get(shortcut.id) if shortcut.id else None

            if existing:
                index = self._catalog.shortcuts.index(existing)
                self._catalog.shortcuts[index] = shortcut
            else:
                shortcut.id = self._catalog.unique_id(shortcut.name)
                self._catalog.shortcuts.append(shortcut)

            self._persist()
            return shortcut

    def delete_shortcut(self, shortcut_id: str) -> bool:
        with self._lock:
            shortcut = self._catalog.get(shortcut_id)

            if not shortcut:
                return False

            self._catalog.shortcuts.remove(shortcut)
            self._persist()

            return True

    def update_settings(self, data: dict[str, Any]) -> Settings:
        with self._lock:
            merged = {**self._catalog.to_dict()["settings"], **(data or {})}
            self._catalog.settings = Settings.from_dict(merged)
            self._persist()

            return self._catalog.settings

    def _load(self) -> Catalog:
        try:
            return Catalog.from_dict(json.loads(self.file.read_text()))
        except FileNotFoundError:
            pass
        except (OSError, ValueError):
            self.file.replace(self.file.with_suffix(".json.bak"))

        return Catalog()

    def _persist(self) -> None:
        self.file.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(self._catalog.to_dict(), indent=2, ensure_ascii=False)

        fd, tmp = tempfile.mkstemp(
            dir=self.file.parent, prefix=".shortcuts-", suffix=".tmp"
        )

        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(payload + "\n")
            os.replace(tmp, self.file)
        except BaseException:
            os.unlink(tmp)
            raise

        self._collect_images()

    def _collect_images(self) -> None:
        keep = {
            s.icon.file
            for s in self._catalog.shortcuts
            if s.icon.kind == "image" and s.icon.file
        }

        self._icons.collect_garbage(keep | self._pending_images)

    def hold_image(self, filename: str) -> None:
        self._pending_images.add(filename)

    def release_images(self) -> None:
        with self._lock:
            self._pending_images.clear()
            self._collect_images()
