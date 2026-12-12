from __future__ import annotations

import argparse

from .meta import APP_DESCRIPTION, APP_NAME


class Cli:
    def __init__(self, argv: list[str] | None = None) -> None:
        self.args = self._parser().parse_args(argv)

    @staticmethod
    def _parser() -> argparse.ArgumentParser:
        p = argparse.ArgumentParser(
            prog="quick-shortcuts", description=f"{APP_NAME}: {APP_DESCRIPTION}."
        )

        g = p.add_mutually_exclusive_group()
        g.add_argument(
            "--install-desktop",
            action="store_true",
            help="cria o atalho no menu de aplicativos",
        )

        g.add_argument(
            "--uninstall-desktop",
            action="store_true",
            help="remove o atalho do menu de aplicativos",
        )

        p.add_argument(
            "--hidden",
            action="store_true",
            help="inicia só na bandeja, sem mostrar a janela",
        )

        return p

    def run(self) -> None:
        if self.args.install_desktop or self.args.uninstall_desktop:
            self._launcher_command()
            return

        from .application import Application

        Application(start_hidden=self.args.hidden).run()

    def _launcher_command(self) -> None:
        from .application import APP_ICON
        from .desktop.launcher import DesktopLauncher

        launcher = DesktopLauncher(APP_ICON)

        if self.args.install_desktop:
            for f in launcher.install():
                print(f"✓ Criado: {f}")
            print(f"Procure por “{APP_NAME}” no menu de aplicativos.")
        else:
            for f in launcher.uninstall():
                print(f"✓ Removido: {f}")
