"""Verify archived practice methods against original release bytecode."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_preserved_practice_methods_match_release(tmp_path):
    assert (RUNTIME / 'ui' / 'practice_methods.py').is_file(), 'Practice methods not reconstructed'
    env=os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME),APPDATA=str(tmp_path),LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8',QT_QPA_PLATFORM='offscreen')
    code='''
import importlib.machinery,importlib.util,sys,types
from ui.practice_methods import PracticeMethodsMixin
name='ui._original_quiz_pages';loader=importlib.machinery.SourcelessFileLoader(name,'ui/quiz_pages.pyc')
spec=importlib.util.spec_from_loader(name,loader);old=importlib.util.module_from_spec(spec);sys.modules[name]=old;loader.exec_module(old)
def signature(code):
    values=[]
    for i,v in enumerate(code.co_consts):
        if isinstance(v,types.CodeType): values.append(signature(v))
        elif i==0 and isinstance(v,str): values.append('<possible-docstring>')
        else: values.append(v)
    return (code.co_name,code.co_code,code.co_names,code.co_varnames,code.co_argcount,code.co_kwonlyargcount,tuple(values))
for name in ('_show_learning_home','_on_filter','_filter_questions','_next_question','_on_hint','_on_submit','_set_feedback_visible'):
    assert signature(getattr(PracticeMethodsMixin,name).__code__)==signature(getattr(old.PracticePage,name).__code__),name
'''
    result=subprocess.run([sys.executable,'-c',code],cwd=RUNTIME,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr


def test_practice_page_uses_recovered_methods(tmp_path):
    env=os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME),APPDATA=str(tmp_path),LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8',QT_QPA_PLATFORM='offscreen')
    code='''
from ui.quiz_pages import PracticePage
from ui.practice_methods import PracticeMethodsMixin
from ui.practice_layout import PracticeLayoutMixin
assert issubclass(PracticePage,PracticeMethodsMixin)
assert issubclass(PracticePage,PracticeLayoutMixin)
assert PracticePage.__module__ == 'ui.quiz_pages'
import ui.quiz_pages as q
assert not hasattr(q, '_release')
'''
    result=subprocess.run([sys.executable,'-c',code],cwd=RUNTIME,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
