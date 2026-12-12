from __future__ import annotations

import base64
import mimetypes
import shutil
import uuid
from pathlib import Path

from .paths import Paths

IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".svg", ".ico")
MAX_SIZE = 256


class IconLibrary:
    """Copia (e reduz) imagens escolhidas pelo usuário para não depender do arquivo original."""

    def __init__(self, paths: Paths) -> None:
        self._dir = paths.icons_dir

    def path(self, filename: str) -> Path:
        return self._dir / Path(filename).name

    def import_image(self, source: str | Path) -> str:
        src = Path(source).expanduser()

        if src.suffix.lower() not in IMAGE_EXTENSIONS:
            raise ValueError("Formato de imagem não suportado.")

        if not src.is_file():
            raise FileNotFoundError(f"Arquivo não encontrado: {src}")

        self._dir.mkdir(parents=True, exist_ok=True)
        stem = uuid.uuid4().hex[:12]

        if src.suffix.lower() == ".svg":
            filename = f"{stem}.svg"
            shutil.copyfile(src, self.path(filename))

            return filename

        from qtpy.QtCore import Qt
        from qtpy.QtGui import QImage

        image = QImage(str(src))
        if image.isNull():
            raise ValueError("Não foi possível ler a imagem.")

        if image.width() > MAX_SIZE or image.height() > MAX_SIZE:
            image = image.scaled(
                MAX_SIZE,
                MAX_SIZE,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )

        filename = f"{stem}.png"
        if not image.save(str(self.path(filename)), "PNG"):
            raise OSError("Falha ao salvar a imagem.")

        return filename

    def data_uri(self, filename: str | None) -> str | None:
        if not filename:
            return None

        file = self.path(filename)
        try:
            raw = file.read_bytes()
        except OSError:
            return None

        mime = mimetypes.guess_type(file.name)[0] or "image/png"

        return f"data:{mime};base64,{base64.b64encode(raw).decode()}"

    def collect_garbage(self, keep: set[str]) -> None:
        if not self._dir.is_dir():
            return

        for file in self._dir.iterdir():
            if file.is_file() and file.name not in keep:
                file.unlink(missing_ok=True)
