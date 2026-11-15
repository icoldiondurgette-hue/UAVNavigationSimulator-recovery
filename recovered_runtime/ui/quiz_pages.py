"""Learning and practice pages reconstructed from source fragments and release."""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QStackedWidget, QVBoxLayout, QWidget
from education.question_generator import QuestionGenerator
from education.questions import FIXED_QUESTIONS, Question
from .learning_pages import DARK, ExamPage, WrongBookPage, LearningRecordsPage
from .practice_methods import PracticeMethodsMixin
from .practice_home import PracticeHomeMixin
from .practice_layout import PracticeLayoutMixin


class PracticePage(PracticeHomeMixin, PracticeLayoutMixin, PracticeMethodsMixin, QWidget):
    next_question_requested = Signal()
    exam_requested = Signal()
    wrong_book_requested = Signal()
    records_requested = Signal()

    def __init__(self):
        super().__init__()
        self.setStyleSheet(DARK)
        self._current_q = None
        self._gen = QuestionGenerator(seed=42)
        self._qs = [Question.from_dict(d) for d in FIXED_QUESTIONS]
        self._q_idx = 0
        self._hint_level = 0
        self._start_time = 0.0
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        self.view_stack = QStackedWidget()
        self.learning_home = self._build_learning_home()
        self.training_workspace = self._build_training_workspace()
        self.view_stack.addWidget(self.learning_home)
        self.view_stack.addWidget(self.training_workspace)
        layout.addWidget(self.view_stack, 1)
        self._refresh_learning_home()
