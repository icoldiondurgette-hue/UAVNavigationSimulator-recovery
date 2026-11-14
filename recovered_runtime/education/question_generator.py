"""Question generator reconstructed from the release, not original source."""
import random
from typing import List

from education.questions import KnowledgeType, Question, QuestionType


class QuestionGenerator:
    CLEAN_COORDS = [0, 50, 100, 150, 200, 300, 400, 500, -50, -100, -150, -200, -300]
    EIGHT_WINDS = [0, 45, 90, 135, 180, 225, 270, 315]

    def __init__(self, seed: int = None):
        self._rng = random.Random(seed)
        self._counter = 0

    def _next_id(self) -> str:
        self._counter += 1
        return f'rand_{self._counter:04d}'

    def gen_heading_question(self, difficulty='基础') -> Question:
        e1 = self._rng.choice(self.CLEAN_COORDS)
        n1 = self._rng.choice(self.CLEAN_COORDS)
        e2 = self._rng.choice(self.CLEAN_COORDS)
        n2 = self._rng.choice(self.CLEAN_COORDS)
        if e1 == e2 and n1 == n2:
            e2 += 100
        from algorithms.heading import heading_angle
        answer = round(heading_angle(e1, n1, e2, n2), 1)
        de, dn = e2 - e1, n2 - n1
        return Question(id=self._next_id(), question_type=QuestionType.NUMERIC,
            knowledge_type=KnowledgeType.HEADING, difficulty=difficulty,
            stem=f'从 (E={e1}, N={n1}) 飞向 (E={e2}, N={n2})，航向角是多少度？',
            correct_answer=answer, explanation=f'ΔE={de}, ΔN={dn} → atan2({de},{dn}) → {answer}°',
            hint1=f'先计算 ΔE = {e2} - {e1} = {de}', hint2=f'使用 atan2(ΔE={de}, ΔN={dn})',
            figure_data={'type': 'heading_arc', 'e1': e1, 'n1': n1, 'e2': e2, 'n2': n2},
            params={'e1': e1, 'n1': n1, 'e2': e2, 'n2': n2})

    def gen_distance_question(self, difficulty='基础') -> Question:
        e1 = self._rng.choice(self.CLEAN_COORDS)
        n1 = self._rng.choice(self.CLEAN_COORDS)
        e2 = self._rng.choice(self.CLEAN_COORDS)
        n2 = self._rng.choice(self.CLEAN_COORDS)
        if e1 == e2 and n1 == n2:
            e2 += 100
        from algorithms.distance import distance_from_coords
        answer = round(distance_from_coords(e1, n1, e2, n2), 1)
        return Question(id=self._next_id(), question_type=QuestionType.NUMERIC,
            knowledge_type=KnowledgeType.DISTANCE, difficulty=difficulty,
            stem=f'A(E={e1}, N={n1}) 到 B(E={e2}, N={n2}) 的距离是多少？(单位: m)',
            correct_answer=answer, explanation=f'D = √(({e2-e1})² + ({n2-n1})²) = {answer:.1f} m',
            hint1=f'ΔE = {e2-e1}, ΔN = {n2-n1}', hint2='D = √(ΔE² + ΔN²)',
            params={'e1': e1, 'n1': n1, 'e2': e2, 'n2': n2})

    def gen_wind_direction_question(self, difficulty='基础') -> Question:
        wind_dir = self._rng.choice(self.EIGHT_WINDS)
        names = {0: '北风', 45: '东北风', 90: '东风', 135: '东南风',
                 180: '南风', 225: '西南风', 270: '西风', 315: '西北风'}
        blow = {0: '南', 45: '西南', 90: '西', 135: '西北',
                180: '北', 225: '东北', 270: '东', 315: '东南'}
        name = names[wind_dir]
        correct = f'向{blow[wind_dir]}吹'
        opts = [correct] + [f'向{d}吹' for d in ['北', '南', '东', '西'] if f'向{d}吹' != correct][:3]
        return Question(id=self._next_id(), question_type=QuestionType.SINGLE_CHOICE,
            knowledge_type=KnowledgeType.WIND, difficulty=difficulty,
            stem=f'{name}（{wind_dir}°）实际向哪个方向吹？', correct_answer=correct, options=opts,
            explanation=f'{name} = 风从{name[0]}来 → {correct}。风向表示来向，不表示去向。',
            figure_data={'type': 'wind_compass', 'direction': wind_dir}, params={'wind_direction': wind_dir})

    def gen_wind_effect_question(self, difficulty='进阶') -> Question:
        heading = self._rng.choice([0, 90, 180, 270])
        wind_dir = self._rng.choice(self.EIGHT_WINDS)
        from algorithms.wind import classify_wind_effect
        effect = classify_wind_effect(wind_dir, heading)
        labels = {'headwind': '逆风', 'tailwind': '顺风', 'crosswind_left': '左侧风', 'crosswind_right': '右侧风'}
        correct = labels[effect]
        return Question(id=self._next_id(), question_type=QuestionType.SINGLE_CHOICE,
            knowledge_type=KnowledgeType.WIND_EFFECT, difficulty=difficulty,
            stem=f'无人机航向 {heading}°，存在 {wind_dir}° 风。此风对飞行产生什么影响？',
            correct_answer=correct, options=['顺风', '逆风', '左侧风', '右侧风'],
            explanation=f'航向{heading}°，风向{wind_dir}° → 相对角度 → {correct}',
            params={'heading': heading, 'wind_direction': wind_dir})

    def gen_track_drift_question(self, difficulty='进阶') -> Question:
        heading = 0
        wind_dir = self._rng.choice([45, 90, 135, 225, 270, 315])
        from algorithms.wind import compute_ground_velocity
        gv = compute_ground_velocity(10, heading, wind_dir, 5)
        drift = round(gv['drift_angle'], 1)
        direction = '左' if drift < 0 else '右'
        return Question(id=self._next_id(), question_type=QuestionType.SINGLE_CHOICE,
            knowledge_type=KnowledgeType.TRACK, difficulty=difficulty,
            stem=f'无人机航向 0°（向北），存在 {wind_dir}° 风。航迹偏向哪侧？',
            correct_answer=f'偏{direction}', options=['偏左', '偏右', '不偏移', '偏北'],
            explanation=f'航迹偏流 = {drift:+.1f}° → 偏向{direction}侧',
            params={'heading': heading, 'wind_direction': wind_dir, 'airspeed': 10, 'wind_speed': 5})

    def gen_random_question(self, kt: KnowledgeType = None, difficulty='基础') -> Question:
        if kt is None:
            kt = self._rng.choice(list(KnowledgeType))
        generators = {KnowledgeType.HEADING: self.gen_heading_question,
                      KnowledgeType.DISTANCE: self.gen_distance_question,
                      KnowledgeType.WIND: self.gen_wind_direction_question,
                      KnowledgeType.WIND_EFFECT: self.gen_wind_effect_question,
                      KnowledgeType.TRACK: self.gen_track_drift_question,
                      KnowledgeType.DRIFT: self.gen_track_drift_question}
        gen = generators.get(kt, self.gen_heading_question)
        return gen(difficulty)

    def generate_question_set(self, count: int = 20, kt: KnowledgeType = None) -> List[Question]:
        qs = []
        for _ in range(count):
            qs.append(self.gen_random_question(kt))
        return qs
