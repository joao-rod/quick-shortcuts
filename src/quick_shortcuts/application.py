from __future__ import annotations

from pathlib import Path

from .meta import APP_ID, APP_NAME

PACKAGE_DIR = Path(__file__).parent
UI_INDEX = PACKAGE_DIR / "ui" / "index.html"
APP_ICON = PACKAGE_DIR / "assets" / "icon.svg"


class Application:
    WIDTH, HEIGHT = 900, 640
    MIN_SIZE = (620, 480)

    def __init__(self, start_hidden: bool = False) -> None:
        self._start_hidden = start_hidden

    def run(self) -> None:
        qt_app = self._create_qt_app()

        from .desktop.instance import SingleInstance

        instance = SingleInstance(APP_ID)

        if instance.notify_running():
            return

        import webview

        from .api import Api
        from .core.icons import IconLibrary
        from .core.paths import Paths
        from .core.store import Store
        from .desktop.bridge import UiBridge
        from .desktop.launcher import DesktopLauncher
        from .desktop.tray import Tray
        from .desktop.window import WindowController
        from .services.controller import ShortcutController
        from .services.events import EventBus
        from .services.runner import RunnerPool
        from .services.status import StatusMonitor

        paths = Paths.default()
        events = EventBus()
        icons = IconLibrary(paths)
        store = Store(paths, icons)
        runners = RunnerPool(events)
        monitor = StatusMonitor(store, runners, events)
        controller = ShortcutController(store, icons, runners, monitor, events)
        bridge = UiBridge(events)
        has_tray = Tray.available()
        hidden = self._start_hidden and has_tray

        api = Api(controller, bridge, DesktopLauncher(APP_ICON), has_tray)
        window = webview.create_window(
            APP_NAME,
            url=str(UI_INDEX),
            js_api=api,
            width=self.WIDTH,
            height=self.HEIGHT,
            min_size=self.MIN_SIZE,
            background_color="#0e1013",
            hidden=hidden,
        )

        api._attach(window)
        bridge.attach(window)

        win = WindowController(
            window,
            close_to_tray=lambda: has_tray and store.settings.close_to_tray,
            on_visibility=monitor.set_visible,
            visible=not hidden,
        )

        tray = None

        def quit_app() -> None:
            monitor.stop()

            if tray is not None:
                tray.hide()

            win.quit()

        if has_tray:
            tray = Tray(controller, win, APP_ICON, on_quit=quit_app)

        instance.listen(win.show)
        monitor.start()

        # http_server: serve a pasta ui/ localmente, permitindo módulos ES (import/export).
        webview.start(gui="qt", http_server=True, icon=str(APP_ICON))
        monitor.stop()
        del qt_app

    @staticmethod
    def _create_qt_app():
        # O pywebview reaproveita o QApplication existente; criá-lo antes permite definir
        # nome/WM_CLASS e montar bandeja e instância única na thread principal.
        import qtpy.QtWebEngineWidgets  # noqa: F401  (precisa vir antes do QApplication)
        from qtpy.QtGui import QIcon
        from qtpy.QtWidgets import QApplication

        app = QApplication.instance() or QApplication([APP_ID])
        app.setApplicationName(APP_ID)
        app.setDesktopFileName(APP_ID)
        app.setWindowIcon(QIcon(str(APP_ICON)))

        return app
