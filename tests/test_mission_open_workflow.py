"""Exercise example loading and a mission file round trip via the main window."""
import os
from pathlib import Path
import subprocess
import sys


def test_examples_and_round_trip(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen',
               MISSION_TARGET=str(tmp_path / 'saved.json'))
    code = '''
import os
from pathlib import Path
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox
from core.mission import Mission
from ui.main_window import MainWindow
app = QApplication([])
w = MainWindow()
errors = []
QMessageBox.critical = lambda *args: errors.append(args)
examples = sorted(Path('examples').glob('*.json'))
assert len(examples) == 8
for example in examples:
    expected = Mission.load(str(example))
    QFileDialog.getOpenFileName = lambda *args, path=str(example), **kwargs: (path, '')
    w._on_open_mission()
    assert not errors, (example, errors)
    assert w._mission.to_dict() == expected.to_dict(), example
    assert w._current_file == str(example)
target = os.environ['MISSION_TARGET']
w.flight_control.spin_wind_dir.setValue(90)
w.flight_control.spin_wind_speed.setValue(5)
w.flight_control.cmb_mode.setCurrentIndex(1)
w._current_file = target
w._on_save_mission()
saved = Mission.load(target)
assert saved.to_dict() == w._mission.to_dict()
assert saved.wind_direction == 90 and saved.wind_speed == 5
assert saved.flight_mode == 'track_hold'
QFileDialog.getOpenFileName = lambda *args, **kwargs: (target, '')
w._on_open_mission()
assert not errors
assert w._mission.to_dict() == saved.to_dict()
broken = str(Path(target).with_name('broken.json'))
Path(broken).write_text('{invalid json', encoding='utf-8')
QFileDialog.getOpenFileName = lambda *args, **kwargs: (broken, '')
w._on_open_mission()
assert len(errors) == 1
assert w._mission.to_dict() == saved.to_dict()
assert w._current_file == target
w.close()
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
