"""Integration check of recovered Qt pages and isolated SQLite persistence."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "recovered_runtime"


def test_wrong_answer_appears_in_wrong_book_and_learning_records(tmp_path):
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM="offscreen", APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONPATH=str(RUNTIME), PYTHONIOENCODING="utf-8")
    script = """
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow
from education.questions import KnowledgeType
from database import sqlite_manager as db

app = QApplication([])
w = MainWindow()
w.show()
app.processEvents()
nav = {index: button for button, index in w._nav_buttons}
for index in range(9):
    nav[index].click()
    app.processEvents()
    assert w._pages.currentIndex() == index, index
nav[3].click()
p = w._practice_page
p.category_buttons[KnowledgeType.HEADING].click()
app.processEvents()
assert p._current_q is not None
assert p._current_q.knowledge_type == KnowledgeType.HEADING
p.num_input.setText('99999')
p._on_submit()
app.processEvents()
assert db.get_wrong_count() == 1
nav[5].click()
app.processEvents()
assert w._wrong_book_page.table.rowCount() == 1
assert w._wrong_book_page.table.item(0, 1).text() == '99999'
nav[6].click()
w._learning_records_page.refresh()
app.processEvents()
assert w._learning_records_page.table.rowCount() >= 1
assert '练习' in w._learning_records_page.table.item(0, 1).text()
nav[4].click()
exam = w._pages.widget(4)
exam._start_exam()
app.processEvents()
assert len(exam._exam.questions) == 10
exam._submit_exam()
app.processEvents()
assert exam._graded and '得分' in exam.result.toPlainText()
assert db.get_exam_count() == 1
nav[6].click()
w._learning_records_page.refresh()
assert any('考试' in w._learning_records_page.table.item(i, 1).text()
           for i in range(w._learning_records_page.table.rowCount()))
w.close()
"""
    result = subprocess.run([sys.executable, "-c", script], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
