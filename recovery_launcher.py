"""Entry point for the reconstructed hybrid runtime, not the original build."""
import os
from pathlib import Path
import runpy
import sys

# The sourceless Qt modules need the same DLL search directories as a normal
# PySide6 installation. Keep handles alive for the entire process lifetime.
_dll_handles = []
if getattr(sys, 'frozen', False):
    for name in ('PySide6', 'shiboken6'):
        folder = Path(sys._MEIPASS) / name
        if folder.is_dir():
            _dll_handles.append(os.add_dll_directory(str(folder)))

# Explicit imports allow PyInstaller to discover the GUI and numeric runtimes.
from PySide6 import QtCore, QtGui, QtWidgets
import numpy
import sqlite3


def main():
    base = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))
    runtime = base / 'recovered_runtime'
    sys.path.insert(0, str(runtime))
    runpy.run_path(str(runtime / 'main.py'), run_name='__main__')


if __name__ == '__main__':
    main()
