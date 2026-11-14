"""Compare the reconstructed experiment page with the release bytecode."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_experiment_page_matches_release(tmp_path):
    assert (RUNTIME / 'ui' / 'experiments_page.py').is_file(), 'Experiment page not reconstructed'
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM='offscreen', PYTHONPATH=str(RUNTIME), APPDATA=str(tmp_path),
               LOCALAPPDATA=str(tmp_path), PYTHONIOENCODING='utf-8')
    code = '''
import importlib.machinery, importlib.util, sys
from PySide6.QtWidgets import QApplication,QLabel,QPushButton,QScrollArea,QProgressBar,QTextBrowser
from ui.experiments_page import ExperimentsPage as Recovered
name='ui._original_experiments_page';loader=importlib.machinery.SourcelessFileLoader(name,'ui/experiments_page.pyc')
spec=importlib.util.spec_from_loader(name,loader);old=importlib.util.module_from_spec(spec);sys.modules[name]=old;loader.exec_module(old)
app=QApplication([])
def exercise(cls):
    page=cls();out=[];calls=[]
    page.experiment_load_requested.connect(lambda c: calls.append((c['mission'].to_dict(),c['wind_direction'],c['wind_speed'],c['airspeed'],c['mode'])))
    for x in page.findChildren(QLabel):
        out.append(('label',x.text(),x.styleSheet(),x.wordWrap(),x.font().family(),x.font().pointSize(),x.font().weight().value))
    for x in page.findChildren(QPushButton): out.append(('button',x.text(),x.objectName()))
    out.append(('scroll',[(x.widgetResizable()) for x in page.findChildren(QScrollArea)]))
    out.append(('progress',page.progress.styleSheet(),page.result_browser.maximumHeight(),page._stack.count()))
    for button in [x for x in page.findChildren(QPushButton) if x.objectName()=='btnStartExp' and x.text().startswith('▶')]:
        button.click()
        out.append(('selected',page._current_exp_id,page._stack.currentIndex(),page.lbl_step.text()))
        page.btn_action.click();page.btn_next.click();out.append(('next',page.lbl_step.text(),page.btn_action.text()))
        page.btn_prev.click();page.btn_back_list.click()
    return out,calls
assert exercise(Recovered)==exercise(old.ExperimentsPage)
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
