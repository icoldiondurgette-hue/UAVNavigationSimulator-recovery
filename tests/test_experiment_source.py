"""The reconstructed source must match all original experiment records."""
import os
import subprocess
import sys
from pathlib import Path

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_experiment_source_matches_recovered_binary(tmp_path):
    assert (RUNTIME / 'education' / 'experiments.py').is_file()
    env = os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path))
    script = '''
import dataclasses, importlib.util, importlib.machinery, sys
from education import experiments as source
name = 'education._binary_experiments'
loader = importlib.machinery.SourcelessFileLoader(name, 'education/experiments.pyc')
spec = importlib.util.spec_from_loader(name, loader)
binary = importlib.util.module_from_spec(spec)
sys.modules[name] = binary
loader.exec_module(binary)
assert [dataclasses.asdict(x) for x in source.get_all_experiments()] == [dataclasses.asdict(x) for x in binary.get_all_experiments()]
assert [dataclasses.asdict(x) for x in source._build_experiments()] == [dataclasses.asdict(x) for x in binary._build_experiments()]
assert source._build_experiments()[0] is not source.EXPERIMENTS[0]
for i in range(1,9):
    assert dataclasses.asdict(source.get_experiment(i)) == dataclasses.asdict(binary.get_experiment(i))
assert source.get_experiment(999) is None
'''
    result = subprocess.run([sys.executable, '-c', script], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
