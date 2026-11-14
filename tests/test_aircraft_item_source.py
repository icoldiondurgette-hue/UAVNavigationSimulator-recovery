import os
import subprocess
import sys
from pathlib import Path

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_aircraft_rendering_matches_release(tmp_path):
    assert (RUNTIME / 'ui' / 'aircraft_item.py').is_file()
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM='offscreen', PYTHONPATH=str(RUNTIME), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path))
    code = '''
import importlib.machinery, importlib.util, sys
from PySide6.QtWidgets import QApplication, QStyleOptionGraphicsItem
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import Qt
from ui.aircraft_item import AircraftItem
name='ui._binary_aircraft_item'
loader=importlib.machinery.SourcelessFileLoader(name,'ui/aircraft_item.pyc')
spec=importlib.util.spec_from_loader(name,loader)
old=importlib.util.module_from_spec(spec);sys.modules[name]=old;loader.exec_module(old)
app=QApplication([])
def render(cls, heading, track):
    item=cls();item.set_angles(heading,track)
    image=QImage(160,160,QImage.Format.Format_ARGB32);image.fill(Qt.GlobalColor.transparent)
    painter=QPainter(image);painter.translate(80,80)
    item.paint(painter,QStyleOptionGraphicsItem(),None);painter.end()
    return (item.boundingRect(),item.zValue(),item._heading_angle,item._track_angle,bytes(image.constBits()))
for heading in [0,45,90,180,270]:
    for track in [None,0,33,270]:
        assert render(AircraftItem,heading,track)==render(old.AircraftItem,heading,track), (heading,track)
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
