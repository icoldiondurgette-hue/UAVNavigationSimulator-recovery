"""Exercise waypoint creation and flight controls through the recovered window."""
import os
import subprocess
import sys
from pathlib import Path

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_waypoints_wind_and_simulation_modes(tmp_path):
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM='offscreen', APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONPATH=str(RUNTIME), PYTHONIOENCODING='utf-8')
    script = '''
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow
app = QApplication([])
w = MainWindow()
w.show()
for e, n in [(0, 0), (0, 100), (100, 100)]:
    w._on_waypoint_add_requested(e, n)
assert len(w._mission.waypoints) == 3
assert [(p.east, p.north) for p in w._mission.waypoints] == [(0, 0), (0, 100), (100, 100)]
w.flight_control.spin_wind_dir.setValue(90)
w.flight_control.spin_wind_speed.setValue(5)
assert w._wind_direction == 90 and w._wind_speed == 5
for index in (0, 1):
    w.flight_control.cmb_mode.setCurrentIndex(index)
    w._on_start_sim()
    assert w._simulator is not None and w._simulator.running
    w._sim_tick()
    assert w._simulator.step_count > 0
    assert len(w._simulator.trajectory) >= 2
    w._on_pause_sim()
    w._on_reset_sim()
from education.experiment_runner import load_experiment_by_id
for experiment_id in range(1, 9):
    config = load_experiment_by_id(experiment_id)
    assert config is not None
    w._on_experiment_loaded(config)
    assert len(w._mission.waypoints) >= 2, experiment_id
w.close()
'''
    result = subprocess.run([sys.executable, '-c', script], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
