"""Compare practice-home behavior with released bytecode."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_practice_home_controller_matches_release(tmp_path):
    assert (RUNTIME / 'ui' / 'practice_home.py').is_file(), 'Practice home controller not reconstructed'
    env=os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME),APPDATA=str(tmp_path),LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8',QT_QPA_PLATFORM='offscreen')
    code='''
from PySide6.QtWidgets import QApplication
from education.questions import KnowledgeType
import importlib.machinery,importlib.util,sys
name='ui._original_quiz_pages';loader=importlib.machinery.SourcelessFileLoader(name,'ui/quiz_pages.pyc')
spec=importlib.util.spec_from_loader(name,loader);_release=importlib.util.module_from_spec(spec);sys.modules[name]=_release;loader.exec_module(_release)
from ui.practice_home import PracticeHomeMixin
app=QApplication([])
class Recovered(PracticeHomeMixin,_release.PracticePage): pass
def exercise(cls):
    p=cls();out=[]; metric=p._make_progress_metric('测试')
    out.append((metric.text(),metric.alignment().value,metric.minimumHeight(),metric.styleSheet()))
    p._refresh_learning_home()
    out.append((p.lbl_progress_total.text(),p.lbl_progress_accuracy.text(),p.lbl_progress_wrong.text()))
    for kt in list(KnowledgeType)+[None]:
        try:
            p._start_training(kt)
        except IndexError:
            out.append(('empty',kt.value if kt else None));continue
        out.append((p.lbl_current_track.text(),p.view_stack.currentWidget() is p.training_workspace,
                    [b.isChecked() for b in p.btn_grp],p._current_q.id,p._q_idx))
    return out
assert exercise(Recovered)==exercise(_release.PracticePage)
'''
    result=subprocess.run([sys.executable,'-c',code],cwd=RUNTIME,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr


def test_home_controller_is_used_by_practice_page(tmp_path):
    env=os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME),APPDATA=str(tmp_path),LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8',QT_QPA_PLATFORM='offscreen')
    code='from ui.quiz_pages import PracticePage; from ui.practice_home import PracticeHomeMixin; assert issubclass(PracticePage, PracticeHomeMixin)'
    result=subprocess.run([sys.executable,'-c',code],cwd=RUNTIME,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
