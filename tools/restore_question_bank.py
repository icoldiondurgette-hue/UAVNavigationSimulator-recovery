"""Serialize fixed question data from the original Python 3.13 bytecode."""
import importlib.machinery
import importlib.util
import sys
from pathlib import Path
from pprint import pformat

root = Path(__file__).resolve().parents[1]
runtime = root / 'recovered_runtime'
sys.path.insert(0, str(runtime))
name = 'education._original_questions'
loader = importlib.machinery.SourcelessFileLoader(name, str(runtime / 'education/questions.pyc'))
spec = importlib.util.spec_from_loader(name, loader)
module = importlib.util.module_from_spec(spec)
sys.modules[name] = module
loader.exec_module(module)
output = '"""固定题库：从原发布包数据重建，非原始源码逐字副本。"""\n\n'
output += 'QUESTION_BANK = ' + pformat(module.FIXED_QUESTIONS, width=100, sort_dicts=False) + '\n'
(runtime / 'education/question_bank_data.py').write_text(output, encoding='utf-8')
