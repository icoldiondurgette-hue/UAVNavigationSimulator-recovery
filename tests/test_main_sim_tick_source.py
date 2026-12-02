"""Compare rebuilt main-window simulation update against release."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME=Path(__file__).resolve().parents[1]/'recovered_runtime'


def test_sim_tick_matches_release(tmp_path):
    assert (RUNTIME/'ui'/'main_sim_tick.py').is_file(), 'Simulation tick not reconstructed'
    env=os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME),APPDATA=str(tmp_path),LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8',QT_QPA_PLATFORM='offscreen')
    code='''
from PySide6.QtWidgets import QApplication
import importlib.machinery, importlib.util, sys
from ui.main_window import MainWindow
app=QApplication([])
_name='ui._release_main_window_test'
_loader=importlib.machinery.SourcelessFileLoader(_name,'ui/main_window.pyc')
_spec=importlib.util.spec_from_loader(_name,_loader)
_release=importlib.util.module_from_spec(_spec);sys.modules[_name]=_release;_loader.exec_module(_release)
def exercise(cls):
    w=cls();out=[];w._sim_tick()
    for e,n in [(0,0),(0,8)]:w._on_waypoint_add_requested(e,n)
    for speed,wind in [(1,0),(3,5)]:
        w._on_wind_changed(90,wind);w._on_speed_changed(speed);w._on_start_sim()
        for _ in range(15):
            w._sim_tick()
            out.append((w._simulator.step_count,w._simulator.finished,w._sim_running,w._sim_timer.isActive(),
                        round(w._aircraft.position_east,6),round(w._aircraft.position_north,6),
                        round(w.aircraft_item.pos().x(),6),round(w.aircraft_item.pos().y(),6),
                        len(w._simulator.trajectory),len(w.map_scene._track_items),len(w.map_scene._vector_items)))
        w._on_reset_sim()
    w.close();return out
assert exercise(MainWindow)==exercise(_release.MainWindow)
'''
    result=subprocess.run([sys.executable,'-c',code],cwd=RUNTIME,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert result.returncode==0,result.stdout+result.stderr
