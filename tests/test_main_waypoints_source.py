"""Compare reconstructed main-window waypoint controls with release bytecode."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_main_waypoint_controls_match_release(tmp_path):
    assert (RUNTIME / 'ui' / 'main_waypoints.py').is_file(), 'Main waypoint controls not reconstructed'
    env=os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME),APPDATA=str(tmp_path),LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8',QT_QPA_PLATFORM='offscreen')
    code='''
from PySide6.QtWidgets import QApplication
import importlib.machinery, importlib.util, sys
from ui.main_waypoints import MainWaypointsMixin
app=QApplication([])
_name='ui._release_main_window_test'
_loader=importlib.machinery.SourcelessFileLoader(_name,'ui/main_window.pyc')
_spec=importlib.util.spec_from_loader(_name,_loader)
_release=importlib.util.module_from_spec(_spec);sys.modules[_name]=_release;_loader.exec_module(_release)
class Recovered(MainWaypointsMixin,_release.MainWindow): pass
def exercise(cls):
    w=cls();out=[]
    def snap():
        return ([(p.id,p.type.value,p.east,p.north) for p in w._mission.waypoints],w._selected_wp_id,
                [p.waypoint.id for p in w.map_scene.get_all_waypoint_items()],
                len(w.map_scene._route_lines),w._next_wp_id)
    w._on_add_mode_toggled(True);out.append(w.map_view.add_mode)
    for e,n in [(0,0),(50,80),(100,20)]:w._on_waypoint_add_requested(e,n);out.append(snap())
    w._on_move_up(2);out.append(snap());w._on_move_down(2);out.append(snap())
    out.append((w._find_waypoint(2).id,w._find_waypoint_index(2),w._find_waypoint(999),w._find_waypoint_index(999)))
    w._on_delete_waypoint(1);out.append(snap());w._on_undo();out.append(snap());w._on_redo();out.append(snap())
    w.close();return out
assert exercise(Recovered)==exercise(_release.MainWindow)
'''
    result=subprocess.run([sys.executable,'-c',code],cwd=RUNTIME,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
