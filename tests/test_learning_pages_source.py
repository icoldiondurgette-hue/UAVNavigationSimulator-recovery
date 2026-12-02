"""Verify preserved learning-page source fragments against release bytecode."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_preserved_learning_page_methods_match_release(tmp_path):
    assert (RUNTIME / 'ui' / 'learning_pages.py').is_file(), 'Learning page sources not recovered'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
import inspect,types,importlib.util,importlib.machinery,sys
from ui import learning_pages as recovered
name='ui._original_quiz_pages';loader=importlib.machinery.SourcelessFileLoader(name,'ui/quiz_pages.pyc')
spec=importlib.util.spec_from_loader(name,loader);original=importlib.util.module_from_spec(spec);sys.modules[name]=original;loader.exec_module(original)
def signature(code):
    constants=[]
    for idx,v in enumerate(code.co_consts):
        if isinstance(v,types.CodeType): constants.append(signature(v))
        elif idx==0 and isinstance(v,str): constants.append('<possible-docstring>')
        else: constants.append(v)
    return (code.co_name,code.co_code,code.co_names,code.co_varnames,code.co_argcount,code.co_kwonlyargcount,tuple(constants))
for name in ('ExamPage','WrongBookPage','LearningRecordsPage'):
    old,new=getattr(original,name),getattr(recovered,name)
    methods=[n for n,v in vars(old).items() if inspect.isfunction(v)]
    assert methods
    for n in methods:
        # Intentional behavior fixes have separate integration tests.
        if (name, n) in (('ExamPage', '__init__'), ('ExamPage', '_start_exam'), ('ExamPage', '_submit_exam'), ('ExamPage', '_show_question'), ('ExamPage', '_save_current'), ('WrongBookPage', 'refresh'), ('LearningRecordsPage', '__init__')): continue
        assert signature(getattr(old,n).__code__)==signature(getattr(new,n).__code__), (name,n)
'''
    result=subprocess.run([sys.executable,'-c',code],cwd=RUNTIME,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr


def test_quiz_page_uses_recovered_learning_classes(tmp_path):
    env = os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from ui import quiz_pages, learning_pages
assert quiz_pages.ExamPage is learning_pages.ExamPage
assert quiz_pages.WrongBookPage is learning_pages.WrongBookPage
assert quiz_pages.LearningRecordsPage is learning_pages.LearningRecordsPage
'''
    result=subprocess.run([sys.executable,'-c',code],cwd=RUNTIME,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
