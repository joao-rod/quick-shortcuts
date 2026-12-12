from __future__ import annotations

from typing import Any

from ..core.icons import IconLibrary
from ..core.models import Shortcut
from ..core.store import Store
from .events import EventBus
from .runner import ACTION_LABELS, RunnerPool
from .status import RUNNING, StatusMonitor


class ShortcutController:
    def __init__(
        self,
        store: Store,
        icons: IconLibrary,
        runners: RunnerPool,
        monitor: StatusMonitor,
        events: EventBus,
    ) -> None:
        self.store = store
        self.icons = icons
        self.runners = runners
        self.monitor = monitor
        self.events = events

    def view(self, shortcut: Shortcut) -> dict[str, Any]:
        data = shortcut.to_dict()
        data["icon"]["src"] = (
            self.icons.data_uri(shortcut.icon.file)
            if shortcut.icon.kind == "image"
            else None
        )

        data["status"] = self.monitor.status(shortcut.id)
        data.update(self.runners.state(shortcut.id))

        return data

    def views(self) -> list[dict[str, Any]]:
        return [self.view(s) for s in self.store.shortcuts()]

    def run(self, shortcut_id: str, action: str) -> bool:
        shortcut = self.store.get(shortcut_id)
        if shortcut is None or action not in ACTION_LABELS:
            return False

        return self.runners.run_async(shortcut, action)

    def running(self) -> list[Shortcut]:
        statuses = self.monitor.snapshot()

        return [s for s in self.store.shortcuts() if statuses.get(s.id) == RUNNING]

    def stop_all(self) -> int:
        return sum(1 for s in self.running() if self.runners.run_async(s, "stop"))

    def save(self, data: dict[str, Any]) -> Shortcut:
        shortcut = self.store.save_shortcut(data)
        self.store.release_images()
        self.events.emit("catalog")

        return shortcut

    def delete(self, shortcut_id: str) -> bool:
        if self.runners.is_busy(shortcut_id):
            raise RuntimeError(
                "Aguarde o comando em execução terminar antes de excluir."
            )

        removed = self.store.delete_shortcut(shortcut_id)
        if removed:
            self.runners.discard(shortcut_id)
            self.events.emit("catalog")

        return removed
