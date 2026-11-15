"""Verify practice-home shortcuts are connected to the main window."""
import os
from pathlib import Path
import subprocess
import sys


def test_practice_home_shortcuts_open_their_destination(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow
app = QApplication([])
w = MainWindow(); w.show()
p = w._practice_page
for button, expected in ((p.btn_open_exam, 4), (p.btn_open_wrong_book, 5),
                         (p.btn_open_records, 6)):
    w._pages.setCurrentIndex(3)
    button.click(); app.processEvents()
    assert w._pages.currentIndex() == expected, button.text()
w._pages.setCurrentIndex(3)
p.btn_start_training.click(); app.processEvents()
assert p.view_stack.currentWidget() is p.training_workspace
assert p._current_q is not None
p.btn_back_home.click()
assert p.view_stack.currentWidget() is p.learning_home
w.close()
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
