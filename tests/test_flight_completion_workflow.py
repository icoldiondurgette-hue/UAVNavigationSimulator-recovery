"""Exercise a complete flight through the recovered main window."""
import os
from pathlib import Path
import subprocess
import sys


def test_flight_pause_resume_complete_and_reset(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow
app = QApplication([])
w = MainWindow()
for e, n in ((0, 0), (0, 20), (20, 20)):
    w._on_waypoint_add_requested(e, n)
for mode in (0, 1):
    w.flight_control.cmb_mode.setCurrentIndex(mode)
    w.flight_control.spin_wind_dir.setValue(90)
    w.flight_control.spin_wind_speed.setValue(2)
    w._on_start_sim()
    assert w._simulator.running and w._sim_timer.isActive()
    w._sim_tick()
    count = w._simulator.step_count
    w._on_pause_sim()
    assert not w._simulator.running and not w._sim_timer.isActive()
    w._sim_tick()
    assert w._simulator.step_count == count
    w._on_resume_sim()
    assert w._simulator.running and w._sim_timer.isActive()
    for _ in range(300):
        w._sim_tick()
        if w._simulator.finished:
            break
    assert w._simulator.finished and not w._simulator.running
    assert not w._sim_timer.isActive() and not w._sim_running
    assert w._simulator.current_wp_index == len(w._mission.waypoints) - 1
    assert w._aircraft.position == (20, 20)
    w._on_reset_sim()
    assert not w._simulator.running and not w._simulator.finished
    assert w._simulator.step_count == 0
w.close()
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
