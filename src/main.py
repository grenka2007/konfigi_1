import getpass
import socket
import tkinter as tk
from tkinter.scrolledtext import ScrolledText

from configuration import Journal, parameters
from shell import Shell
from vfs import FileSystem


class Terminal:
    def __init__(self, root, shell, journal):
        self.journal = journal
        self.root = root
        self.shell = shell
        self.user = f"{getpass.getuser()}@{socket.gethostname()}"
        root.title(f"Эмулятор - [{self.user}]")
        self.screen = ScrolledText(root, width=80, height=24, state="disabled")
        self.screen.pack(fill="both", expand=True)
        self.entry = tk.Entry(root)
        self.entry.pack(fill="x")
        self.entry.bind("<Return>", self.submit)
        self.entry.focus_set()

    def write(self, text):
        self.screen.configure(state="normal")
        self.screen.insert("end", text + "\n")
        self.screen.see("end")
        self.screen.configure(state="disabled")

    def submit(self, event=None):
        line = self.entry.get()
        self.entry.delete(0, "end")
        self.run(line)

    def run(self, line):
        self.write(f"{self.user}:{self.shell.cwd}$ {line}")
        problem = ""
        try:
            output = self.shell.execute(line)
            if output:
                self.write(output.rstrip("\n"))
        except ValueError as error:
            problem = str(error)
            self.write(f"Ошибка: {problem}")
        try:
            self.journal.record(line, problem)
        except OSError as error:
            self.write(f"Ошибка записи журнала: {error}")
        if self.shell.closed:
            self.root.destroy()


def startup(app, path):
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeError) as error:
        app.write(f"Ошибка чтения скрипта: {error}")
        return
    for line in lines:
        if line.strip() and not line.lstrip().startswith("#"):
            app.run(line)
            if app.shell.closed:
                break


def validate_journal(options):
    if options.log:
        for path in (options.vfs, options.script):
            if path and same_path(options.log, path):
                raise ValueError("Для журнала нужен отдельный файл")


def same_path(left, right):
    return (left.resolve() == right.resolve()
            or (left.exists() and right.exists() and left.samefile(right)))


def main():
    options = parameters()
    window = tk.Tk()
    try:
        validate_journal(options)
        shell = Shell(FileSystem(options.vfs))
        journal = Journal(options.log)
    except (OSError, ValueError) as error:
        from tkinter import messagebox
        window.withdraw()
        messagebox.showerror("Ошибка запуска", str(error), parent=window)
        window.destroy()
        return
    app = Terminal(window, shell, journal)
    for name, value in vars(options).items():
        app.write(f"{name} = {value}")
    if options.script:
        window.after_idle(startup, app, options.script)
    window.mainloop()


if __name__ == "__main__":
    main()
