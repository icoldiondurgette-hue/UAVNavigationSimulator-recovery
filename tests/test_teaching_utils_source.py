import os
import subprocess
import sys
from pathlib import Path

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_reconstructed_teaching_calculations_match_release(tmp_path):
    assert (RUNTIME / 'education' / 'teaching_utils.py').is_file()
    env = os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path))
    code = '''
import importlib.machinery, importlib.util, sys
from education import teaching_utils as current
name='education._original_teaching_utils'
loader=importlib.machinery.SourcelessFileLoader(name,'education/teaching_utils.pyc')
spec=importlib.util.spec_from_loader(name,loader)
old=importlib.util.module_from_spec(spec); sys.modules[name]=old; loader.exec_module(old)
for e,n in [(0,0),(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1)]:
    assert current.compute_heading_demo(0,0,e,n)==old.compute_heading_demo(0,0,e,n)
for direction in [-10,0,22.5,90,180,270,359.9,360,400]:
    assert current.compute_wind_demo(direction,5)==old.compute_wind_demo(direction,5)
for heading in [0,45,180,270]:
    assert current.compute_velocity_triangle_demo(10,heading,90,4)==old.compute_velocity_triangle_demo(10,heading,90,4)
from types import SimpleNamespace
assert current.analyze_experiment_result(None) == old.analyze_experiment_result(None)
aircraft = SimpleNamespace(position=(1,2), heading=20., track_angle=25., drift_angle=5., ground_speed=8., airspeed=10.)
for trajectory, waypoints in [([], []), ([(0,0)], []), ([(0,0),(2,3)], []),
                              ([(0,0),(2,3)], [SimpleNamespace(east=0,north=0), SimpleNamespace(east=0,north=10)])]:
    sim = SimpleNamespace(aircraft=aircraft, trajectory=trajectory, waypoints=waypoints, elapsed_time=1.5, step_count=15)
    assert current.analyze_experiment_result(sim) == old.analyze_experiment_result(sim)
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
