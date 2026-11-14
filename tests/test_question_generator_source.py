"""Compare reconstructed question generation with released bytecode."""
import importlib.util
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / 'recovered_runtime'
sys.path.insert(0, str(RUNTIME))

from education.questions import KnowledgeType


def load_module(extension):
    path = RUNTIME / 'education' / f'question_generator.{extension}'
    assert path.is_file(), f'Missing editable generator: {path}'
    spec = importlib.util.spec_from_file_location(f'generator_{extension}', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_question_generation_matches_release():
    original = load_module('pyc')
    recovered = load_module('py')
    for seed in range(24):
        old, new = original.QuestionGenerator(seed), recovered.QuestionGenerator(seed)
        for name in ('gen_heading_question', 'gen_distance_question', 'gen_wind_direction_question',
                     'gen_wind_effect_question', 'gen_track_drift_question'):
            for difficulty in ('基础', '进阶'):
                assert getattr(old, name)(difficulty).to_dict() == getattr(new, name)(difficulty).to_dict()
        for kt in [None, *KnowledgeType]:
            assert old.gen_random_question(kt).to_dict() == new.gen_random_question(kt).to_dict()
        assert [q.to_dict() for q in old.generate_question_set(12)] == [q.to_dict() for q in new.generate_question_set(12)]
