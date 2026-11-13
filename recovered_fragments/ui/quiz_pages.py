        self.lbl_current_track.setText(f"当前专项：{label}")
        self.view_stack.setCurrentWidget(self.training_workspace)
        self._next_question()
 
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
 
        if time_limit > 0:
            self._remaining = time_limit * 60
            self._timer.start(1000)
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
            for i, rb in enumerate(self.opts):
                rb.setText(opts[i] if i < len(opts) else "")
                rb.setVisible(i < len(opts))
                rb.setAutoExclusive(True)
                rb.setChecked(False)
 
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
            ans = self.num_input.text().strip()
        else:
            for rb in self.opts:
                if rb.isChecked() and rb.isVisible():
                    ans = rb.text()
                    break
            else: ans = None
        self._exam.submit_answer(self._exam.current_index, ans)
 
    def _submit_exam(self):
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
 
 
class WrongBookPage(QWidget):
    """错题本"""
 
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
            btn.clicked.connect(lambda checked, rid=r["id"]: self._mark(rid))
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
