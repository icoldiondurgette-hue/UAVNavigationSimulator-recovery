"""Experiment run actions must start the loaded simulation."""
import os
from pathlib import Path
import subprocess
import sys


def test_experiment_run_action_starts_simulation(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from PySide6.QtWidgets import QApplication
from education.experiments import EXPERIMENTS
from ui.main_window import MainWindow
app = QApplication([])
w = MainWindow()
w.show()
p = w._exp_page
for exp in EXPERIMENTS:
    p._on_start_experiment(exp.exp_id)
    load = next((i for i,s in enumerate(exp.steps) if s.action == 'set_param'), None)
    if load is not None:
        p._current_step = load
        p._update_step_display()
        p.btn_action.click()
        assert not w._sim_running, 'load-only action should not start a simulation'
    run = next(i for i,s in enumerate(exp.steps) if s.action == 'run_sim')
    p._current_step = run
    p._update_step_display()
    p.btn_action.click()
    assert w._simulator is not None and w._simulator.running, exp.exp_id
    assert w._sim_running and w._sim_timer.isActive()
    assert w._pages.currentIndex() == 0
    w._sim_tick()
    assert w._simulator.step_count > 0
    w._on_reset_sim()
w.close()
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
