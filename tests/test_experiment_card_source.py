"""Compare reconstructed experiment cards with the released interface."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_experiment_card_matches_release(tmp_path):
    assert (RUNTIME / 'ui' / 'experiment_card.py').is_file(), 'Experiment card source not reconstructed'
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM='offscreen', PYTHONPATH=str(RUNTIME), APPDATA=str(tmp_path),
               LOCALAPPDATA=str(tmp_path), PYTHONIOENCODING='utf-8')
    code = '''
from PySide6.QtWidgets import QApplication, QLabel, QPushButton
from education.experiments import EXPERIMENTS
import importlib.machinery, importlib.util, sys
name='ui._original_experiments_page';loader=importlib.machinery.SourcelessFileLoader(name,'ui/experiments_page.pyc')
spec=importlib.util.spec_from_loader(name,loader);old=importlib.util.module_from_spec(spec);sys.modules[name]=old;loader.exec_module(old)
Original=old.ExperimentCard
from ui.experiment_card import ExperimentCard as Recovered
app=QApplication([])
def exercise(cls, exp):
    card=cls(exp); events=[]; card.start_clicked.connect(events.append)
    labels=[(x.text(),x.styleSheet(),x.wordWrap(),x.font().family(),x.font().pointSize(),x.font().weight().value) for x in card.findChildren(QLabel)]
    buttons=card.findChildren(QPushButton)
    button_data=[(b.text(),b.objectName()) for b in buttons]
    buttons[0].click()
    return (card.objectName(),card.styleSheet(),card.layout().spacing(),labels,button_data,events)
for exp in EXPERIMENTS:
    assert exercise(Original,exp)==exercise(Recovered,exp)
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
