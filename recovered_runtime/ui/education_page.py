"""Teaching page reconstructed from the released bytecode, not original source."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (QDoubleSpinBox, QFormLayout, QFrame, QGroupBox, QHBoxLayout,
                               QLabel, QPushButton, QScrollArea, QSplitter, QStackedWidget,
                               QTreeWidget, QVBoxLayout, QWidget)
from .education_content import EducationContentMixin
from .education_demo import EducationDemoMixin
from .teaching_graphics import HeadingArcWidget, WindDirectionWidget, VelocityTriangleWidget, HeadingVsTrackWidget

DARK = '''
    QWidget { background-color: #12122a; color: #cccddd; }
    QTreeWidget { background-color: #0e0e24; border: 1px solid #2a2a4a; font-size: 13px; }
    QTreeWidget::item { padding: 4px; }
    QTreeWidget::item:selected { background-color: #2a2a55; color: #ffdd44; }
    QPushButton { background-color: #2a2a55; border: 1px solid #444466; color: #cccddd; padding: 6px 14px; border-radius: 4px; font-size: 13px; }
    QPushButton:hover { background-color: #3a3a66; }
    QDoubleSpinBox { background-color: #12122a; border: 1px solid #333355; color: #cccddd; padding: 4px; font-size: 13px; }
    QGroupBox { border: 1px solid #333355; color: #888aaa; margin-top: 10px; padding-top: 10px; font-size: 13px; }
    QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }
    QScrollArea { border: none; background: #12122a; }
    QScrollBar:vertical { background: #0e0e24; width: 8px; }
    QScrollBar::handle:vertical { background: #2a2a4a; border-radius: 4px; min-height: 30px; }
'''
PANEL_STYLE = 'background:#15152c; border:1px solid #303057; padding:10px;'


class EducationPage(EducationContentMixin, EducationDemoMixin, QWidget):
    experiment_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(DARK)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        title_layout = QHBoxLayout()
        title = QLabel('知识教学中心')
        title.setFont(QFont('Arial', 16, QFont.Bold))
        title.setStyleSheet('color: #ffdd44; padding: 8px 10px 4px;')
        title_layout.addWidget(title)
        subtitle = QLabel('课程导航 · 教学画布 · 交互演示')
        subtitle.setStyleSheet('color:#747794; padding-top:10px;')
        title_layout.addWidget(subtitle)
        title_layout.addStretch()
        self.btn_open_experiments_quick = QPushButton('进入教学实验')
        self.btn_open_experiments_quick.setStyleSheet('background:#24466f; border:1px solid #5f9fe7; color:#ffffff; padding:5px 10px;')
        self.btn_open_experiments_quick.clicked.connect(self.experiment_requested.emit)
        title_layout.addWidget(self.btn_open_experiments_quick)
        layout.addLayout(title_layout)
        splitter = QSplitter(Qt.Horizontal)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabel('课程导航 · 7 个章节')
        self.tree.setMinimumWidth(205)
        self._build_tree()
        self.tree.currentItemChanged.connect(self._on_chapter_selected)
        splitter.addWidget(self.tree)
        self.card_scroll = QScrollArea()
        self.card_scroll.setWidgetResizable(True)
        self.card_container = QWidget()
        self.card_container.setStyleSheet('background:#12122a;')
        self.card_layout = QVBoxLayout(self.card_container)
        self.card_layout.setContentsMargins(8, 8, 8, 8)
        self.card_layout.setSpacing(7)
        self.card_layout.setAlignment(Qt.AlignTop)
        self.card_scroll.setWidget(self.card_container)
        self.card_scroll.setMinimumWidth(440)
        splitter.addWidget(self.card_scroll)
        demo_panel = QFrame()
        demo_panel.setStyleSheet(PANEL_STYLE)
        demo_layout = QVBoxLayout(demo_panel)
        demo_layout.setContentsMargins(8, 8, 8, 8)
        demo_layout.setSpacing(5)
        demo_title = QLabel('交互演示')
        demo_title.setFont(QFont('Arial', 14, QFont.Bold))
        demo_title.setStyleSheet('color:#ffdd44;')
        demo_layout.addWidget(demo_title)
        self.lbl_demo_context = QLabel('修改参数或拖动图形，观察计算结果变化')
        self.lbl_demo_context.setWordWrap(True)
        self.lbl_demo_context.setStyleSheet('color:#9095b5; font-size:12px;')
        demo_layout.addWidget(self.lbl_demo_context)
        self.lbl_demo_result = QLabel()
        self.lbl_demo_result.setWordWrap(True)
        self.lbl_demo_result.setMinimumHeight(38)
        self.lbl_demo_result.setStyleSheet('background:#0d0d20; border-top:1px solid #34345a; color:#c3dcff; padding:6px;')
        demo_layout.addWidget(self.lbl_demo_result)
        self.graphics_stack = QStackedWidget()
        self._build_graphics_panels()
        demo_layout.addWidget(self.graphics_stack, 1)
        demo_panel.setMinimumWidth(280)
        splitter.addWidget(demo_panel)
        for index, factor in enumerate((2, 5, 3)):
            splitter.setStretchFactor(index, factor)
        splitter.setSizes([220, 610, 360])
        layout.addWidget(splitter)
        self.tree.setCurrentItem(self.tree.topLevelItem(0))

    def _build_graphics_panels(self):
        specs = [
            ('heading_arc', HeadingArcWidget, (240, 190), '参数控制', self._update_heading_graphic,
             [('spin_e1','起点 E:',-500,500,0),('spin_n1','起点 N:',-500,500,0),
              ('spin_e2','终点 E:',-500,500,80),('spin_n2','终点 N:',-500,500,80)]),
            ('wind_graphic', WindDirectionWidget, (230, 180), '参数控制', self._update_wind_graphic,
             [('spin_wind_direction','风向:',0,359,90),('spin_wind_speed','风速:',0,30,5)]),
            ('vel_triangle', VelocityTriangleWidget, (230, 180), '参数', self._update_triangle_graphic,
             [('spin_as','空速:',1,50,10),('spin_hd','航向:',0,359,0),('spin_wd','风向:',0,359,90),('spin_ws','风速:',0,30,4)]),
            ('hvstrack', HeadingVsTrackWidget, (240, 190), '参数控制', self._update_heading_track_graphic,
             [('spin_hvt_heading','航向:',0,359,0),('spin_hvt_track','航迹:',0,359,338),
              ('spin_hvt_wind','风向:',0,359,90),('spin_hvt_speed','风速:',0,30,4)]),
        ]
        for name, graphic_cls, minsize, group_title, callback, fields in specs:
            panel = QWidget()
            layout = QVBoxLayout(panel)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setSpacing(4)
            graphic = graphic_cls()
            setattr(self, name, graphic)
            graphic.setMinimumSize(*minsize)
            layout.addWidget(graphic)
            group = QGroupBox(group_title)
            form = QFormLayout(group)
            form.setContentsMargins(6, 4, 6, 4)
            form.setVerticalSpacing(2)
            spins = []
            for attr, label, minimum, maximum, value in fields:
                spin = QDoubleSpinBox()
                spin.setRange(minimum, maximum)
                spin.setValue(value)
                setattr(self, attr, spin)
                spins.append((spin, label))
            for spin, label in spins:
                spin.valueChanged.connect(callback)
            for spin, label in spins:
                form.addRow(label, spin)
            layout.addWidget(group)
            self.graphics_stack.addWidget(panel)
