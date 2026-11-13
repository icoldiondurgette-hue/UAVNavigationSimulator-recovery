"""Recover Python 3.13 bytecode from a user-supplied original PyInstaller EXE.

This preserves compiled code, not the original editable source code.
"""
import argparse
import importlib.util
import marshal
from pathlib import Path

from PyInstaller.archive.readers import CArchiveReader


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("exe", type=Path)
    parser.add_argument("--output", type=Path, default=Path("recovered_runtime"))
    args = parser.parse_args()
    archive = CArchiveReader(str(args.exe))
    modules = archive.open_embedded_archive("PYZ.pyz")
    allowed = {"algorithms", "core", "database", "education", "simulation", "ui", "utils"}
    header = importlib.util.MAGIC_NUMBER + bytes(12)
    for name, (kind, _, _) in modules.toc.items():
        if name.split(".")[0] not in allowed:
            continue
        path = args.output.joinpath(*name.split("."))
        path = path / "__init__.pyc" if kind == 1 else path.with_suffix(".pyc")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(header + marshal.dumps(modules.extract(name)))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "main.pyc").write_bytes(header + archive.extract("main"))
    print(f"Recovered compiled modules into {args.output}; Python {importlib.util.MAGIC_NUMBER.hex()}")


if __name__ == "__main__":
    main()
