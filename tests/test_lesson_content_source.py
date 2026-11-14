"""Compare every recovered lesson section against the original bytecode."""
import os
import subprocess
import sys
from pathlib import Path

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_lesson_sections_match_original(tmp_path):
    assert (RUNTIME / 'education' / 'lesson_content.py').is_file()
    env = os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path))
    script = '''
import dataclasses, importlib.util, importlib.machinery, sys
import education.lessons
from education import lesson_content as source
name = 'education._binary_lesson_content'
loader = importlib.machinery.SourcelessFileLoader(name, 'education/lesson_content.pyc')
spec = importlib.util.spec_from_loader(name, loader)
original = importlib.util.module_from_spec(spec)
sys.modules[name] = original
loader.exec_module(original)
for i in range(1,8):
    key = f'CH{i}_SECTIONS'
    a, b = getattr(source,key), getattr(original,key)
    assert [dataclasses.asdict(x) for x in a] == [dataclasses.asdict(x) for x in b], key
'''
    result = subprocess.run([sys.executable, '-c', script], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
