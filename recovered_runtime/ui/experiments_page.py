"""Experiment page reconstructed from the released bytecode, not original source."""
from PySide6.QtCore import Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (QGridLayout, QHBoxLayout, QLabel, QProgressBar,
                               QPushButton, QScrollArea, QStackedWidget, QTextBrowser,
                               QVBoxLayout, QWidget)

from education.experiments import get_all_experiments, get_experiment
from .experiment_card import CARD_STYLE, ExperimentCard
from .experiment_steps import ExperimentStepsMixin


class ExperimentsPage(ExperimentStepsMixin, QWidget):
    experiment_load_requested = Signal(dict)
    experiment_run_requested = Signal()

    def _on_start_experiment(self, exp_id):
        self._simulator = None
        self._experiment_session_token = object()
        super()._on_start_experiment(exp_id)

    def set_simulator(self, simulator):
        if simulator is None:
            self._simulator = None
            return
        if not hasattr(simulator, '_teaching_experiment_token'):
            if not self._accept_experiment_simulator:
                return
            simulator._teaching_experiment_token = self._experiment_session_token
        if simulator._teaching_experiment_token is self._experiment_session_token:
            super().set_simulator(simulator)

    def _on_action_clicked(self):
        exp = get_experiment(self._current_exp_id)
        step = exp.steps[self._current_step] if exp and self._current_step < len(exp.steps) else None
        super()._on_action_clicked()
        if step and step.action == 'run_sim':
            self._accept_experiment_simulator = True
            try:
                self.experiment_run_requested.emit()
            finally:
                self._accept_experiment_simulator = False

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet('''
            QWidget { background-color: #12122a; color: #cccddd; }
            QTextBrowser { background-color: #0e0e24; border: 1px solid #2a2a4a; color: #cccddd; }
        ''')
        self._experiments = get_all_experiments()
        self._current_exp_id = -1
        self._current_step = 0
        self._simulator = None
        self._experiment_session_token = object()
        self._accept_experiment_simulator = False
        self._stack = QStackedWidget()
        self._stack.addWidget(self._build_list_page())
        self._stack.addWidget(self._build_detail_page())
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._stack)

    def _build_list_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(12, 12, 12, 12)
        title = QLabel('🧪 教学实验中心')
        title.setFont(QFont('Arial', 16, QFont.Bold))
        title.setStyleSheet('color: #ffdd44;')
        layout.addWidget(title)
        layout.addWidget(QLabel('选择一个实验开始学习。实验将自动加载到仿真系统中运行。'))
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_w = QWidget()
        grid = QGridLayout(scroll_w)
        grid.setSpacing(12)
        for i, exp in enumerate(self._experiments):
            card = ExperimentCard(exp)
            card.start_clicked.connect(self._on_start_experiment)
            row, col = i // 2, i % 2
            grid.addWidget(card, row, col)
        scroll.setWidget(scroll_w)
        layout.addWidget(scroll)
        return page

    def _build_detail_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(12, 12, 12, 12)
        nav = QHBoxLayout()
        self.btn_back_list = QPushButton('← 返回列表')
        self.btn_back_list.setObjectName('btnNav')
        self.btn_back_list.clicked.connect(self._go_to_list)
        nav.addWidget(self.btn_back_list)
        nav.addStretch()
        self.lbl_step = QLabel('步骤 1/5')
        self.lbl_step.setStyleSheet('color: #ffdd44; font-weight: bold;')
        nav.addWidget(self.lbl_step)
        nav.addStretch()
        self.btn_prev = QPushButton('◀ 上一步')
        self.btn_prev.setObjectName('btnNav')
        self.btn_prev.clicked.connect(self._prev_step)
        nav.addWidget(self.btn_prev)
        self.btn_next = QPushButton('下一步 ▶')
        self.btn_next.setObjectName('btnNav')
        self.btn_next.clicked.connect(self._next_step)
        nav.addWidget(self.btn_next)
        layout.addLayout(nav)
        self.lbl_exp_title = QLabel('')
        self.lbl_exp_title.setFont(QFont('Arial', 14, QFont.Bold))
        self.lbl_exp_title.setStyleSheet('color: #ffdd44;')
        layout.addWidget(self.lbl_exp_title)
        self.lbl_objective = QLabel('')
        self.lbl_objective.setWordWrap(True)
        layout.addWidget(self.lbl_objective)
        self.progress = QProgressBar()
        self.progress.setStyleSheet('''
            QProgressBar { border: 1px solid #333355; border-radius: 4px; text-align: center; }
            QProgressBar::chunk { background-color: #2a7755; }
        ''')
        layout.addWidget(self.progress)
        self.lbl_step_desc = QLabel('')
        self.lbl_step_desc.setWordWrap(True)
        self.lbl_step_desc.setStyleSheet('font-size: 13px; padding: 8px; background-color: #1a1a3a; border-radius: 4px;')
        layout.addWidget(self.lbl_step_desc)
        self.btn_action = QPushButton('加载参数并开始仿真')
        self.btn_action.setObjectName('btnStartExp')
        self.btn_action.clicked.connect(self._on_action_clicked)
        layout.addWidget(self.btn_action)
        self.result_browser = QTextBrowser()
        self.result_browser.setMaximumHeight(180)
        self.result_browser.setVisible(False)
        layout.addWidget(self.result_browser)
        layout.addStretch()
        return page
