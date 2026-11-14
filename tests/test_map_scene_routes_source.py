"""Compare editable waypoint/route methods with the released Qt scene."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_recovered_waypoint_and_route_methods_match_release(tmp_path):
    assert (RUNTIME / 'ui' / 'map_scene_routes.py').is_file(), 'Route source is not reconstructed'
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM='offscreen', PYTHONPATH=str(RUNTIME),
               APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path), PYTHONIOENCODING='utf-8')
    code = '''
from PySide6.QtWidgets import QApplication
from core.coordinate import Waypoint, WaypointType
from ui.waypoint_item import WaypointItem
from ui.map_scene import MapScene as RecoveredScene
import importlib.machinery, importlib.util, sys
name='ui._original_scene'; loader=importlib.machinery.SourcelessFileLoader(name,'ui/map_scene.pyc')
spec=importlib.util.spec_from_loader(name,loader); old=importlib.util.module_from_spec(spec); sys.modules[name]=old; loader.exec_module(old)
MapScene=old.MapScene
app = QApplication([])
def line(item):
    p=item.line()
    return ((p.x1(),p.y1(),p.x2(),p.y2()), item.pen().color().name(), item.pen().widthF(),
            item.pen().style().value, item.pen().isCosmetic(), item.zValue())
def exercise(cls):
    scene=cls(); baseline=len(scene.items()); out=[]
    wp=[Waypoint(1,WaypointType.TAKEOFF,0,0), Waypoint(2,WaypointType.WAYPOINT,100,100),
        Waypoint(3,WaypointType.LANDING,-40,50)]
    for w in wp: scene.add_waypoint_item(WaypointItem(w))
    scene.refresh_waypoint_labels()
    out.append([(x.waypoint.id,x.pos().x(),x.pos().y()) for x in scene.get_all_waypoint_items()])
    out.append(scene.get_waypoint_item(2).waypoint.id)
    for points in ([],wp[:1],wp,wp[::-1]):
        scene.refresh_routes(points)
        out.append(([line(x) for x in scene._route_lines],[(x.toPlainText(),x.pos().x(),x.pos().y(),x.defaultTextColor().name(),x.font().family(),x.font().pointSize(),x.zValue()) for x in scene._route_arrows]))
    scene.remove_waypoint_item(2); scene.remove_waypoint_item(999)
    out.append([x.waypoint.id for x in scene.get_all_waypoint_items()])
    scene.clear_waypoints(); out.append((len(scene.items())-baseline,len(scene._waypoint_items),len(scene._route_lines),len(scene._route_arrows)))
    return out
assert exercise(RecoveredScene) == exercise(MapScene)
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
