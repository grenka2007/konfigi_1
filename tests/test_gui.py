from pathlib import Path
from tempfile import TemporaryDirectory
import tkinter as tk
import unittest
import xml.etree.ElementTree as ET

from configuration import Journal
from main import Terminal, startup
from shell import Shell


class TerminalTests(unittest.TestCase):
    def test_script_and_keyboard(self):
        window = tk.Tk()
        window.withdraw()
        with TemporaryDirectory() as folder:
            log = Path(folder) / "log.xml"
            script = Path(folder) / "commands.txt"
            script.write_text("# comment\nunknown\nls\n", encoding="utf-8")
            terminal = Terminal(window, Shell(), Journal(log))
            startup(terminal, script)
            output = terminal.screen.get("1.0", "end")
            self.assertIn("Неизвестная команда", output)
            self.assertIn(terminal.user, window.title())
            terminal.entry.insert(0, "exit")
            terminal.submit()
            events = ET.parse(log).findall("event")
            self.assertEqual([e.findtext("command") for e in events],
                             ["unknown", "ls", "exit"])
