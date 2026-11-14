"""Compare recovered scene-track methods against the released scene."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_recovered_track_methods_match_release(tmp_path):
    assert (RUNTIME / 'ui' / 'map_scene_tracks.py').is_file(), 'Track source is not reconstructed'
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM='offscreen', PYTHONPATH=str(RUNTIME),
               APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path), PYTHONIOENCODING='utf-8')
    code = '''
from PySide6.QtWidgets import QApplication
from ui.map_scene import MapScene as RecoveredScene
import importlib.machinery, importlib.util, sys
name='ui._original_scene'; loader=importlib.machinery.SourcelessFileLoader(name,'ui/map_scene.pyc')
spec=importlib.util.spec_from_loader(name,loader); old=importlib.util.module_from_spec(spec); sys.modules[name]=old; loader.exec_module(old)
MapScene=old.MapScene
app = QApplication([])
def snapshot(items):
    out = []
    for entry in items:
        tag, item = entry if isinstance(entry, tuple) else ('vector', entry)
        line = item.line()
        out.append((tag, tuple(round(x, 8) for x in (line.x1(),line.y1(),line.x2(),line.y2())),
                    item.pen().color().name(), item.pen().widthF(), item.pen().style().value,
                    item.pen().isCosmetic(), item.zValue(), item.toolTip()))
    return out
def exercise(cls):
    s = cls(); baseline = len(s.items()); results=[]
    for points in ([], [(1,2)], [(0,0),(100,100),(200,0)], [(-40,30),(0,0)]):
        s.draw_planned_track(points); s.draw_actual_track(points[::-1]); results.append(snapshot(s._track_items))
    for values in [(0,0,10,0,90,5,2,9), (20,-15,15,150,225,3,-4,7), (0,0,0,0,0,0,0,0)]:
        s.draw_velocity_vectors(*values); results.append(snapshot(s._vector_items))
    s.clear_all_tracks(); results.append((len(s.items())-baseline, len(s._track_items), len(s._vector_items)))
    return results
assert exercise(RecoveredScene) == exercise(MapScene)
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
