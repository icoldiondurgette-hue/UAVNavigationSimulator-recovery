"""The waypoint entry should use the existing self-contained question."""
import os
from pathlib import Path
import subprocess
import sys


def test_waypoint_entry_uses_existing_question_without_changing_bank(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
import copy
from PySide6.QtWidgets import QApplication, QMessageBox
from education.questions import FIXED_QUESTIONS, KnowledgeType
from ui.quiz_pages import PracticePage
app = QApplication([])
original = copy.deepcopy(FIXED_QUESTIONS)
messages = []
QMessageBox.warning = lambda *args: messages.append(args)
p = PracticePage()
p.show()
p.category_buttons[KnowledgeType.WAYPOINT].click()
app.processEvents()
assert not messages, 'dedicated waypoint questions should be available'
assert p.view_stack.currentWidget() is p.training_workspace
assert p._current_q.knowledge_type == KnowledgeType.WAYPOINT
assert p._current_q.id == 'fixed_045'
assert FIXED_QUESTIONS == original
p.num_input.setText('350')
p._on_submit()
assert '回答正确' in p.feedback.toPlainText()
p._start_training(KnowledgeType.HEADING)
p.btn_grp[list(KnowledgeType).index(KnowledgeType.WAYPOINT)].click()
assert p._current_q.knowledge_type == KnowledgeType.WAYPOINT
assert FIXED_QUESTIONS == original
p.close()
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
