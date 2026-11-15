"""Learning data must persist across separate application processes."""
import os
from pathlib import Path
import subprocess
import sys


def test_learning_records_survive_restart(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    scripts = [
        '''
from PySide6.QtWidgets import QApplication, QDoubleSpinBox
from education.questions import KnowledgeType
from database import sqlite_manager as db
from ui.main_window import MainWindow
app=QApplication([])
w=MainWindow();w.show();w._switch_page(7)
setting=w._pages.widget(7).findChild(QDoubleSpinBox)
assert setting is not None
setting.setValue(23.5)
w._switch_page(3)
p=w._practice_page
p._start_training(KnowledgeType.HEADING)
p.num_input.setText('999')
p._on_submit()
assert db.get_wrong_count()==1
w._switch_page(4)
exam=w._pages.widget(4)
exam._start_exam();exam._submit_exam()
assert db.get_practice_stats()['total']==1 and db.get_exam_count()==1
w.close()
''',
        '''
from PySide6.QtWidgets import QApplication, QDoubleSpinBox
from database import sqlite_manager as db
from ui.main_window import MainWindow
app=QApplication([])
w=MainWindow();w.show();w._switch_page(5)
assert w._aircraft.airspeed==23.5
assert w._pages.widget(7).findChild(QDoubleSpinBox).value()==23.5
assert db.get_wrong_count()==1 and db.get_exam_count()==1
assert w._wrong_book_page.table.rowCount()==1
w._wrong_book_page.table.cellWidget(0,4).click()
p=w._practice_page
p.num_input.setText('0');p._on_submit()
assert db.get_wrong_count()==0 and db.get_practice_stats()['total']==2
w.close()
''',
        '''
from PySide6.QtWidgets import QApplication
from database import sqlite_manager as db
from ui.main_window import MainWindow
app=QApplication([])
w=MainWindow();w.show();w._switch_page(6)
assert db.get_wrong_count()==0 and db.get_exam_count()==1
assert db.get_practice_stats()['total']==2
assert w._learning_records_page.table.rowCount()==3
assert '考试' in [w._learning_records_page.table.item(i,1).text() for i in range(3)]
w.close()
'''
    ]
    for script in scripts:
        result = subprocess.run([sys.executable, '-c', script], cwd=runtime, env=env,
                                capture_output=True, text=True, encoding='utf-8', timeout=30)
        assert result.returncode == 0, result.stdout + result.stderr
