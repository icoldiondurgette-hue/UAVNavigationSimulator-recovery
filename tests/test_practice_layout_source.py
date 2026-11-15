"""Compare reconstructed practice-page layout to the released interface."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_practice_layout_matches_release(tmp_path):
    assert (RUNTIME / 'ui' / 'practice_layout.py').is_file(), 'Practice layout not reconstructed'
    env=os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME),APPDATA=str(tmp_path),LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8',QT_QPA_PLATFORM='offscreen')
    code='''
from PySide6.QtWidgets import QApplication,QLabel,QPushButton,QLineEdit,QTextBrowser,QSplitter,QScrollArea
import importlib.machinery,importlib.util,sys
name='ui._original_quiz_pages';loader=importlib.machinery.SourcelessFileLoader(name,'ui/quiz_pages.pyc')
spec=importlib.util.spec_from_loader(name,loader);_release=importlib.util.module_from_spec(spec);sys.modules[name]=_release;loader.exec_module(_release)
from ui.practice_layout import PracticeLayoutMixin
app=QApplication([])
class Recovered(PracticeLayoutMixin,_release.PracticePage): pass
def exercise(cls):
    p=cls();out=[];signals=[]
    out.append([(x.text(),x.styleSheet(),x.wordWrap(),x.font().family(),x.font().pointSize()) for x in p.findChildren(QLabel)])
    out.append([(x.text(),x.styleSheet(),x.isCheckable()) for x in p.findChildren(QPushButton)])
    out.append((p.stem.minimumHeight(),p.stem.maximumHeight(),p.num_input.placeholderText(),p.figure.maximumWidth(),p.view_stack.count()))
    p.exam_requested.connect(lambda:signals.append('exam'));p.wrong_book_requested.connect(lambda:signals.append('wrong'));p.records_requested.connect(lambda:signals.append('records'))
    p.btn_open_exam.click();p.btn_open_wrong_book.click();p.btn_open_records.click();out.append(signals)
    p.category_buttons[next(iter(p.category_buttons))].click();out.append((p.lbl_current_track.text(),p.view_stack.currentWidget() is p.training_workspace))
    p.btn_back_home.click();out.append(p.view_stack.currentWidget() is p.learning_home)
    return out
assert exercise(Recovered)==exercise(_release.PracticePage)
'''
    result=subprocess.run([sys.executable,'-c',code],cwd=RUNTIME,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
