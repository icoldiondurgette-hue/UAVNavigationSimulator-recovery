"""Practice-home controls reconstructed from the released bytecode."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel
from database import sqlite_manager as db
from education.questions import KnowledgeType, KT_LABELS


class PracticeHomeMixin:
    def _make_progress_metric(self, label):
        metric = QLabel(label)
        metric.setAlignment(Qt.AlignCenter)
        metric.setMinimumHeight(58)
        metric.setStyleSheet('background:#101024;border:1px solid #34345a;color:#c8cde0;font-size:13px;padding:6px;')
        return metric

    def _refresh_learning_home(self):
        stats = db.get_practice_stats()
        wrong_count = db.get_wrong_count()
        self.lbl_progress_total.setText(f"累计训练\n{stats['total']} 题")
        self.lbl_progress_accuracy.setText(f"正确率\n{stats['accuracy']:.1f}%")
        self.lbl_progress_wrong.setText(f'待复习错题\n{wrong_count} 题')

    def _start_training(self, kt):
        self._filter_kt = kt
        self._filter_questions()
        self._q_idx = 0
        for index, button in enumerate(self.btn_grp):
            button.setChecked(kt is not None and list(KnowledgeType)[index] == kt)
        label = KT_LABELS.get(kt, '综合训练') if kt else '综合训练'
        self.lbl_current_track.setText(f'当前专项：{label}')
        self.view_stack.setCurrentWidget(self.training_workspace)
        self._next_question()
