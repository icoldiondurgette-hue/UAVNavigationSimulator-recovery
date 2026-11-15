"""Runtime bridge around the released main window with targeted fixes.

The original main_window.pyc remains required; this is not a full source recovery.
"""
import importlib.machinery
import importlib.util
from pathlib import Path
import sys

_name = 'ui._release_main_window'
_loader = importlib.machinery.SourcelessFileLoader(_name, str(Path(__file__).with_suffix('.pyc')))
_spec = importlib.util.spec_from_loader(_name, _loader)
_release = importlib.util.module_from_spec(_spec)
sys.modules[_name] = _release
_loader.exec_module(_release)

for _key, _value in vars(_release).items():
    if not _key.startswith('_'):
        globals()[_key] = _value


class MainWindow(_release.MainWindow):
    def _on_save_mission(self):
        if self._current_file:
            self._save_to_file(self._current_file)
        else:
            self._on_save_as_mission()
