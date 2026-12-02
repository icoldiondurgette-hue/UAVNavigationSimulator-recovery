"""Verify pure-source MainWindow, hardened SQLite cleanup, waypoint bank, and CSV exports."""
import csv
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_pure_source_main_window_and_exports(tmp_path):
    env = os.environ.copy()
    env.update(
        QT_QPA_PLATFORM='offscreen',
        APPDATA=str(tmp_path),
        LOCALAPPDATA=str(tmp_path),
        PYTHONPATH=str(RUNTIME),
        PYTHONIOENCODING='utf-8',
    )
    code = """
import csv
from PySide6.QtWidgets import QApplication, QMessageBox
import ui.main_window as mw_mod
from ui.main_window import MainWindow
from education.questions import Question, FIXED_QUESTIONS
from database import sqlite_manager as db

assert not hasattr(mw_mod, '_release'), 'MainWindow should no longer load main_window.pyc'
app = QApplication([])
QMessageBox.information = lambda *a, **k: None
QMessageBox.warning = lambda *a, **k: None
QMessageBox.critical = lambda *a, **k: None

w = MainWindow()
w.show()
for e, n in [(0, 0), (0, 60), (60, 60)]:
    w._on_waypoint_add_requested(e, n)
w._apply_wind_config(90, 4, 10, 'track_hold')
w._on_start_sim()
for _ in range(10):
    w._sim_tick()
traj_path = w._on_export_trajectory_csv()
assert traj_path is not None and traj_path.is_file()
with open(traj_path, encoding='utf-8-sig') as fh:
    rows = list(csv.reader(fh))
assert rows[0][0] == '采样序号' and len(rows) > 5

q = Question.from_dict(FIXED_QUESTIONS[-1])
db.save_practice(q, True, True, 4.5)
w._switch_page(6)
rec_path = w._learning_records_page._export_records_csv()
assert rec_path is not None and rec_path.is_file()
with open(rec_path, encoding='utf-8-sig') as fh:
    rec_rows = list(csv.reader(fh))
assert rec_rows[0] == ['时间', '类型', '题数', '正确率', '用时']
assert len(rec_rows) >= 2
w.close()
"""
    result = subprocess.run(
        [sys.executable, '-c', code],
        cwd=RUNTIME,
        env=env,
        capture_output=True,
        text=True,
        encoding='utf-8',
        timeout=30,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_sqlite_other_entrypoints_close_connections_on_failure(tmp_path):
    env = os.environ.copy()
    env.update(
        APPDATA=str(tmp_path),
        LOCALAPPDATA=str(tmp_path),
        PYTHONPATH=str(RUNTIME),
        PYTHONIOENCODING='utf-8',
    )
    code = """
from pathlib import Path
import sqlite3
from database import sqlite_manager as db
from education.questions import Question, FIXED_QUESTIONS

q = Question.from_dict(FIXED_QUESTIONS[0])

def make_ro():
    conn = sqlite3.connect(Path(db.DB_PATH).as_uri() + '?mode=ro', uri=True)
    conn.row_factory = sqlite3.Row
    return conn

for label, fn in [
    ('save_exam', lambda: db.save_exam(1, 1, 0, 100.0, 5.0, [{'question': q, 'user_answer': '0', 'is_correct': True}])),
    ('save_wrong_question', lambda: db.save_wrong_question(q, '999')),
    ('mark_mastered', lambda: db.mark_mastered(1)),
]:
    ro_conn = make_ro()
    db.get_connection = lambda c=ro_conn: c
    try:
        fn()
    except sqlite3.OperationalError:
        pass
    else:
        raise AssertionError(f'{label} unexpectedly succeeded on read-only DB')
    try:
        ro_conn.execute('SELECT 1')
    except sqlite3.ProgrammingError:
        pass
    else:
        raise AssertionError(f'{label} leaked open SQLite connection')
"""
    result = subprocess.run(
        [sys.executable, '-c', code],
        cwd=RUNTIME,
        env=env,
        capture_output=True,
        text=True,
        encoding='utf-8',
        timeout=30,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_clear_mission_button_clears_all_waypoints(tmp_path):
    env = os.environ.copy()
    env.update(
        QT_QPA_PLATFORM='offscreen',
        APPDATA=str(tmp_path),
        LOCALAPPDATA=str(tmp_path),
        PYTHONPATH=str(RUNTIME),
        PYTHONIOENCODING='utf-8',
    )
    code = """
from PySide6.QtWidgets import QApplication, QMessageBox
from ui.main_window import MainWindow

app = QApplication([])
w = MainWindow()
w.show()
for e, n in [(0, 0), (100, 120), (200, 60)]:
    w._on_waypoint_add_requested(e, n)
assert len(w._mission.waypoints) == 3
assert w.sidebar.waypoint_list.list_widget.count() == 3

# Clicking No preserves waypoints
QMessageBox.question = lambda *a, **k: QMessageBox.No
w.sidebar.waypoint_list.btn_clear.click()
app.processEvents()
assert len(w._mission.waypoints) == 3

# Clicking Yes clears mission, list, scene items, routes, and resets next id
QMessageBox.question = lambda *a, **k: QMessageBox.Yes
w.sidebar.waypoint_list.btn_clear.click()
app.processEvents()
assert len(w._mission.waypoints) == 0
assert w.sidebar.waypoint_list.list_widget.count() == 0
assert len(w.map_scene.get_all_waypoint_items()) == 0
assert len(w.map_scene._route_lines) == 0
assert w._next_wp_id == 0
w.close()
"""
    result = subprocess.run(
        [sys.executable, '-c', code],
        cwd=RUNTIME,
        env=env,
        capture_output=True,
        text=True,
        encoding='utf-8',
        timeout=30,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
