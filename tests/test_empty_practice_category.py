"""Empty question categories must not crash or corrupt the current practice."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME=Path(__file__).resolve().parents[1]/'recovered_runtime'


def test_empty_category_warns_and_preserves_state(tmp_path):
    env=os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME),APPDATA=str(tmp_path),LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8',QT_QPA_PLATFORM='offscreen')
    code='''
from PySide6.QtWidgets import QApplication,QMessageBox
from education.questions import KnowledgeType,FIXED_QUESTIONS
from ui.quiz_pages import PracticePage
app=QApplication([]);messages=[]
QMessageBox.warning=lambda parent,title,text: messages.append((title,text))
p=PracticePage();p.show();app.processEvents()
assert not any(q['knowledge_type']==KnowledgeType.WAYPOINT.value for q in FIXED_QUESTIONS)
# Simulate the fallback question also being unavailable, without changing disk data.
FIXED_QUESTIONS[:]=[q for q in FIXED_QUESTIONS if q['id']!='fixed_037']
before=(p.view_stack.currentWidget(),p._current_q.id,p._filter_kt)
p.category_buttons[KnowledgeType.WAYPOINT].click();app.processEvents()
assert messages and '暂无' in messages[-1][1]
assert (p.view_stack.currentWidget(),p._current_q.id,p._filter_kt)==before
p.category_buttons[KnowledgeType.HEADING].click();app.processEvents()
assert p.view_stack.currentWidget() is p.training_workspace
before=(p._current_q.id,p._filter_kt,[b.isChecked() for b in p.btn_grp])
p.btn_grp[list(KnowledgeType).index(KnowledgeType.WAYPOINT)].click();app.processEvents()
assert len(messages)==2 and '暂无' in messages[-1][1]
assert (p._current_q.id,p._filter_kt,[b.isChecked() for b in p.btn_grp])==before
p.close()
'''
    result=subprocess.run([sys.executable,'-c',code],cwd=RUNTIME,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert result.returncode == 0,result.stdout+result.stderr
