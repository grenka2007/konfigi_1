from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from configuration import Journal
from shell import Shell
from vfs import FileSystem
import xml.etree.ElementTree as ET


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.image = Path(folder.name) / "disk.zip"
        with ZipFile(self.image, "w") as archive:
            archive.writestr("a/b/c/list", b"a\na\nb\na\n")
            archive.writestr("bytes", b"\xff")
        self.shell = Shell(FileSystem(self.image))

    def test_commands(self):
        run = self.shell.execute
        self.assertEqual(run("ls"), "a\nbytes")
        run("cd a/b/c")
        self.assertEqual(run("cat list list"), "a\na\nb\na\n" * 2)
        self.assertEqual(run("uniq list"), "a\nb\na\n")
        self.assertEqual(run("uniq -c list"), "2 a\n1 b\n1 a\n")
        run("cd ..")
        self.assertEqual(self.shell.cwd, "/a/b")
        run("cd")
        self.assertEqual(self.shell.cwd, "/")

    def test_delete_is_volatile(self):
        before = self.image.read_bytes()
        self.shell.execute("rm -r a")
        self.shell.execute("rm bytes")
        self.assertEqual(self.shell.execute("ls"), "")
        self.assertEqual(self.image.read_bytes(), before)
        self.assertIn("/bytes", FileSystem(self.image).nodes)

    def test_invalid_operations(self):
        for line in ["cat bytes", "rm a", "rm -r /", "cd bytes", "cat /",
                     "rm bytes missing", "ls bytes/..", "uniq", "rm"]:
            with self.subTest(line=line), self.assertRaises(ValueError):
                self.shell.execute(line)
        self.assertIn("/bytes", self.shell.fs.nodes)

    def test_invalid_archives(self):
        broken = self.image.with_suffix(".bad")
        with self.assertRaises(ValueError):
            FileSystem(broken)
        broken.write_bytes(b"invalid")
        with self.assertRaises(ValueError):
            FileSystem(broken)

    def test_xml(self):
        path = self.image.with_suffix(".xml")
        journal = Journal(path)
        journal.record("cat <x>", "Путь не найден")
        event = ET.parse(path).find("event")
        self.assertEqual(event.findtext("command"), "cat <x>")
        self.assertEqual(event.findtext("error"), "Путь не найден")
