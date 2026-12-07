import getpass
import socket
import tkinter as tk
from tkinter.scrolledtext import ScrolledText

from shell import Shell


class Terminal:
    def __init__(self, root, shell):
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
        try:
            output = self.shell.execute(line)
            if output:
                self.write(output.rstrip("\n"))
        except ValueError as error:
            self.write(f"Ошибка: {error}")
        if self.shell.closed:
            self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    Terminal(window, Shell())
    window.mainloop()
