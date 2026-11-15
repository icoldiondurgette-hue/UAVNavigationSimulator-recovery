"""Exercise choice navigation in the real Qt examination page."""
import os
from pathlib import Path
import subprocess
import sys


def test_unanswered_choice_does_not_inherit_previous_answer(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from PySide6.QtWidgets import QApplication
from education.exam import Exam
from education.questions import Question, QuestionType, KnowledgeType
from ui.learning_pages import ExamPage
app = QApplication([])
def choice(id):
    return Question(id=id, question_type=QuestionType.SINGLE_CHOICE,
                    knowledge_type=KnowledgeType.WIND, difficulty='基础', stem=id,
                    correct_answer='A', options=['A', 'B'])
p = ExamPage()
p._exam = Exam([choice('first'), choice('second')])
p._exam.start()
p.cfg_stack.hide()
p.exam_w.show()
p.show()
app.processEvents()
p._show_question(0)
p.opts[0].setChecked(True)
p._next()
assert p._exam.answers[0] == 'A'
assert not any(rb.isChecked() for rb in p.opts), 'new question inherited the previous choice'
p._save_current()
assert p._exam.answers[1] is None
p._prev()
assert p.opts[0].isChecked(), 'returning must restore the saved answer'
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
