"""Flight-scene baseline captured from the original release's bytecode."""
import os
from pathlib import Path
import subprocess
import sys

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_track_and_velocity_scene_baseline(tmp_path):
    env = os.environ.copy()
    env.update(QT_QPA_PLATFORM='offscreen', PYTHONPATH=str(RUNTIME),
               APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path), PYTHONIOENCODING='utf-8')
    code = '''
from PySide6.QtWidgets import QApplication
from ui.map_scene import MapScene
from math import isclose
app = QApplication([])
scene = MapScene()
baseline = len(scene.items())
assert tuple((scene.sceneRect().x(), scene.sceneRect().y(), scene.sceneRect().width(), scene.sceneRect().height())) == (-300, -300, 600, 600)
scene.draw_planned_track([(0,0), (100,100), (200,0)])
scene.draw_actual_track([(0,0), (20,30)])
def line(item):
    p = item.line()
    return (p.x1(), p.y1(), p.x2(), p.y2())
assert [(tag, line(item), item.pen().color().name(), item.zValue()) for tag, item in scene._track_items] == [
    ('planned', (0,0,100,-100), '#64b4ff', 15),
    ('planned', (100,-100,200,0), '#64b4ff', 15),
    ('actual', (0,0,20,-30), '#ffb43c', 16),
]
scene.draw_planned_track([(1,2), (3,4)])
assert [tag for tag, _ in scene._track_items] == ['actual', 'planned']
scene.clear_all_tracks()
assert not scene._track_items and len(scene.items()) == baseline
scene.draw_velocity_vectors(0,0,10,0,90,5,2,9)
assert [item.toolTip() for item in scene._vector_items] == ['空速', '风速', '地速']
for actual, expected in zip([line(item) for item in scene._vector_items], [(0,0,0,-20), (0,-20,-10,-20), (0,0,-10,-20)]):
    assert all(isclose(a, b, abs_tol=1e-9) for a, b in zip(actual, expected))
scene.draw_velocity_vectors(1,2,10,0,90,5,2,9)
assert len(scene._vector_items) == 3 and len(scene.items()) == baseline + 3
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
