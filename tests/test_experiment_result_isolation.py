"""Changing experiments must not reuse the previous experiment's result."""
import os
from pathlib import Path
import subprocess
import sys


def test_new_experiment_does_not_display_previous_result(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from PySide6.QtWidgets import QApplication
from education.experiment_runner import load_experiment_by_id
from education.experiments import get_experiment
from simulation.aircraft import Aircraft
from simulation.flight_mode import FlightMode
from simulation.simulator import Simulator
from ui.experiments_page import ExperimentsPage
app=QApplication([])
p=ExperimentsPage();p.show()
config=load_experiment_by_id(1)
aircraft=Aircraft(config['airspeed']);aircraft.mode=FlightMode(config['mode'])
sim=Simulator(config['mission'].waypoints,aircraft,config['wind_direction'],config['wind_speed'])
sim.start();sim.step_until_finished()
assert sim.finished
p._on_start_experiment(1)
p.experiment_run_requested.connect(lambda: p.set_simulator(sim))
p._current_step=next(i for i,s in enumerate(get_experiment(1).steps) if s.action=='run_sim')
p._on_action_clicked()
p._current_step=next(i for i,s in enumerate(get_experiment(1).steps) if s.action=='observe')
p._on_action_clicked()
assert not p.result_browser.isHidden()
p._on_start_experiment(2)
p._current_step=next(i for i,s in enumerate(get_experiment(2).steps) if s.action=='observe')
p._on_action_clicked()
assert p.result_browser.isHidden(), 'new experiment displayed previous result'
p.close()
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr


def test_old_flight_finishing_cannot_replace_new_experiment_result(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from PySide6.QtWidgets import QApplication
from education.experiments import get_experiment
from ui.main_window import MainWindow
app=QApplication([])
w=MainWindow();w.show();p=w._exp_page
p._on_start_experiment(1)
p._current_step=next(i for i,s in enumerate(get_experiment(1).steps) if s.action=='run_sim')
p._on_action_clicked()
old=w._simulator
assert old.running
p._on_start_experiment(2)
while old.running and old.step_count < 983:
    old.step()
if old.running:
    w._sim_tick()
p._current_step=next(i for i,s in enumerate(get_experiment(2).steps) if s.action=='observe')
p._on_action_clicked()
assert p.result_browser.isHidden(), 'late completion from old experiment replaced new result'
w.close()
w=MainWindow();w.show();p=w._exp_page
p._on_start_experiment(1)
p._current_step=next(i for i,s in enumerate(get_experiment(1).steps) if s.action=='run_sim')
p._on_action_clicked()
old=w._simulator
p._on_start_experiment(1)
while old.running and old.step_count < 983:
    old.step()
if old.running:
    w._sim_tick()
p._current_step=next(i for i,s in enumerate(get_experiment(1).steps) if s.action=='observe')
p._on_action_clicked()
assert p.result_browser.isHidden(), 'old run contaminated a new attempt of the same experiment'
w.close()
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr


def test_manual_flight_is_not_an_experiment_result(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from PySide6.QtWidgets import QApplication
from education.experiments import get_experiment
from ui.main_window import MainWindow
app = QApplication([])
w = MainWindow(); w.show(); p = w._exp_page
p._on_start_experiment(1)
for east, north in ((0, 0), (0, 20)):
    w._on_waypoint_add_requested(east, north)
w._on_start_sim()
sim = w._simulator
assert sim is not None and sim.running
assert p._simulator is not sim, 'manual flight was assigned to the experiment'
for _ in range(500):
    w._sim_tick()
    if sim.finished:
        break
assert sim.finished
p._current_step = next(i for i, step in enumerate(get_experiment(1).steps)
                       if step.action == 'observe')
p._on_action_clicked()
assert p.result_browser.isHidden(), 'manual flight result appeared as experiment analysis'
w.close()
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
