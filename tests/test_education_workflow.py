"""Exercise teaching chapters and their main-window navigation."""
import os
from pathlib import Path
import subprocess
import sys


def test_chapters_interactive_examples_and_experiment_navigation(tmp_path):
    runtime = Path(__file__).resolve().parents[1] / 'recovered_runtime'
    env = os.environ.copy()
    env.update(PYTHONPATH=str(runtime), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8', QT_QPA_PLATFORM='offscreen')
    code = '''
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow
app = QApplication([])
w = MainWindow(); w.show()
p = w._pages.widget(1); w._pages.setCurrentIndex(1)
chapters = ('heading', 'track', 'heading_vs_track', 'wind_direction',
            'wind_effects', 'velocity_triangle', 'drift_and_correction')
assert p.tree.topLevelItemCount() == len(chapters)
for i, expected in enumerate(chapters):
    p.tree.setCurrentItem(p.tree.topLevelItem(i)); app.processEvents()
    assert p._current_chapter_id == expected
    assert p.lbl_demo_result.text()
p.tree.setCurrentItem(p.tree.topLevelItem(0))
p.spin_e1.setValue(0); p.spin_n1.setValue(0)
p.spin_e2.setValue(100); p.spin_n2.setValue(0); app.processEvents()
assert '90.0' in p.lbl_demo_result.text()
p.tree.setCurrentItem(p.tree.topLevelItem(6))
p.spin_hvt_heading.setValue(0); p.spin_hvt_track.setValue(338); app.processEvents()
assert '-22.0' in p.lbl_demo_result.text()
p.btn_open_experiments_quick.click(); app.processEvents()
assert w._pages.currentIndex() == 2
w.close()
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=runtime, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
