"""Learning and practice pages reconstructed from source fragments and release."""
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QMessageBox, QStackedWidget, QVBoxLayout, QWidget
from education.question_generator import QuestionGenerator
from education.questions import FIXED_QUESTIONS, KnowledgeType, Question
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

    def _category_available(self, kt):
        return (kt is None or any(q.knowledge_type == kt for q in self._qs)
                or any(item['knowledge_type'] == kt.value for item in FIXED_QUESTIONS))

    def _start_training(self, kt):
        if not self._category_available(kt):
            QMessageBox.warning(self, '提示', '该专项暂无题目，请选择其他知识点。')
            return
        super()._start_training(kt)

    def _on_filter(self, kt):
        if not self._category_available(kt):
            selected = self._filter_kt or KnowledgeType.HEADING
            for index, button in enumerate(self.btn_grp):
                button.setChecked(list(KnowledgeType)[index] == selected)
            QMessageBox.warning(self, '提示', '该专项暂无题目，请选择其他知识点。')
            return
        super()._on_filter(kt)
