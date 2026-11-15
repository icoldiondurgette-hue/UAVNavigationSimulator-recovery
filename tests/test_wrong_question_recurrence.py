"""An error can recur after the same question was marked mastered."""
import os
from pathlib import Path
import subprocess
import sys


def test_wrong_question_reappears_after_mastery(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8')
    code = '''
from database import sqlite_manager as db
from education.questions import Question, QuestionType, KnowledgeType
q = Question(id='test_recurrence', question_type=QuestionType.NUMERIC,
             knowledge_type=KnowledgeType.HEADING, difficulty='基础', stem='test', correct_answer=90)
db.save_wrong_question(q, '0')
first = db.get_wrong_questions()[0]
db.mark_mastered(first['id'])
assert db.get_wrong_count() == 0
db.save_wrong_question(q, '180')
rows = db.get_wrong_questions()
assert len(rows) == 1
assert rows[0]['id'] == first['id']
assert rows[0]['user_answer'] == '180'
assert rows[0]['wrong_count'] == 2
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
