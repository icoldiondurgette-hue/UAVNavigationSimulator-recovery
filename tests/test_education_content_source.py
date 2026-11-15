"""Compare reconstructed chapter navigation against released bytecode."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_chapter_content_matches_release(tmp_path):
    assert (RUNTIME / 'ui' / 'education_content.py').is_file(), 'Chapter controller not reconstructed'
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM='offscreen', PYTHONPATH=str(RUNTIME), APPDATA=str(tmp_path),
               LOCALAPPDATA=str(tmp_path), PYTHONIOENCODING='utf-8')
    code = '''
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication,QLabel,QPushButton,QFrame
from html import unescape
from ui.education_page import EducationPage as Recovered
import importlib.machinery, importlib.util, sys
name='ui._original_education_page';loader=importlib.machinery.SourcelessFileLoader(name,'ui/education_page.pyc')
spec=importlib.util.spec_from_loader(name,loader);old=importlib.util.module_from_spec(spec);sys.modules[name]=old;loader.exec_module(old)
EducationPage=old.EducationPage
app=QApplication([])
def exercise(cls):
    p=cls();out=[];signals=[];p.experiment_requested.connect(lambda:signals.append(True))
    tree=p.tree
    for i in range(tree.topLevelItemCount()):
        top=tree.topLevelItem(i)
        out.append((top.text(0),top.data(0,Qt.UserRole),[(top.child(j).text(0),top.child(j).data(0,Qt.UserRole)) for j in range(top.childCount())]))
        p._on_chapter_selected(top,None)
        cards=[]
        for j in range(p.card_layout.count()):
            w=p.card_layout.itemAt(j).widget()
            if w: cards.append((w.styleSheet(),[(unescape(x.text()),x.styleSheet(),x.wordWrap()) for x in w.findChildren(QLabel)]))
        out.append((p._current_chapter_id,p.graphics_stack.currentIndex(),p.lbl_demo_context.text(),p.lbl_demo_result.text(),cards))
        p.btn_open_experiments.click()
    return out,len(signals)
assert exercise(Recovered)==exercise(EducationPage)
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
