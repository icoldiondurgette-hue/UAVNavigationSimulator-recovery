"""Practice persistence closes real SQLite connections on success and failure."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


@pytest.mark.parametrize('mode', ['success', 'execute_error', 'commit_error'])
def test_practice_connection_is_closed(tmp_path, mode):
    env = os.environ.copy()
    env.update(APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONPATH=str(RUNTIME), PYTHONIOENCODING='utf-8',
               PRACTICE_FAILURE_MODE=mode)
    code = """
import os
from contextlib import closing
from pathlib import Path
import sqlite3
from database import sqlite_manager as db
from education.questions import Question, FIXED_QUESTIONS

mode = os.environ['PRACTICE_FAILURE_MODE']
question = Question.from_dict(FIXED_QUESTIONS[0])
if mode == 'execute_error':
    connection = sqlite3.connect(Path(db.DB_PATH).as_uri() + '?mode=ro', uri=True)
else:
    connection = sqlite3.connect(db.DB_PATH)
if mode == 'commit_error':
    connection.execute('PRAGMA foreign_keys=ON')
    connection.executescript('''
        CREATE TABLE cleanup_parent (id INTEGER PRIMARY KEY);
        CREATE TABLE cleanup_child (parent_id INTEGER REFERENCES cleanup_parent(id)
                                    DEFERRABLE INITIALLY DEFERRED);
    ''')
    connection.execute('INSERT INTO cleanup_child VALUES (123)')
db.get_connection = lambda: connection
assert db.save_practice(question, 'answer', False, 1.0) is None
try:
    connection.execute('SELECT 1')
except sqlite3.ProgrammingError:
    pass
else:
    raise AssertionError('Practice connection remained open: ' + mode)
with closing(sqlite3.connect(db.DB_PATH)) as check:
    count = check.execute('SELECT COUNT(*) FROM practice_records').fetchone()[0]
    assert count == (1 if mode == 'success' else 0), count
"""
    result = subprocess.run([sys.executable, '-c', code], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30,
                            check=False)
    assert result.returncode == 0, result.stdout + result.stderr
    if mode == 'success':
        assert not result.stderr
    else:
        assert '[WARN] save_practice failed:' in result.stderr
