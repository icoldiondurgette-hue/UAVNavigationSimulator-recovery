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
    def __init__(self):
        super().__init__()
        self._wrong_book_page.retry_requested.connect(self._start_wrong_review)
        self._exp_page.experiment_run_requested.connect(self._on_start_sim)

    def _start_wrong_review(self, row_id, question_data):
        self._practice_page.start_wrong_review(row_id, question_data)
        self._switch_page(3)

    def _on_move_up(self, waypoint_id):
        waypoint = self._find_waypoint(waypoint_id)
        if waypoint is not None and self._find_waypoint_index(waypoint_id) > 0:
            super()._on_move_up(waypoint_id)
            self._rebuild_scene()
            self._on_waypoint_selected(waypoint.id)

    def _on_move_down(self, waypoint_id):
        waypoint = self._find_waypoint(waypoint_id)
        index = self._find_waypoint_index(waypoint_id)
        if waypoint is not None and 0 <= index < len(self._mission) - 1:
            super()._on_move_down(waypoint_id)
            self._rebuild_scene()
            self._on_waypoint_selected(waypoint.id)

    def _on_save_mission(self):
        if self._current_file:
            self._save_to_file(self._current_file)
        else:
            self._on_save_as_mission()
