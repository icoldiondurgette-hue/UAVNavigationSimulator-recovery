"""Experiment card reconstructed from the release; not original source."""
from PySide6.QtCore import Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

CARD_STYLE = '''
    QFrame#expCard {
        background-color: #1a1a3a;
        border: 1px solid #333355;
        border-radius: 8px;
        padding: 12px;
    }
    QFrame#expCard:hover {
        border-color: #555588;
        background-color: #222244;
    }
    QPushButton#btnStartExp {
        background-color: #1a5533;
        border: 1px solid #2a7755;
        color: #cccddd;
        padding: 6px 18px;
        border-radius: 4px;
        font-weight: bold;
    }
    QPushButton#btnStartExp:hover { background-color: #2a6655; }
    QPushButton#btnNav { background-color: #2a2a55; border: 1px solid #444466; color: #cccddd; padding: 5px 16px; }
'''


class ExperimentCard(QFrame):
    start_clicked = Signal(int)

    def __init__(self, exp, parent=None):
        super().__init__(parent)
        self.setObjectName('expCard')
        self.setStyleSheet(CARD_STYLE)
        self._exp = exp
        layout = QVBoxLayout(self)
        layout.setSpacing(6)
        hdr = QHBoxLayout()
        title = QLabel(f'实验{exp.exp_id}: {exp.title}')
        title.setFont(QFont('Arial', 13, QFont.Bold))
        title.setStyleSheet('color: #ffdd44;')
        hdr.addWidget(title)
        hdr.addStretch()
        diff_colors = {'基础': '#88cc88', '进阶': '#ffcc66', '综合': '#ff8866'}
        diff = QLabel(exp.difficulty)
        diff.setStyleSheet(f"color: {diff_colors.get(exp.difficulty, '#888')}; font-weight: bold;")
        hdr.addWidget(diff)
        layout.addLayout(hdr)
        obj = QLabel(f'目标: {exp.objective}')
        obj.setWordWrap(True)
        obj.setStyleSheet('color: #aabbcc;')
        layout.addWidget(obj)
        tags = QLabel(' | '.join(exp.knowledge_tags))
        tags.setStyleSheet('color: #667788; font-size: 11px;')
        layout.addWidget(tags)
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn = QPushButton('▶ 开始实验')
        btn.setObjectName('btnStartExp')
        btn.clicked.connect(lambda: self.start_clicked.emit(exp.exp_id))
        btn_layout.addWidget(btn)
        layout.addLayout(btn_layout)
