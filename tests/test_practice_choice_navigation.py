"""The practice page must not carry a choice into the next question."""
import os
from pathlib import Path
import subprocess
import sys


def test_new_practice_question_clears_previous_choice(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from PySide6.QtWidgets import QApplication
from education.questions import Question, QuestionType, KnowledgeType
from ui.quiz_pages import PracticePage
app = QApplication([])
def choice(id):
    return Question(id=id, question_type=QuestionType.SINGLE_CHOICE,
                    knowledge_type=KnowledgeType.WIND, difficulty='基础', stem=id,
                    correct_answer='A', options=['A', 'B'])
p = PracticePage()
p.show()
p.view_stack.setCurrentWidget(p.training_workspace)
p._qs = [choice('first'), choice('second')]
p._q_idx = 0
p._next_question()
p.opts[0].setChecked(True)
p._next_question()
assert p._current_q.id == 'second'
assert not any(rb.isChecked() for rb in p.opts), 'next question inherited the previous choice'
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
