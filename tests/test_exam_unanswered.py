"""Blank numeric answers should remain unanswered in exams."""
import os
from pathlib import Path
import subprocess
import sys


def test_empty_numeric_answer_is_not_recorded_as_wrong(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from PySide6.QtWidgets import QApplication
from database import sqlite_manager as db
from education.exam import Exam
from education.questions import Question, QuestionType, KnowledgeType
from ui.learning_pages import ExamPage
app = QApplication([])
q = Question(id='blank', question_type=QuestionType.NUMERIC,
             knowledge_type=KnowledgeType.HEADING, difficulty='基础', stem='question', correct_answer=90)
p = ExamPage()
p._exam = Exam([q])
p._exam.start()
p._show_question(0)
p.num_input.setText('  ')
p._save_current()
assert p._exam.answers == [None], 'blank answer must be unanswered'
p._submit_exam()
assert p._exam.grade()['unanswered'] == 1
assert db.get_wrong_count() == 0, 'unanswered question must not enter wrong book'
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
