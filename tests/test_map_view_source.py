import os
import subprocess
import sys
from pathlib import Path

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_map_view_source_behaves_like_release(tmp_path):
    assert (RUNTIME / 'ui' / 'map_view.py').is_file()
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM='offscreen', PYTHONPATH=str(RUNTIME),
               APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path))
    code = '''
import importlib.machinery, importlib.util, sys
from PySide6.QtCore import Qt, QPoint
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QGraphicsScene
from ui.map_view import MapView
name='ui._binary_map_view'
loader=importlib.machinery.SourcelessFileLoader(name,'ui/map_view.pyc')
spec=importlib.util.spec_from_loader(name,loader)
original=importlib.util.module_from_spec(spec); sys.modules[name]=original; loader.exec_module(original)
app=QApplication([])
def exercise(cls):
    scene=QGraphicsScene(); view=cls(scene); view.resize(400,300); view.show(); app.processEvents()
    events=[]
    view.waypoint_add_requested.connect(lambda e,n: events.append(('add',e,n)))
    view.map_clicked.connect(lambda e,n: events.append(('click',e,n)))
    view.delete_requested.connect(lambda: events.append(('delete',)))
    QTest.mouseClick(view.viewport(),Qt.MouseButton.LeftButton,pos=QPoint(100,100))
    view.toggle_add_mode(); assert view.add_mode
    QTest.mouseClick(view.viewport(),Qt.MouseButton.LeftButton,pos=QPoint(100,100))
    QTest.keyClick(view,Qt.Key.Key_Delete)
    QTest.keyClick(view,Qt.Key.Key_Escape)
    assert not view.add_mode
    view.fit_all(-100,100,-200,200)
    transform=view.transform()
    result=(events,view.current_zoom,view.dragMode(),transform.m11(),transform.m22(),transform.dx(),transform.dy())
    view.close()
    return result
assert exercise(MapView)==exercise(original.MapView)
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
