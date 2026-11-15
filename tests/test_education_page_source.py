"""Compare rebuilt teaching page with the released bytecode."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_education_page_matches_release(tmp_path):
    assert (RUNTIME / 'ui' / 'education_page.py').is_file(), 'Teaching page not reconstructed'
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM='offscreen', PYTHONPATH=str(RUNTIME), APPDATA=str(tmp_path),
               LOCALAPPDATA=str(tmp_path), PYTHONIOENCODING='utf-8')
    code = '''
import importlib.machinery,importlib.util,sys
from PySide6.QtWidgets import QApplication,QDoubleSpinBox,QGroupBox,QLabel,QSplitter
from ui.education_page import EducationPage as Recovered
name='ui._original_education_page';loader=importlib.machinery.SourcelessFileLoader(name,'ui/education_page.pyc')
spec=importlib.util.spec_from_loader(name,loader);old=importlib.util.module_from_spec(spec);sys.modules[name]=old;loader.exec_module(old)
app=QApplication([])
def exercise(cls):
    p=cls();out=[p.styleSheet(),p.tree.headerItem().text(0),p.tree.minimumWidth(),p.card_scroll.minimumWidth(),p.graphics_stack.count()]; signals=[]
    p.experiment_requested.connect(lambda:signals.append(1))
    out.append([(s.minimum(),s.maximum(),s.value(),s.decimals()) for s in p.findChildren(QDoubleSpinBox)])
    out.append([g.title() for g in p.findChildren(QGroupBox)])
    out.append([(x.text(),x.styleSheet(),x.wordWrap()) for x in p.findChildren(QLabel) if x.text() in ('知识教学中心','课程导航 · 教学画布 · 交互演示','交互演示')])
    p.btn_open_experiments_quick.click()
    for i in range(p.tree.topLevelItemCount()):
        p.tree.setCurrentItem(p.tree.topLevelItem(i));app.processEvents()
        out.append((p._current_chapter_id,p.graphics_stack.currentIndex(),p.lbl_demo_context.text(),p.lbl_demo_result.text()))
        p.btn_open_experiments.click()
    return out,len(signals)
assert exercise(Recovered)==exercise(old.EducationPage)
'''
    result=subprocess.run([sys.executable,'-c',code],cwd=RUNTIME,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
