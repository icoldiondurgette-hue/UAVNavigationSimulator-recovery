"""Compare reconstructed main-window simulation controls with release."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_simulation_controls_match_release(tmp_path):
    assert (RUNTIME / 'ui' / 'main_sim_controls.py').is_file(), 'Simulation controls not reconstructed'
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
    w=cls();out=[]
    for e,n in [(0,0),(0,100),(100,100)]:w._on_waypoint_add_requested(e,n)
    def snap():
        return (w._wind_direction,w._wind_speed,w._aircraft.airspeed,w._aircraft.mode.value,
                w._sim_running,w._sim_timer.isActive(),w.aircraft_item.isVisible(),
                [(tag, item.line().x1(),item.line().y1(),item.line().x2(),item.line().y2()) for tag,item in w.map_scene._track_items],
                w._simulator.running if w._simulator else None)
    for mode in ('heading_hold','track_hold'):
        w._apply_wind_config(90,5,12,mode);out.append(snap())
        w._on_start_sim();out.append(snap());w._on_pause_sim();out.append(snap())
        w._on_resume_sim();out.append(snap());w._on_reset_sim();out.append(snap())
    w._on_speed_changed(4);w._on_wind_changed(180,3);out.append((w._sim_speed,w._wind_direction,w._wind_speed))
    w.close();return out
assert exercise(MainWindow)==exercise(_release.MainWindow)
'''
    result=subprocess.run([sys.executable,'-c',code],cwd=RUNTIME,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
