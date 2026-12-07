import base64
from parser import arguments
import posixpath
from itertools import groupby

from vfs import FileSystem


class Shell:
    def __init__(self, fs=None):
        self.fs = fs or FileSystem()
        self.cwd = "/"
        self.closed = False
        self.commands = {
            "ls": self.ls, "cd": self.cd, "cat": self.cat,
            "uniq": self.uniq, "rm": self.rm, "exit": self.exit,
        }

    def execute(self, line):
        words = arguments(line)
        if not words:
            return ""
        name, *args = words
        if name not in self.commands:
            raise ValueError(f"Неизвестная команда: {name}")
        return self.commands[name](name, args)

    def target(self, name, args, default):
        if args[1:]:
            raise ValueError(f"Использование: {name} [путь]")
        return self.fs.resolve(self.cwd, args[0] if args else default)

    def ls(self, name, args):
        path = self.target(name, args, self.cwd)
        if self.fs.nodes[path] is not None:
            return posixpath.basename(path)
        children = [posixpath.basename(p) for p in self.fs.nodes
                    if p != path and posixpath.dirname(p) == path]
        return "\n".join(sorted(children))

    def cd(self, name, args):
        path = self.target(name, args, "/")
        if self.fs.nodes[path] is not None:
            raise ValueError(f"Не каталог: {path}")
        self.cwd = path
        return ""

    def read(self, name):
        path = self.fs.resolve(self.cwd, name)
        data = self.fs.nodes[path]
        if data is None:
            raise ValueError(f"Это каталог: {path}")
        try:
            return base64.b64decode(data).decode("utf-8")
        except UnicodeDecodeError as error:
            raise ValueError(f"Файл не в UTF-8: {path}") from error

    def cat(self, name, args):
        if not args:
            raise ValueError("Использование: cat файл [файл ...]")
        return "".join(self.read(arg) for arg in args)

    def uniq(self, name, args):
        count = args[:1] == ["-c"]
        paths = args[1:] if count else args
        if not paths or paths[1:]:
            raise ValueError("Использование: uniq [-c] файл")
        lines = self.read(paths[0]).splitlines()
        result = []
        for line, group in groupby(lines):
            prefix = f"{sum(1 for _ in group)} " if count else ""
            result.append(prefix + line + "\n")
        return "".join(result)

    def rm(self, name, args):
        recursive = args[:1] == ["-r"]
        names = args[1:] if recursive else args
        if not names:
            raise ValueError("Использование: rm [-r] путь [путь ...]")
        targets = {self.removable(arg, recursive) for arg in names}
        for path in list(self.fs.nodes):
            if any(path == t or path.startswith(t + "/") for t in targets):
                del self.fs.nodes[path]
        return ""

    def removable(self, arg, recursive):
        path = self.fs.resolve(self.cwd, arg)
        if path == self.cwd or self.cwd.startswith(path.rstrip("/") + "/"):
            raise ValueError(f"Защищённый каталог: {path}")
        if self.fs.nodes[path] is None and not recursive:
            raise ValueError(f"Для удаления каталога нужен -r: {path}")
        return path

    def exit(self, name, args):
        if args:
            raise ValueError("Использование: exit")
        self.closed = True
        return ""
