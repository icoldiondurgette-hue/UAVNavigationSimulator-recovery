"""Wrong-book retry must present the question before marking it mastered."""
import os
from pathlib import Path
import subprocess
import sys


def test_retry_requires_a_correct_answer(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from PySide6.QtWidgets import QApplication
from education.questions import Question, QuestionType, KnowledgeType
from database import sqlite_manager as db
from ui.main_window import MainWindow
app = QApplication([])
q = Question(id='retry_test', question_type=QuestionType.NUMERIC,
             knowledge_type=KnowledgeType.HEADING, difficulty='基础', stem='Retry test', correct_answer=90)
db.save_wrong_question(q, '0')
w = MainWindow()
w.show()
w._switch_page(5)
app.processEvents()
w._wrong_book_page.table.cellWidget(0, 4).click()
app.processEvents()
assert db.get_wrong_count() == 1, 'opening retry must not mark the question mastered'
assert w._pages.currentIndex() == 3, 'retry should open practice'
p = w._practice_page
assert p._current_q.id == q.id
p.num_input.setText('10')
p._on_submit()
assert db.get_wrong_count() == 1, 'incorrect retry must stay in wrong book'
p.num_input.setText('90')
p._on_submit()
assert db.get_wrong_count() == 0, 'correct retry should mark the question mastered'
w._switch_page(5)
assert w._wrong_book_page.table.rowCount() == 0
q2 = Question(id='retry_choice', question_type=QuestionType.SINGLE_CHOICE,
              knowledge_type=KnowledgeType.WIND, difficulty='基础', stem='Choice retry',
              correct_answer='A', options=['A', 'B'])
db.save_wrong_question(q2, 'B')
w._wrong_book_page.refresh()
w._wrong_book_page.table.cellWidget(0, 4).click()
app.processEvents()
assert p._current_q.id == q2.id
p.opts[1].setChecked(True)
p._on_submit()
assert db.get_wrong_count() == 1
p.opts[0].setChecked(True)
p._on_submit()
assert db.get_wrong_count() == 0
w.close()
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
