"""Compare reconstructed experiment-step control against release bytecode."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_experiment_step_control_matches_release(tmp_path):
    assert (RUNTIME / 'ui' / 'experiment_steps.py').is_file(), 'Step controller not reconstructed'
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM='offscreen', PYTHONPATH=str(RUNTIME), APPDATA=str(tmp_path),
               LOCALAPPDATA=str(tmp_path), PYTHONIOENCODING='utf-8')
    code = '''
from PySide6.QtWidgets import QApplication
from education.experiments import EXPERIMENTS
from types import SimpleNamespace
from ui.experiments_page import ExperimentsPage as Recovered
from ui.experiment_steps import ExperimentStepsMixin
import importlib.machinery, importlib.util, sys
name='ui._original_experiments_page';loader=importlib.machinery.SourcelessFileLoader(name,'ui/experiments_page.pyc')
spec=importlib.util.spec_from_loader(name,loader);old=importlib.util.module_from_spec(spec);sys.modules[name]=old;loader.exec_module(old)
ExperimentsPage=old.ExperimentsPage
app=QApplication([])
def snapshot(p):
    return (p._current_exp_id,p._current_step,p._stack.currentIndex(),p.lbl_exp_title.text(),p.lbl_objective.text(),
            p.progress.maximum(),p.progress.value(),p.lbl_step.text(),p.lbl_step_desc.text(),p.btn_action.text(),p.result_browser.isHidden())
def exercise(cls):
    p=cls(); out=[]; emitted=[]
    p.experiment_load_requested.connect(lambda c: emitted.append((c['mission'].to_dict(),c['wind_direction'],c['wind_speed'],c['airspeed'],c['mode'])))
    for exp in EXPERIMENTS:
        p._on_start_experiment(exp.exp_id); out.append(snapshot(p))
        for _ in exp.steps:
            p._on_action_clicked();out.append(snapshot(p));p._next_step();out.append(snapshot(p))
        p._prev_step();out.append(snapshot(p));p._go_to_list();out.append(snapshot(p))
    p._on_start_experiment(1);p._current_step=2;p._update_step_display()
    sim = SimpleNamespace(finished=True,aircraft=None,trajectory=[])
    if isinstance(p, Recovered):
        # Compare the step mixin itself; session binding is covered by integration tests.
        ExperimentStepsMixin.set_simulator(p, sim)
    else:
        p.set_simulator(sim)
    p._on_action_clicked();out.append((snapshot(p),p.result_browser.toPlainText()))
    p._on_start_experiment(-1);out.append(snapshot(p))
    return out,emitted
assert exercise(Recovered)==exercise(ExperimentsPage)
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
