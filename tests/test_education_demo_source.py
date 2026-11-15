"""Compare reconstructed education demo control with release bytecode."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_education_demo_controller_matches_release(tmp_path):
    assert (RUNTIME / 'ui' / 'education_demo.py').is_file(), 'Demo source not reconstructed'
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM='offscreen', PYTHONPATH=str(RUNTIME), APPDATA=str(tmp_path),
               LOCALAPPDATA=str(tmp_path), PYTHONIOENCODING='utf-8')
    code = '''
from PySide6.QtWidgets import QApplication
from ui.education_page import EducationPage as Recovered
import importlib.machinery, importlib.util, sys
name='ui._original_education_page';loader=importlib.machinery.SourcelessFileLoader(name,'ui/education_page.pyc')
spec=importlib.util.spec_from_loader(name,loader);old=importlib.util.module_from_spec(spec);sys.modules[name]=old;loader.exec_module(old)
EducationPage=old.EducationPage
app=QApplication([])
def exercise(cls):
    p=cls();out=[]
    out.append([p._chapter_number(x) for x in ('heading','track','heading_vs_track','wind_direction','wind_effects','velocity_triangle','drift_and_correction','missing')])
    for idx, values, method in [
      (0, {'spin_e1':-20,'spin_n1':15,'spin_e2':80,'spin_n2':-30}, '_update_heading_graphic'),
      (1, {'spin_wind_direction':225,'spin_wind_speed':7}, '_update_wind_graphic'),
      (2, {'spin_as':15,'spin_hd':45,'spin_wd':90,'spin_ws':4}, '_update_triangle_graphic'),
      (3, {'spin_hvt_heading':355,'spin_hvt_track':5,'spin_hvt_wind':90,'spin_hvt_speed':4}, '_update_heading_track_graphic')]:
        p.graphics_stack.setCurrentIndex(idx)
        for k,v in values.items(): getattr(p,k).setValue(v)
        getattr(p,method)();out.append(p.lbl_demo_result.text())
    return out
assert exercise(Recovered)==exercise(EducationPage)
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
