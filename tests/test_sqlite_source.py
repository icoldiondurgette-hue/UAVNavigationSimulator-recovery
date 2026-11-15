"""Compare the reconstructed database module with the released bytecode."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / 'recovered_runtime'


def test_sqlite_source_matches_released_database_behavior(tmp_path):
    assert (RUNTIME / 'database' / 'sqlite_manager.py').is_file(), 'Editable database source not yet reconstructed'
    script = r'''
import importlib.util, json, os, pathlib, sqlite3, sys
from education.questions import FIXED_QUESTIONS, Question
module_path = pathlib.Path(os.environ['DB_MODULE'])
spec = importlib.util.spec_from_file_location('comparison_db', module_path)
db = importlib.util.module_from_spec(spec)
spec.loader.exec_module(db)
db.init_database()
q = Question.from_dict(FIXED_QUESTIONS[0])
initial = dict(stats=db.get_practice_stats(), wrong_count=db.get_wrong_count(), exams=db.get_exam_count())
q.params = {'east': 10, 'north': 20}
db.save_practice(q, 'bad', False, 2.5)
db.save_practice(q, q.correct_answer, True, 1.5)
db.save_wrong_question(q, 'bad')
db.save_wrong_question(q, 'again')
wrong = db.get_wrong_questions()
exam_id = db.save_exam(1, 1, 0, 100.0, 4.0, [dict(question=q, user_answer=q.correct_answer, is_correct=True)])
conn = db.get_connection()
tables = {r[0]: r[1] for r in conn.execute("SELECT name, sql FROM sqlite_master WHERE type IN ('table', 'index') AND name NOT LIKE 'sqlite_%' ORDER BY name")}
detail = dict(conn.execute('SELECT * FROM exam_details WHERE exam_id=?', (exam_id,)).fetchone())
conn.close()
out = dict(initial=initial, tables=tables, practice_stats=db.get_practice_stats(), recent=db.get_recent_practice(),
           wrong=wrong, filtered=db.get_wrong_questions(kt=q.knowledge_type.value),
           difficulty_filtered=db.get_wrong_questions(difficulty=q.difficulty),
           exams=db.get_exam_records(), exam_count=db.get_exam_count(), detail=detail,
           key=db._question_key(q))
db.mark_mastered(wrong[0]['id'])
out['after_mastered'] = db.get_wrong_count()
def clean(value):
    if isinstance(value, dict):
        # Recovered version deliberately stores the latest wrong answer; the
        # release retained the first. Dedicated tests cover the new behavior.
        ignored = ('timestamp', 'created_at', 'last_wrong_time')
        return {k: clean(v) for k, v in value.items()
                if k not in ignored and not (k == 'user_answer' and 'wrong_count' in value)}
    if isinstance(value, list):
        return [clean(v) for v in value]
    return value
print(json.dumps(clean(out), sort_keys=True, ensure_ascii=False))
'''
    outputs = []
    for extension in ('pyc', 'py'):
        env = os.environ.copy()
        env.update(PYTHONPATH=str(RUNTIME), PYTHONIOENCODING='utf-8',
                   APPDATA=str(tmp_path / extension),
                   DB_MODULE=str(RUNTIME / 'database' / f'sqlite_manager.{extension}'))
        result = subprocess.run([sys.executable, '-c', script], env=env, cwd=RUNTIME,
                                capture_output=True, text=True, encoding='utf-8', timeout=30)
        assert result.returncode == 0, result.stderr
        outputs.append(result.stdout)
    assert outputs[0] == outputs[1]
