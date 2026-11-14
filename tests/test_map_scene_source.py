"""Compare the complete reconstructed scene to release bytecode."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_static_scene_matches_original_release(tmp_path):
    source = RUNTIME / 'ui' / 'map_scene.py'
    assert source.is_file(), 'Scene source is not reconstructed'
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM='offscreen', PYTHONPATH=str(RUNTIME),
               APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path), PYTHONIOENCODING='utf-8')
    code = '''
import importlib.machinery,importlib.util,sys
from PySide6.QtWidgets import QApplication,QGraphicsLineItem,QGraphicsTextItem,QGraphicsEllipseItem,QGraphicsPolygonItem
from ui.map_scene import MapScene
name='ui._original_scene'; loader=importlib.machinery.SourcelessFileLoader(name,'ui/map_scene.pyc')
spec=importlib.util.spec_from_loader(name,loader); old=importlib.util.module_from_spec(spec);sys.modules[name]=old;loader.exec_module(old)
app=QApplication([])
def snap(cls):
    s=cls(); output=[]
    for i in s.items():
        value=[type(i).__name__,i.zValue(),i.pos().x(),i.pos().y(),i.flags().value,i.toolTip()]
        if isinstance(i,QGraphicsLineItem):
            l=i.line();value += [l.x1(),l.y1(),l.x2(),l.y2(),i.pen().color().rgba(),i.pen().widthF(),i.pen().style().value,i.pen().isCosmetic()]
        elif isinstance(i,QGraphicsTextItem):
            value += [i.toPlainText(),i.defaultTextColor().rgba(),i.font().family(),i.font().pointSize(),i.font().weight().value]
        elif isinstance(i,QGraphicsEllipseItem):
            r=i.rect();value += [r.x(),r.y(),r.width(),r.height(),i.pen().color().rgba(),i.brush().color().rgba()]
        elif isinstance(i,QGraphicsPolygonItem):
            value += [[(p.x(),p.y()) for p in i.polygon()],i.pen().color().rgba(),i.brush().color().rgba()]
        output.append(repr(value))
    return sorted(output)
assert snap(MapScene)==snap(old.MapScene)
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
