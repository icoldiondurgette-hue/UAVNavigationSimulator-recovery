"""Compare reconstructed course metadata and sections with the release."""
import os
import subprocess
import sys
from pathlib import Path

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_lesson_source_matches_original_records(tmp_path):
    assert (RUNTIME / 'education' / 'lessons.py').is_file()
    env = os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path))
    script = '''
import dataclasses, importlib.util, importlib.machinery, sys
from education import lessons as source
name = 'education._binary_lessons'
loader = importlib.machinery.SourcelessFileLoader(name, 'education/lessons.pyc')
spec = importlib.util.spec_from_loader(name, loader)
original = importlib.util.module_from_spec(spec)
sys.modules[name] = original
loader.exec_module(original)
assert [dataclasses.asdict(x) for x in source.get_all_chapters()] == [dataclasses.asdict(x) for x in original.get_all_chapters()]
for chapter in original.get_all_chapters():
    assert dataclasses.asdict(source.get_chapter(chapter.id)) == dataclasses.asdict(original.get_chapter(chapter.id))
assert source.get_chapter('nonexistent') is None
'''
    result = subprocess.run([sys.executable, '-c', script], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
