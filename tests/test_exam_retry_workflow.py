"""Exam results should support a fresh exam without duplicating history."""
import os
from pathlib import Path
import subprocess
import sys


def test_retry_preserves_history_and_resets_exam(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from PySide6.QtWidgets import QApplication
from database import sqlite_manager as db
from ui.learning_pages import ExamPage
app = QApplication([])
p = ExamPage()
p.show()
p.cmb_time.setCurrentText('10分钟')
p._start_exam()
assert p._timer.isActive() and p._remaining == 600
assert '10:00' in p.lbl_timer.text()
first = p._exam
p._submit_exam()
assert db.get_exam_count() == 1
p._submit_exam()
assert db.get_exam_count() == 1, 'duplicate submission wrote another record'
assert p.btn_retry_exam.isVisible()
p.btn_retry_exam.click()
assert p.cfg_stack.isVisible() and not p.result.isVisible()
assert db.get_exam_count() == 1
p.cmb_time.setCurrentText('不限时')
p._start_exam()
assert p._exam is not first and all(a is None for a in p._exam.answers)
assert not p._timer.isActive() and p.lbl_timer.text() == '不限时'
p._submit_exam()
assert db.get_exam_count() == 2
p.close()
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
