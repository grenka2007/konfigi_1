import os
import shlex
import re


class Shell:
    def __init__(self, fs=None):
        self.fs = fs
        self.cwd = "/"
        self.closed = False
        self.commands = {"ls": self.stub, "cd": self.stub, "exit": self.exit}

    def execute(self, line):
        words = shlex.split(line)
        if not words:
            return ""
        name, *args = words
        if name not in self.commands:
            raise ValueError(f"Неизвестная команда: {name}")
        args = [re.sub(r"\$(\w+)|\$\{(\w+)\}", self.expand, a) for a in args]
        return self.commands[name](name, args)

    @staticmethod
    def expand(match):
        return os.environ.get(match[1] or match[2], "")

    @staticmethod
    def stub(name, args):
        if len(args) > 1:
            raise ValueError(f"Использование: {name} [путь]")
        return " ".join([name, *args])

    def exit(self, name, args):
        if args:
            raise ValueError("Использование: exit")
        self.closed = True
        return ""
