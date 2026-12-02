"""Exam and learning pages recovered from the archived source fragment."""
import json
import time
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextBrowser, QLineEdit, QButtonGroup, QRadioButton, QFrame, QProgressBar,
    QComboBox, QGroupBox, QTableWidget, QTableWidgetItem, QHeaderView)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont
from education.questions import Question, QuestionType, KnowledgeType, KT_LABELS, FIXED_QUESTIONS
from education.question_generator import QuestionGenerator
from education.exam import Exam, StatisticsCalculator
from database import sqlite_manager as db
DARK = 'QWidget{background:#12122a;color:#cccddd} QTextBrowser{background:#0e0e24;border:1px solid #2a2a4a}\nQPushButton{background:#2a2a55;border:1px solid #444466;color:#cccddd;padding:5px 12px;border-radius:3px}\nQPushButton:hover{background:#3a3a66} QComboBox,QLineEdit{background:#12122a;border:1px solid #333355;color:#cccddd;padding:4px}\nQGroupBox{border:1px solid #333355;color:#888aaa;margin-top:8px} QTableWidget{background:#0e0e24;border:1px solid #2a2a4a}'

class ExamPage(QWidget):
    """模拟考试页面"""

    def __init__(self):
        super().__init__()
        self.setStyleSheet(DARK)
        self._exam: Exam = None
        self._timer = QTimer()
        self._timer.timeout.connect(self._tick)
        self._remaining = 0
        self._graded = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        h = QHBoxLayout()
        h.addWidget(QLabel("📋 模拟考试"))
        h.addStretch()
        self.lbl_timer = QLabel("不限时")
        self.lbl_timer.setStyleSheet("color:#ffdd44;font-size:14px")
        h.addWidget(self.lbl_timer)
        layout.addLayout(h)

        # 考试配置
        self.cfg_stack = self._build_config()
        layout.addWidget(self.cfg_stack)

        # 考试界面
        self.exam_w = QWidget()
        el = QVBoxLayout(self.exam_w)
        self.lbl_progress = QLabel("")
        el.addWidget(self.lbl_progress)
        self.progress = QProgressBar()
        el.addWidget(self.progress)

        self.stem = QTextBrowser()
        self.stem.setMaximumHeight(150)
        el.addWidget(self.stem)

        self.opt_group = QButtonGroup()
        self.opt_w = QWidget()
        self.opt_layout = QVBoxLayout(self.opt_w)
        self.opts = []
        for _ in range(4):
            rb = QRadioButton()
            self.opt_group.addButton(rb)
            self.opts.append(rb)
            self.opt_layout.addWidget(rb)
        el.addWidget(self.opt_w)

        self.num_input = QLineEdit(); self.num_input.hide()
        el.addWidget(self.num_input)

        nav = QHBoxLayout()
        self.btn_prev = QPushButton("◀ 上一题")
        self.btn_prev.clicked.connect(self._prev)
        nav.addWidget(self.btn_prev)
        self.btn_next = QPushButton("下一题 ▶")
        self.btn_next.clicked.connect(self._next)
        nav.addWidget(self.btn_next)
        self.btn_submit = QPushButton("📤 提交考试")
        self.btn_submit.clicked.connect(self._submit_exam)
        self.btn_submit.setStyleSheet("background:#1a5533;border-color:#2a7755")
        nav.addWidget(self.btn_submit)
        el.addLayout(nav)
        self.exam_w.hide()
        layout.addWidget(self.exam_w)

        # 成绩
        self.result = QTextBrowser()
        self.result.hide()
        layout.addWidget(self.result)
        self.btn_retry_exam = QPushButton('重新考试')
        self.btn_retry_exam.clicked.connect(self._return_to_exam_config)
        self.btn_retry_exam.hide()
        layout.addWidget(self.btn_retry_exam)

    def _return_to_exam_config(self):
        self.result.hide()
        self.btn_retry_exam.hide()
        self.exam_w.hide()
        self.cfg_stack.show()

    def _build_config(self):
        w = QWidget()
        l = QVBoxLayout(w)
        g = QGroupBox("考试设置")
        gl = QVBoxLayout(g)
        gl.addWidget(QLabel("题数:"))
        self.cmb_count = QComboBox()
        self.cmb_count.addItems(["10", "20", "30"])
        gl.addWidget(self.cmb_count)
        gl.addWidget(QLabel("时限:"))
        self.cmb_time = QComboBox()
        self.cmb_time.addItems(["不限时", "10分钟", "20分钟", "30分钟"])
        gl.addWidget(self.cmb_time)
        btn = QPushButton("▶ 开始考试")
        btn.setStyleSheet("background:#1a5533;font-size:14px;padding:8px")
        btn.clicked.connect(self._start_exam)
        gl.addWidget(btn)
        l.addWidget(g)
        l.addStretch()
        return w

    def _start_exam(self):
        self._timer.stop()
        count = int(self.cmb_count.currentText())
        time_str = self.cmb_time.currentText()
        time_limit = 0 if "不限" in time_str else int(time_str.replace("分钟", ""))

        gen = QuestionGenerator(seed=42)
        qs = [Question.from_dict(d) for d in FIXED_QUESTIONS]
        import random; random.Random(42).shuffle(qs)
        while len(qs) < count:
            qs.append(gen.gen_random_question())
        qs = qs[:count]

        self._exam = Exam(qs, time_limit)
        self._exam.start()
        self._graded = False
        self.cfg_stack.hide()
        self.exam_w.show()
        self.result.hide()
        self.btn_retry_exam.hide()

        if time_limit > 0:
            self._remaining = time_limit * 60
            self.lbl_timer.setText(f'⏱ {time_limit:02d}:00')
            self._timer.start(1000)
        else:
            self._remaining = 0
            self.lbl_timer.setText('不限时')
        self._show_question(0)

    def _tick(self):
        self._remaining -= 1
        m, s = divmod(self._remaining, 60)
        self.lbl_timer.setText(f"⏱ {m:02d}:{s:02d}")
        if self._remaining <= 0:
            self._timer.stop()
            self._submit_exam()

    def _show_question(self, idx):
        self._exam.current_index = idx
        q = self._exam.questions[idx]
        self.lbl_progress.setText(f"第 {idx+1}/{len(self._exam.questions)} 题")
        self.progress.setMaximum(len(self._exam.questions))
        self.progress.setValue(idx+1)
        self.stem.setHtml(f"<p>{q.stem}</p>")

        if q.question_type == QuestionType.NUMERIC:
            self.opt_w.hide(); self.num_input.show()
            self.num_input.clear()
        else:
            self.num_input.hide(); self.opt_w.show()
            opts = q.options or ["对", "错"]
            self.opt_group.setExclusive(False)
            for i, rb in enumerate(self.opts):
                rb.setText(opts[i] if i < len(opts) else "")
                rb.setVisible(i < len(opts))
                rb.setAutoExclusive(True)
                rb.setChecked(False)
            self.opt_group.setExclusive(True)

        # 恢复已答
        prev = self._exam.answers[idx]
        if prev is not None:
            if q.question_type == QuestionType.NUMERIC:
                self.num_input.setText(str(prev))
            else:
                for rb in self.opts:
                    if rb.text() == str(prev): rb.setChecked(True)

    def _prev(self):
        self._save_current()
        if self._exam.current_index > 0:
            self._show_question(self._exam.current_index - 1)

    def _next(self):
        self._save_current()
        if self._exam.current_index < len(self._exam.questions) - 1:
            self._show_question(self._exam.current_index + 1)

    def _save_current(self):
        q = self._exam.questions[self._exam.current_index]
        if q.question_type == QuestionType.NUMERIC:
            ans = self.num_input.text().strip() or None
        else:
            for rb in self.opts:
                if rb.isChecked() and rb.isVisible():
                    ans = rb.text()
                    break
            else: ans = None
        self._exam.submit_answer(self._exam.current_index, ans)

    def _submit_exam(self):
        if self._graded:
            return
        self._save_current()
        self._timer.stop()
        if not self._graded:
            self._exam.submit_all()
            self._graded = True

        grade = self._exam.grade()
        stats = StatisticsCalculator.calc_by_knowledge(grade["results"])

        db.save_exam(grade["total"], grade["correct"], grade["wrong"], grade["accuracy"],
                     grade["elapsed"], grade["results"])

        for r in grade["results"]:
            if not r["is_correct"] and r["user_answer"] is not None:
                db.save_wrong_question(r["question"], r["user_answer"])

        m, s = divmod(int(grade["elapsed"]), 60)
        self.result.setVisible(True)
        html = f"<h3>考试完成</h3>"
        html += f"<p>得分: <b style='color:#ffdd44'>{grade['correct']}/{grade['total']}</b></p>"
        html += f"<p>正确率: <b style='color:#88cc88'>{grade['accuracy']}%</b></p>"
        html += f"<p>用时: {m:02d}:{s:02d}</p><hr><h4>知识点分析</h4>"
        for k, v in stats.items():
            c = "#88cc88" if v >= 80 else "#ffcc66" if v >= 60 else "#ff8866"
            html += f"<p>{k}: <span style='color:{c}'>{v}%</span></p>"
        self.result.setHtml(html)
        self.exam_w.hide()
        self.btn_retry_exam.show()


class WrongBookPage(QWidget):
    """错题本"""

    retry_requested = Signal(int, object)

    def __init__(self):
        super().__init__()
        self.setStyleSheet(DARK)
        layout = QVBoxLayout(self)

        h = QHBoxLayout()
        h.addWidget(QLabel("❌ 错题本"))
        h.addStretch()
        self.cmb_kt = QComboBox()
        self.cmb_kt.addItem("全部知识点")
        for kt in KnowledgeType:
            self.cmb_kt.addItem(KT_LABELS.get(kt, kt.value), kt.value)
        self.cmb_kt.currentIndexChanged.connect(self.refresh)
        h.addWidget(self.cmb_kt)
        layout.addLayout(h)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["题目", "我的答案", "正确答案", "错误次数", "操作"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        layout.addWidget(self.table)

        self.refresh()

    def refresh(self):
        kt = self.cmb_kt.currentData()
        rows = db.get_wrong_questions(kt if kt else None)
        self.table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            qd = json.loads(r["question_data"]) if isinstance(r["question_data"], str) else r["question_data"]
            self.table.setItem(i, 0, QTableWidgetItem(qd.get("stem", "")[:60]))
            self.table.setItem(i, 1, QTableWidgetItem(str(r["user_answer"])))
            self.table.setItem(i, 2, QTableWidgetItem(str(r["correct_answer"])))
            self.table.setItem(i, 3, QTableWidgetItem(str(r["wrong_count"])))
            btn = QPushButton("重新练习" if not r["mastered"] else "已掌握")
            btn.clicked.connect(lambda checked, rid=r["id"], data=qd: self.retry_requested.emit(rid, data))
            self.table.setCellWidget(i, 4, btn)

    def _refresh(self):
        """Compatibility wrapper for existing internal callers."""
        self.refresh()

    def _mark(self, rid):
        db.mark_mastered(rid)
        self.refresh()


class LearningRecordsPage(QWidget):
    """学习记录"""

    def __init__(self):
        super().__init__()
        self.setStyleSheet(DARK)
        layout = QVBoxLayout(self)

        h = QHBoxLayout()
        h.addWidget(QLabel("📊 学习记录"))
        h.addStretch()
        self.btn_export = QPushButton("导出CSV")
        self.btn_export.clicked.connect(self._export_records_csv)
        h.addWidget(self.btn_export)
        self.btn_refresh = QPushButton("刷新")
        self.btn_refresh.clicked.connect(self.refresh)
        h.addWidget(self.btn_refresh)
        layout.addLayout(h)

        # 统计卡片
        cards = QHBoxLayout()
        self.card_total = self._make_card("累计练习", "0")
        self.card_accuracy = self._make_card("正确率", "0%")
        self.card_wrong = self._make_card("错题数", "0")
        self.card_exams = self._make_card("考试次数", "0")
        for c in [self.card_total, self.card_accuracy, self.card_wrong, self.card_exams]:
            cards.addWidget(c)
        layout.addLayout(cards)

        # 趋势图
        self.trend = QLabel()
        self.trend.setMinimumHeight(80)
        self.trend.setStyleSheet("background:#0e0e24;border-radius:4px;padding:8px;")
        layout.addWidget(self.trend)

        # 历史表格
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["时间", "类型", "题数", "正确率", "用时"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        layout.addWidget(self.table)

        self.refresh()

    def _make_card(self, title, value):
        w = QFrame()
        w.setStyleSheet("background:#1a1a3a;border-radius:6px;padding:10px")
        l = QVBoxLayout(w)
        l.addWidget(QLabel(title))
        v = QLabel(value)
        v.setStyleSheet("font-size:20px;font-weight:bold;color:#ffdd44")
        l.addWidget(v)
        return w

    def refresh(self):
        ps = db.get_practice_stats()
        self.card_total.findChildren(QLabel)[1].setText(str(ps["total"]))
        self.card_accuracy.findChildren(QLabel)[1].setText(f"{ps['accuracy']}%")
        self.card_wrong.findChildren(QLabel)[1].setText(str(db.get_wrong_count()))
        self.card_exams.findChildren(QLabel)[1].setText(str(db.get_exam_count()))

        # 趋势
        exams = db.get_exam_records(10)
        if exams:
            trend = "考试正确率趋势: "
            for e in exams:
                bar = "█" * int(e["accuracy"]/10)
                trend += f"\n{e['timestamp'][:10]}: {bar} {e['accuracy']}%"
            self.trend.setText(trend)
        else:
            self.trend.setText("考试正确率趋势：暂无考试记录")

        # 历史
        records = []
        for practice in db.get_recent_practice(20):
            records.append({
                "timestamp": practice["timestamp"],
                "type": "练习",
                "question_count": 1,
                "accuracy": 100.0 if practice["is_correct"] else 0.0,
                "duration": practice["duration"],
            })
        for exam in db.get_exam_records(20):
            records.append({
                "timestamp": exam["timestamp"],
                "type": "考试",
                "question_count": exam["question_count"],
                "accuracy": exam["accuracy"],
                "duration": exam["duration"],
            })
        records.sort(key=lambda record: record["timestamp"], reverse=True)
        self.table.setRowCount(len(records))
        for i, record in enumerate(records):
            self.table.setItem(i, 0, QTableWidgetItem(record["timestamp"][:19]))
            self.table.setItem(i, 1, QTableWidgetItem(record["type"]))
            self.table.setItem(i, 2, QTableWidgetItem(str(record["question_count"])))
            self.table.setItem(i, 3, QTableWidgetItem(f"{record['accuracy']}%"))
            m, s = divmod(int(record["duration"]), 60) if record["duration"] else (0, 0)
            self.table.setItem(i, 4, QTableWidgetItem(f"{m}:{s:02d}"))

    def _refresh(self):
        """Compatibility wrapper for existing internal callers."""
        self.refresh()

    def _export_records_csv(self):
        """导出学习与考试记录汇总 CSV。"""
        import csv
        from datetime import datetime
        from PySide6.QtWidgets import QMessageBox
        from utils.resource_path import get_user_file

        try:
            path = get_user_file(f'exports/learning_records_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, 'w', newline='', encoding='utf-8-sig') as fh:
                writer = csv.writer(fh)
                writer.writerow(['时间', '类型', '题数', '正确率', '用时'])
                for row in range(self.table.rowCount()):
                    writer.writerow([
                        self.table.item(row, col).text() if self.table.item(row, col) else ''
                        for col in range(5)
                    ])
            QMessageBox.information(self, '导出', f'学习记录已保存到:\n{path}')
            return path
        except Exception as exc:
            QMessageBox.critical(self, '导出失败', f'学习记录导出失败：{exc}')
            return None
