"""Practice methods transcribed from the archived source fragment."""
import time
from PySide6.QtWidgets import QPushButton
from education.questions import Question, QuestionType, KnowledgeType, KT_LABELS, FIXED_QUESTIONS
from education.exam import validate_answer
from database import sqlite_manager as db

class PracticeMethodsMixin:
    def _show_learning_home(self):
        self._refresh_learning_home()
        self.view_stack.setCurrentWidget(self.learning_home)

    def _on_filter(self, kt):
        for b in self.btn_grp:
            b.setChecked(False)
        source = self.sender()
        if isinstance(source, QPushButton):
            source.setChecked(True)
        self._filter_kt = kt
        self._filter_questions()
        self._q_idx = 0
        self.lbl_current_track.setText(f"当前专项：{KT_LABELS.get(kt, kt.value)}")
        self._next_question()

    def _filter_questions(self):
        if self._filter_kt:
            self._qs = [q for q in self._qs if q.knowledge_type == self._filter_kt]
            if not self._qs:
                self._qs = [Question.from_dict(d) for d in FIXED_QUESTIONS
                            if KnowledgeType(d["knowledge_type"]) == self._filter_kt]
        else:
            self._qs = [Question.from_dict(d) for d in FIXED_QUESTIONS]

    def _next_question(self):
        self._set_feedback_visible(False)
        self._hint_level = 0
        self.btn_hint.setText("💡 提示")
        self._start_time = time.time()

        if self._q_idx >= len(self._qs):
            self._q_idx = 0
            import random
            random.shuffle(self._qs)

        self._current_q = self._qs[self._q_idx]
        self._q_idx += 1

        self.lbl_qnum.setText(f"第 {self._q_idx} 题")
        self.stem.setHtml(f"<p style='font-size:14px'>{self._current_q.stem}</p>")

        # 选项/数值
        if self._current_q.question_type in (QuestionType.SINGLE_CHOICE, QuestionType.TRUE_FALSE):
            self.opt_w.show()
            self.num_input.hide()
            opts = self._current_q.options
            if not opts: opts = ["对", "错"]
            for i, rb in enumerate(self.opts):
                rb.setText(opts[i] if i < len(opts) else "")
                rb.setVisible(i < len(opts))
                rb.setAutoExclusive(True)
        else:
            self.opt_w.hide()
            self.num_input.show()
            self.num_input.clear()
            self.num_input.setFocus()

        # 图形
        fig = ""
        fd = self._current_q.figure_data
        if fd.get("type") == "heading_arc":
            fig = f"<p>📐 航向角演示</p><p>起点: E={fd.get('e1',0)} N={fd.get('n1',0)}</p><p>终点: E={fd.get('e2',0)} N={fd.get('n2',0)}</p>"
        elif fd.get("type") == "wind_compass":
            fig = f"<p>💨 风向: {fd.get('direction',0)}°</p>"
        self.figure.setHtml(fig or "<p style='color:#666'>图形解析区域</p>")

        stats = db.get_practice_stats()
        self.lbl_stats.setText(f"已练 {stats['total']} 题 | 正确 {stats['correct']}")
        self._refresh_learning_home()

    def _on_hint(self):
        if self._current_q is None: return
        self._hint_level += 1
        if self._hint_level == 1:
            self._set_feedback_visible(True)
            self.feedback.setHtml(f"<p style='color:#ffcc88'>💡 提示 1: {self._current_q.hint1 or '请思考解题思路'}</p>")
            self.btn_hint.setText("💡 更多提示")
        elif self._hint_level == 2:
            self.feedback.setHtml(f"<p style='color:#ffcc88'>💡 提示 2: {self._current_q.hint2 or '查看公式'}</p>")
            self.btn_hint.setText("💡 查看答案")
        elif self._hint_level >= 3:
            self.feedback.setHtml(f"<p style='color:#ff8866'>答案: {self._current_q.correct_answer}</p>")
            self.btn_hint.setText("💡 提示")

    def _on_submit(self):
        if self._current_q is None: return
        dur = time.time() - self._start_time

        if self._current_q.question_type == QuestionType.NUMERIC:
            ua = self.num_input.text().strip()
        else:
            ua = None
            for rb in self.opts:
                if rb.isChecked() and rb.isVisible():
                    ua = rb.text()
                    break

        is_correct = validate_answer(self._current_q, ua)
        db.save_practice(self._current_q, ua, is_correct, dur)

        if not is_correct:
            db.save_wrong_question(self._current_q, ua)

        self._set_feedback_visible(True)
        icon = "✓" if is_correct else "✗"
        color = "#88cc88" if is_correct else "#ff8866"
        self.feedback.setHtml(f"""
            <p style='color:{color};font-size:16px'>{icon} {'回答正确' if is_correct else '回答错误'}</p>
            <p>正确答案: <b>{self._current_q.correct_answer}</b></p>
            <p style='color:#aaccee'>{self._current_q.explanation}</p>
            <p style='color:#666;font-size:10px'>{dur:.1f}s</p>
        """)

        stats = db.get_practice_stats()
        self.lbl_stats.setText(f"已练 {stats['total']} 题 | 正确 {stats['correct']}")

    def _set_feedback_visible(self, visible: bool):
        """显示反馈时再分配高度，隐藏时不保留空白占位。"""
        self.feedback.setMaximumHeight(150 if visible else 0)
        self.feedback.setVisible(visible)
