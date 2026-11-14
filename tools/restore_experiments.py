"""Rebuild editable experiment data from the original compiled module.

The resulting data is a mechanical serialization, not original source text.
Run with Python 3.13 from the repository root.
"""
import importlib.machinery
import importlib.util
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
runtime = root / 'recovered_runtime'
sys.path.insert(0, str(runtime))
name = 'education._binary_experiments'
loader = importlib.machinery.SourcelessFileLoader(name, str(runtime / 'education/experiments.pyc'))
spec = importlib.util.spec_from_loader(name, loader)
module = importlib.util.module_from_spec(spec)
sys.modules[name] = module
loader.exec_module(module)

fragment = (root / 'recovered_fragments/education/experiments.py').read_text(encoding='utf-8')
prefix = fragment.split('# 8 个实验定义')[0]
records = ',\n'.join('        ' + repr(x) for x in module.get_all_experiments())
output = prefix + '# 数据由原发布包字节码还原，并非原文件逐字恢复。\ndef _build_experiments():\n    return [\n' + records + '\n    ]\n\nEXPERIMENTS = _build_experiments()\n\n'
output += 'def get_all_experiments():\n    return EXPERIMENTS\n\n'
output += 'def get_experiment(exp_id):\n    return next((e for e in EXPERIMENTS if e.exp_id == exp_id), None)\n'
(runtime / 'education/experiments.py').write_text(output, encoding='utf-8')
