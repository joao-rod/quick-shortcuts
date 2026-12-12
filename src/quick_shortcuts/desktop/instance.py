from __future__ import annotations

from collections.abc import Callable

from qtpy.QtNetwork import QLocalServer, QLocalSocket


class SingleInstance:
    def __init__(self, key: str) -> None:
        self._key = key
        self._server: QLocalServer | None = None

    def notify_running(self) -> bool:
        sock = QLocalSocket()
        sock.connectToServer(self._key)

        if not sock.waitForConnected(300):
            return False

        sock.write(b"show")
        sock.waitForBytesWritten(300)
        sock.disconnectFromServer()

        return True

    def listen(self, on_activate: Callable[[], None]) -> None:
        QLocalServer.removeServer(self._key)
        self._server = QLocalServer()
        self._server.listen(self._key)

        def accept() -> None:
            conn = self._server.nextPendingConnection()

            if conn is not None:
                conn.disconnectFromServer()

            on_activate()

        self._server.newConnection.connect(accept)
