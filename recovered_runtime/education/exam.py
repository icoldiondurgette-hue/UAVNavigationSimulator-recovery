"""答案校验 + 考试管理 + 成绩统计"""
 
from enum import Enum
from typing import List, Any
from education.questions import Question, QuestionType, KnowledgeType
from education.question_generator import QuestionGenerator
 
 
# ---- 答案校验 ----
 
def validate_numeric_answer(user_answer: float, correct: float, tolerance: float = 1.0) -> bool:
    """数值题容差校验（默认 ±1° / ±1 m）"""
    try:
        return abs(float(user_answer) - float(correct)) <= tolerance
    except (ValueError, TypeError):
        return False
 
 
def validate_answer(question: Question, user_answer: Any) -> bool:
    """统一答题校验"""
    if question.question_type == QuestionType.NUMERIC:
        return validate_numeric_answer(user_answer, question.correct_answer)
    elif question.question_type == QuestionType.SINGLE_CHOICE:
        return str(user_answer).strip() == str(question.correct_answer).strip()
    elif question.question_type == QuestionType.TRUE_FALSE:
        ua = str(user_answer).strip().lower()
        ca = str(question.correct_answer).strip().lower()
        if ua in ("true", "false", "对", "错", "正确", "错误"):
            true_vals = ("true", "对", "正确")
            return (ua in true_vals) == (ca in true_vals)
        return ua == ca
    return False
 
 
# ---- 考试管理 ----
 
class ExamState(Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    SUBMITTED = "submitted"
    TIMEOUT = "timeout"
 
 
class Exam:
    """考试状态管理器"""
 
    def __init__(self, questions: List[Question], time_limit_minutes: int = 0):
        self.questions = questions
        self.time_limit_seconds = time_limit_minutes * 60
        self.answers: List[Any] = [None] * len(questions)
        self.current_index = 0
        self.state = ExamState.NOT_STARTED
        self.start_time = 0.0
        self.end_time = 0.0
        self.elapsed_seconds = 0.0
 
    def start(self):
        import time
        self.state = ExamState.IN_PROGRESS
        self.start_time = time.time()
 
    def submit_answer(self, index: int, answer: Any):
        if 0 <= index < len(self.questions):
            self.answers[index] = answer
 
    def submit_all(self):
        import time
        self.end_time = time.time()
        self.elapsed_seconds = self.end_time - self.start_time
        self.state = ExamState.SUBMITTED
 
    def timeout(self):
        self.end_time = self.start_time + self.time_limit_seconds
        self.elapsed_seconds = self.time_limit_seconds
        self.state = ExamState.TIMEOUT
 
    @property
    def answered_count(self) -> int:
        return sum(1 for a in self.answers if a is not None)
 
    def grade(self) -> dict:
        """评分"""
        correct_count = 0
        results = []
        for i, q in enumerate(self.questions):
            is_correct = validate_answer(q, self.answers[i]) if self.answers[i] is not None else False
            if is_correct:
                correct_count += 1
            results.append({"question": q, "user_answer": self.answers[i], "is_correct": is_correct})
 
        total = len(self.questions)
        unanswered = sum(1 for a in self.answers if a is None)
        accuracy = correct_count / total * 100 if total > 0 else 0
 
        return {
            "total": total,
            "correct": correct_count,
            "wrong": total - correct_count - unanswered,
            "unanswered": unanswered,
            "accuracy": round(accuracy, 1),
            "elapsed": round(self.elapsed_seconds),
            "results": results,
        }
 
 
class StatisticsCalculator:
    """知识点成绩统计"""
 
    @staticmethod
    def calc_by_knowledge(results: List[dict]) -> dict:
        from education.questions import KT_LABELS
        stats = {}
        for r in results:
            q = r["question"]
            kt = q.knowledge_type.value
            if kt not in stats:
                stats[kt] = {"total": 0, "correct": 0}
            stats[kt]["total"] += 1
            if r["is_correct"]:
                stats[kt]["correct"] += 1
 
        output = {}
        for kt, v in stats.items():
            label = KT_LABELS.get(next((k for k in KnowledgeType if k.value == kt), None), kt)
            output[label] = round(v["correct"] / v["total"] * 100, 1) if v["total"] > 0 else 0
        return output
