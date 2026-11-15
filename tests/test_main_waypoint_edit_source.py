"""Compare reconstructed waypoint editing against released main window."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME=Path(__file__).resolve().parents[1]/'recovered_runtime'


def test_waypoint_edit_controls_match_release(tmp_path):
    assert (RUNTIME/'ui'/'main_waypoint_edit.py').is_file(), 'Waypoint edit controls not reconstructed'
    env=os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME),APPDATA=str(tmp_path),LOCALAPPDATA=str(tmp_path),
               PYTHONIOENCODING='utf-8',QT_QPA_PLATFORM='offscreen')
    code='''
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow
from ui.main_waypoint_edit import MainWaypointEditMixin
app=QApplication([])
class Recovered(MainWaypointEditMixin,MainWindow): pass
def exercise(cls):
    w=cls();out=[]
    for e,n in [(0,0),(50,80),(100,20)]:w._on_waypoint_add_requested(e,n)
    def snap():
        return ([(p.id,p.type.value,p.east,p.north) for p in w._mission.waypoints],w._selected_wp_id,
                [(p.waypoint.id,p.pos().x(),p.pos().y()) for p in w.map_scene.get_all_waypoint_items()],
                len(w.map_scene._route_lines),w._next_wp_id)
    w._on_waypoint_selected(1);out.append(snap());w._on_list_selection(2);out.append(snap())
    w._on_property_coords_changed(1,75,95);out.append(snap())
    w._on_property_coords_changed(999,4,4);w._on_property_type_changed(1,'landing');out.append(snap())
    w._on_undo();out.append(snap());w._on_redo();out.append(snap())
    w._on_property_type_changed(1,'invalid');out.append(snap());w.close();return out
assert exercise(Recovered)==exercise(MainWindow)
'''
    result=subprocess.run([sys.executable,'-c',code],cwd=RUNTIME,env=env,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert result.returncode==0,result.stdout+result.stderr
