"""Serialize section records from original Python 3.13 compiled data."""
import importlib.machinery
import importlib.util
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
runtime = root / 'recovered_runtime'
sys.path.insert(0, str(runtime))
name = 'education._binary_lesson_content'
loader = importlib.machinery.SourcelessFileLoader(name, str(runtime / 'education/lesson_content.pyc'))
spec = importlib.util.spec_from_loader(name, loader)
module = importlib.util.module_from_spec(spec)
sys.modules[name] = module
loader.exec_module(module)

parts = ['"""教学内容从原发布包数据重建，不是原始源码逐字副本。"""\n',
         'from education.lessons import LessonSection\n\n']
for i in range(1, 8):
    key = f'CH{i}_SECTIONS'
    records = ',\n'.join('    ' + repr(record) for record in getattr(module, key))
    parts.append(f'{key} = [\n{records}\n]\n\n')
(runtime / 'education/lesson_content.py').write_text(''.join(parts), encoding='utf-8')
