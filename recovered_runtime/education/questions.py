"""题目模型和题库；依据原发布包重建，非原始源码逐字副本。"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, List
from copy import deepcopy


class QuestionType(Enum):
    NUMERIC = 'numeric'
    SINGLE_CHOICE = 'single_choice'
    TRUE_FALSE = 'true_false'


class KnowledgeType(Enum):
    HEADING = 'heading'
    DISTANCE = 'distance'
    WIND = 'wind'
    WIND_EFFECT = 'wind_effect'
    TRACK = 'track'
    DRIFT = 'drift'
    WAYPOINT = 'waypoint'
    COMPREHENSIVE = 'comprehensive'


DIFFICULTY_LEVELS = ['基础', '进阶', '综合']
KT_LABELS = dict(zip(KnowledgeType, ['航向角', '距离', '风向风速', '顺逆侧风', '航迹', '偏流修正', '多航点', '综合']))


@dataclass
class Question:
    id: str
    question_type: QuestionType
    knowledge_type: KnowledgeType
    difficulty: str
    stem: str
    correct_answer: Any
    options: List[str] = field(default_factory=list)
    explanation: str = ''
    figure_data: dict = field(default_factory=dict)
    hint1: str = ''
    hint2: str = ''
    params: dict = field(default_factory=dict)

    def to_dict(self):
        return {'id': self.id, 'question_type': self.question_type.value,
                'knowledge_type': self.knowledge_type.value, 'difficulty': self.difficulty,
                'stem': self.stem, 'correct_answer': self.correct_answer, 'options': self.options,
                'explanation': self.explanation, 'figure_data': self.figure_data,
                'hint1': self.hint1, 'hint2': self.hint2, 'params': self.params}

    @classmethod
    def from_dict(cls, d):
        return cls(id=d['id'], question_type=QuestionType(d['question_type']),
                   knowledge_type=KnowledgeType(d['knowledge_type']), difficulty=d.get('difficulty', '基础'),
                   stem=d['stem'], correct_answer=d['correct_answer'], options=d.get('options', []),
                   explanation=d.get('explanation', ''), figure_data=d.get('figure_data', {}),
                   hint1=d.get('hint1', ''), hint2=d.get('hint2', ''), params=d.get('params', {}))


from .question_bank_data import QUESTION_BANK


def _build_fixed_bank():
    return deepcopy(QUESTION_BANK)


FIXED_QUESTIONS = _build_fixed_bank()
