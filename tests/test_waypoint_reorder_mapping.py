"""Reordering must keep the map lookup aligned with the mission list."""
import os
from pathlib import Path
import subprocess
import sys


def test_reorder_keeps_scene_mapping_consistent(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow
app = QApplication([])
w = MainWindow()
for east in (0, 100, 200):
    w._on_waypoint_add_requested(east, 0)
def check():
    for wp in w._mission.waypoints:
        item = w.map_scene.get_waypoint_item(wp.id)
        assert item is not None and item.waypoint is wp, (wp.id, wp.east)
w._on_move_up(2)
assert [wp.east for wp in w._mission.waypoints] == [0, 200, 100]
check()
w._on_move_down(1)
assert [wp.east for wp in w._mission.waypoints] == [0, 100, 200]
check()
w.close()
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr


def test_undo_add_after_reorder_removes_added_waypoint(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow
app = QApplication([])
w = MainWindow()
for east in (0, 100, 200):
    w._on_waypoint_add_requested(east, 0)
w._on_move_up(2)
assert [wp.east for wp in w._mission.waypoints] == [0, 200, 100]
w._on_undo()
assert [wp.east for wp in w._mission.waypoints] == [0, 100], 'undo removed a different waypoint'
w._on_redo()
assert [wp.east for wp in w._mission.waypoints] == [0, 100, 200]
assert [wp.id for wp in w._mission.waypoints] == [0, 1, 2], 'redo introduced duplicate IDs'
for wp in w._mission.waypoints:
    assert w.map_scene.get_waypoint_item(wp.id).waypoint is wp
w.close()
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr


def test_edit_delete_and_restore_after_reorder(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow
app = QApplication([])
w = MainWindow()
for east in (0, 100, 200):
    w._on_waypoint_add_requested(east, 0)
w._on_move_up(2)
w._on_list_selection(1)
assert w._selected_wp_id == 1
w._on_property_coords_changed(1, 250, 50)
assert [(p.east, p.north) for p in w._mission.waypoints] == [(0, 0), (250, 50), (100, 0)]
w._on_undo()
assert [(p.east, p.north) for p in w._mission.waypoints] == [(0, 0), (200, 0), (100, 0)]
w._on_redo()
assert [(p.east, p.north) for p in w._mission.waypoints] == [(0, 0), (250, 50), (100, 0)]
w._on_delete_waypoint(1)
assert [p.east for p in w._mission.waypoints] == [0, 100]
w._on_undo()
assert [p.east for p in w._mission.waypoints] == [0, 250, 100]
assert all(w.map_scene.get_waypoint_item(p.id).waypoint is p for p in w._mission.waypoints)
w.close()
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
