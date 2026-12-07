import argparse
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET


def parameters():
    parser = argparse.ArgumentParser(description="Эмулятор оболочки")
    parser.add_argument("--vfs", type=Path, help="ZIP-образ VFS")
    parser.add_argument("--log", type=Path, help="журнал XML")
    parser.add_argument("--script", type=Path, help="команды в UTF-8")
    return parser.parse_args()


class Journal:
    def __init__(self, path):
        self.path = path
        self.root = ET.Element("session")
        if path:
            self.save()

    def save(self):
        ET.ElementTree(self.root).write(
            self.path, encoding="utf-8", xml_declaration=True
        )

    def record(self, line, error):
        if self.path:
            stamp = datetime.now(timezone.utc).isoformat()
            event = ET.SubElement(self.root, "event", time=stamp)
            ET.SubElement(event, "command").text = line
            ET.SubElement(event, "error").text = error
            self.save()
