"""Check the reconstructed fixed question bank against the original release."""
import os
import subprocess
import sys
from pathlib import Path

RUNTIME = Path(__file__).resolve().parents[1] / 'recovered_runtime'


def test_question_bank_matches_release(tmp_path):
    assert (RUNTIME / 'education' / 'questions.py').is_file()
    env = os.environ.copy()
    env.update(PYTHONPATH=str(RUNTIME), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path))
    code = '''
import importlib.machinery, importlib.util, sys
from education import questions as current
name = 'education._original_questions'
loader = importlib.machinery.SourcelessFileLoader(name, 'education/questions.pyc')
spec = importlib.util.spec_from_loader(name, loader)
original = importlib.util.module_from_spec(spec)
sys.modules[name] = original
loader.exec_module(original)
assert len(current.FIXED_QUESTIONS) == 50
assert current.FIXED_QUESTIONS[:44] == original.FIXED_QUESTIONS
assert len([q for q in current.FIXED_QUESTIONS if q['knowledge_type'] == 'waypoint']) == 6
assert current._build_fixed_bank()[:44] == original._build_fixed_bank()
assert [(e.name, e.value) for e in current.KnowledgeType] == [(e.name, e.value) for e in original.KnowledgeType]
assert [(e.name, e.value) for e in current.QuestionType] == [(e.name, e.value) for e in original.QuestionType]
assert {k.value:v for k,v in current.KT_LABELS.items()} == {k.value:v for k,v in original.KT_LABELS.items()}
assert current.DIFFICULTY_LEVELS == original.DIFFICULTY_LEVELS
for q in current.FIXED_QUESTIONS[:44]:
    assert current.Question.from_dict(q).to_dict() == original.Question.from_dict(q).to_dict()
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=RUNTIME, env=env,
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
