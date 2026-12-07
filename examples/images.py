from pathlib import Path
from zipfile import ZipFile


def generate(folder):
    folder.mkdir(exist_ok=True)
    files = {"colors.txt": "red\nred\nblue\nred\n", "note.txt": "Привет!\n"}
    deep = {**files, "a/b/c/book.txt": "Глава 1\n", "icon.bin": b"\xff\x00"}
    for kind, entries in [("minimal", {}), ("files", files), ("deep", deep)]:
        with ZipFile(folder / f"{kind}.zip", "w") as archive:
            for name, value in entries.items():
                archive.writestr(name, value)


if __name__ == "__main__":
    generate(Path(".demo"))
