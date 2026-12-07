import base64
import posixpath
from zipfile import BadZipFile, ZipFile


class FileSystem:
    """Путь указывает на каталог (None) или содержимое в base64."""

    def __init__(self, path=None):
        self.nodes = {"/": None}
        if path is not None:
            try:
                with ZipFile(path) as archive:
                    for member in archive.infolist():
                        self.add_member(archive, member)
            except (OSError, BadZipFile, RuntimeError, EOFError) as error:
                raise ValueError(f"Ошибка загрузки VFS: {error}") from error

    def add_member(self, archive, member):
        parts = member.filename.rstrip("/").split("/")
        if any(p in {"", ".", ".."} or "\\" in p for p in parts):
            raise ValueError(f"Некорректный путь в ZIP: {member.filename}")
        path = ""
        for part in parts[:-1]:
            path += "/" + part
            self.directory(path)
        path += "/" + parts[-1]
        if member.is_dir():
            self.directory(path)
        elif path in self.nodes:
            raise ValueError(f"Конфликт имён в ZIP: {path}")
        else:
            self.nodes[path] = base64.b64encode(archive.read(member))

    def directory(self, path):
        if self.nodes.setdefault(path, None) is not None:
            raise ValueError(f"Ожидался каталог: {path}")

    def resolve(self, cwd, name):
        path = "/"
        parts = name.split("/") if name.startswith("/") else (
            cwd.split("/") + name.split("/")
        )
        for part in parts:
            if self.nodes[path] is not None:
                raise ValueError(f"Не каталог: {path}")
            if part == "..":
                path = posixpath.dirname(path)
            elif part not in {"", "."}:
                path = posixpath.join(path, part)
                if path not in self.nodes:
                    raise ValueError(f"Путь не найден: {path}")
        return path
