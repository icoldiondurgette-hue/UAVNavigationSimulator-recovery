"""
侧边栏与状态栏组件 Phase 3 版本
 
新增：
    - WaypointListPanel: 航点列表（可选中、拖拽排序、删除）
    - PropertyPanel: 属性面板（编辑 E/N 坐标和航点类型）
    - SegmentInfoPanel: 航段信息面板（距离、航向角）
"""
 
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QListWidget, QListWidgetItem, QPushButton, QLineEdit,
    QComboBox, QDoubleSpinBox, QGroupBox, QMessageBox,
    QSplitter, QScrollArea, QSizePolicy,
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from core.coordinate import Waypoint, WaypointType
 
 
# ---- 深色主题样式 ----
 
DARK_STYLE = """
    QWidget {
        background-color: #1a1a2e;
        color: #cccddd;
    }
    QListWidget {
        background-color: #12122a;
        border: 1px solid #333355;
        color: #cccddd;
    }
    QListWidget::item {
        padding: 6px 8px;
        border-bottom: 1px solid #222244;
    }
    QListWidget::item:selected {
        background-color: #2a2a55;
        color: #ffdd44;
    }
    QLineEdit, QDoubleSpinBox, QComboBox {
        background-color: #12122a;
        border: 1px solid #333355;
        color: #cccddd;
        padding: 4px;
        border-radius: 3px;
        min-height: 28px;
    }
    QPushButton {
        background-color: #2a2a55;
        border: 1px solid #444466;
        color: #cccddd;
        padding: 5px 12px;
        border-radius: 3px;
    }
    QPushButton:hover {
        background-color: #3a3a66;
        border-color: #555588;
    }
    QPushButton:pressed {
        background-color: #1a1a44;
    }
    QPushButton#btnAdd {
        background-color: #1a5533;
        border-color: #2a7755;
    }
    QPushButton#btnAdd:hover {
        background-color: #2a6655;
    }
    QPushButton#btnDelete {
        background-color: #551a1a;
        border-color: #772a2a;
    }
    QPushButton#btnDelete:hover {
        background-color: #662a2a;
    }
    QPushButton#btnClear {
        background-color: #55331a;
        border-color: #77552a;
    }
    QComboBox::drop-down {
        border: none;
    }
    QGroupBox {
        border: 1px solid #333355;
        border-radius: 4px;
        margin-top: 12px;
        padding-top: 12px;
        color: #888aaa;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 8px;
        padding: 0 4px;
    }
    QLabel#sectionTitle {
        color: #888aaa;
        font-size: 11px;
        font-weight: bold;
    }
"""
 
 
class WaypointListPanel(QWidget):
    """
    航点列表面板
 
    显示所有航点的序号、类型和坐标，支持：
    - 点击选中（地图同步高亮）
    - 上移/下移调整顺序
    - 删除
    """
 
    item_selected = Signal(int)       # 选中航点 ID
    item_delete = Signal(int)         # 删除航点 ID
    item_move_up = Signal(int)        # 上移航点 ID
    item_move_down = Signal(int)      # 下移航点 ID
    clear_requested = Signal()        # 清空全部航点请求
 
    def __init__(self, parent=None):
        super().__init__(parent)
        self._waypoints = []
        self._updating = False
 
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(6)
 
        title = QLabel("航点列表")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)
 
        self.list_widget = QListWidget()
        self.list_widget.setMinimumHeight(110)
        self.list_widget.setMaximumHeight(180)
        self.list_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.list_widget.currentRowChanged.connect(self._on_selection_changed)
        layout.addWidget(self.list_widget)
 
        # 操作按钮
        btn_layout = QHBoxLayout()
 
        self.btn_up = QPushButton("↑")
        self.btn_up.setToolTip("上移")
        self.btn_up.clicked.connect(self._on_move_up)
        btn_layout.addWidget(self.btn_up)
 
        self.btn_down = QPushButton("↓")
        self.btn_down.setToolTip("下移")
        self.btn_down.clicked.connect(self._on_move_down)
        btn_layout.addWidget(self.btn_down)
 
        self.btn_delete = QPushButton("删除")
        self.btn_delete.setObjectName("btnDelete")
        self.btn_delete.clicked.connect(self._on_delete)
        btn_layout.addWidget(self.btn_delete)
 
        layout.addLayout(btn_layout)
 
        self.btn_clear = QPushButton("清空任务")
        self.btn_clear.setObjectName("btnClear")
        self.btn_clear.clicked.connect(self._on_clear)
        layout.addWidget(self.btn_clear)
 
    def set_waypoints(self, waypoints: list):
        """设置航点列表"""
        self._updating = True
        self._waypoints = waypoints
        self.list_widget.clear()
 
        for wp in waypoints:
            type_symbol = {"takeoff": "🟢 起飞", "waypoint": "🔵", "landing": "🔴 降落"}
            symbol = type_symbol.get(wp.type.value, "⚪")
            text = f"{symbol}  E:{wp.east:.0f}  N:{wp.north:.0f}"
            item = QListWidgetItem(text)
            item.setData(Qt.UserRole, wp.id)
            self.list_widget.addItem(item)
        self._updating = False
 
    def select_waypoint(self, wp_id: int):
        """高亮选中航点"""
        self._updating = True
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            if item.data(Qt.UserRole) == wp_id:
                self.list_widget.setCurrentRow(i)
                break
        self._updating = False
 
    def _on_selection_changed(self, row: int):
        if self._updating:
            return
        if row >= 0:
            item = self.list_widget.item(row)
            wp_id = item.data(Qt.UserRole)
            self.item_selected.emit(wp_id)
 
    def _on_move_up(self):
        row = self.list_widget.currentRow()
        if row > 0:
            item = self.list_widget.item(row)
            wp_id = item.data(Qt.UserRole)
            self.item_move_up.emit(wp_id)
 
    def _on_move_down(self):
        row = self.list_widget.currentRow()
        if row >= 0 and row < self.list_widget.count() - 1:
            item = self.list_widget.item(row)
            wp_id = item.data(Qt.UserRole)
            self.item_move_down.emit(wp_id)
 
    def _on_delete(self):
        row = self.list_widget.currentRow()
        if row >= 0:
            item = self.list_widget.item(row)
            wp_id = item.data(Qt.UserRole)
            self.item_delete.emit(wp_id)
 
    def _on_clear(self):
        reply = QMessageBox.question(
            self, "确认", "确定要清空所有航点吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.clear_requested.emit()
 
 
class PropertyPanel(QWidget):
    """
    属性面板 —— 编辑选中航点的坐标和类型
 
    仅在选中航点时激活，修改后实时同步地图。
    """
 
    coords_changed = Signal(int, float, float)     # (wp_id, new_east, new_north)
    type_changed = Signal(int, str)                # (wp_id, new_type)
 
    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_wp_id = -1
        self._updating = False
 
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(6)
 
        title = QLabel("属性面板")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)
 
        # 航点编号
        self.lbl_id = QLabel("未选中航点")
        self.lbl_id.setStyleSheet("color: #666688;")
        layout.addWidget(self.lbl_id)
 
        # 类型选择
        layout.addWidget(QLabel("类型:"))
        self.cmb_type = QComboBox()
        self.cmb_type.addItems(["起飞点 (TAKEOFF)", "普通航点 (WAYPOINT)", "降落点 (LANDING)"])
        self.cmb_type.currentIndexChanged.connect(self._on_type_changed)
        layout.addWidget(self.cmb_type)
 
        # E 坐标
        layout.addWidget(QLabel("East (东):"))
        self.spin_east = QDoubleSpinBox()
        self.spin_east.setRange(-99999, 99999)
        self.spin_east.setDecimals(1)
        self.spin_east.setSuffix(" m")
        self.spin_east.valueChanged.connect(self._on_coord_changed)
        layout.addWidget(self.spin_east)
 
        # N 坐标
        layout.addWidget(QLabel("North (北):"))
        self.spin_north = QDoubleSpinBox()
        self.spin_north.setRange(-99999, 99999)
        self.spin_north.setDecimals(1)
        self.spin_north.setSuffix(" m")
        self.spin_north.valueChanged.connect(self._on_coord_changed)
        layout.addWidget(self.spin_north)
 
        for control in (self.cmb_type, self.spin_east, self.spin_north):
            control.setMinimumHeight(30)
            control.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
 
        layout.addStretch()
 
    def set_waypoint(self, waypoint: Waypoint):
        """设置当前编辑的航点"""
        self._updating = True
        self._current_wp_id = waypoint.id
 
        type_map = {
            WaypointType.TAKEOFF: 0,
            WaypointType.WAYPOINT: 1,
            WaypointType.LANDING: 2,
        }
        self.cmb_type.setCurrentIndex(type_map.get(waypoint.type, 1))
        self.spin_east.setValue(waypoint.east)
        self.spin_north.setValue(waypoint.north)
        self.lbl_id.setText(f"航点 ID: {waypoint.id}")
        self._updating = False
 
    def clear_selection(self):
        """清除选中状态"""
        self._current_wp_id = -1
        self.lbl_id.setText("未选中航点")
 
    def _on_coord_changed(self):
        if self._updating or self._current_wp_id < 0:
            return
        self.coords_changed.emit(
            self._current_wp_id,
            self.spin_east.value(),
            self.spin_north.value(),
        )
 
    def _on_type_changed(self, index: int):
        if self._updating or self._current_wp_id < 0:
            return
        type_values = ["takeoff", "waypoint", "landing"]
        self.type_changed.emit(self._current_wp_id, type_values[index])
 
 
class SegmentInfoPanel(QWidget):
    """
    航段信息面板
 
    当选中航点时，显示该航点到下一航点的：
    - 距离
    - 航向角
    """
 
    def __init__(self, parent=None):
        super().__init__(parent)
 
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(4)
 
        title = QLabel("航段信息")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)
 
        self.lbl_segment = QLabel("—")
        self.lbl_segment.setStyleSheet("color: #888aaa; font-size: 11px;")
        layout.addWidget(self.lbl_segment)
 
        self.lbl_distance = QLabel("距离: —")
        self.lbl_distance.setStyleSheet("color: #aaccee; font-size: 14px; font-weight: bold;")
        layout.addWidget(self.lbl_distance)
 
        self.lbl_heading = QLabel("航向角: —")
        self.lbl_heading.setStyleSheet("color: #ffcc88; font-size: 14px; font-weight: bold;")
        layout.addWidget(self.lbl_heading)
 
        layout.addStretch()
 
    def update_segment(self, wp_from: Waypoint = None, wp_to: Waypoint = None):
        """更新航段信息"""
        if wp_from is None or wp_to is None:
            self.lbl_segment.setText("—")
            self.lbl_distance.setText("距离: —")
            self.lbl_heading.setText("航向角: —")
            return
 
        from algorithms.heading import heading_angle_between_waypoints
        from algorithms.distance import euclidean_distance
 
        dist = euclidean_distance(wp_from, wp_to)
        heading = heading_angle_between_waypoints(wp_from, wp_to)
 
        self.lbl_segment.setText(f"航段: WP{wp_from.id} → WP{wp_to.id}")
        self.lbl_distance.setText(f"距离: {dist:.0f} m")
        self.lbl_heading.setText(f"航向角: {heading:.0f}°")
 
 
class SidebarWidget(QWidget):
    """
    左侧工具栏 —— 包含航点列表 + 属性面板 + 航段信息
    """
 
    add_mode_toggled = Signal(bool)  # 添加航点模式开关
    clear_requested = Signal()       # 清空全部请求
 
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(260)
        self.setStyleSheet(DARK_STYLE)
 
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)
 
        # 工具栏按钮
        tool_layout = QHBoxLayout()
        self.btn_add_mode = QPushButton("添加航点")
        self.btn_add_mode.setObjectName("btnAdd")
        self.btn_add_mode.setCheckable(True)
        self.btn_add_mode.toggled.connect(self.add_mode_toggled.emit)
        tool_layout.addWidget(self.btn_add_mode)
        layout.addLayout(tool_layout)
 
        # 添加航点始终留在侧栏顶部；其余内容可滚动，避免互相压缩。
        self.body_scroll = QScrollArea()
        self.body_scroll.setWidgetResizable(True)
        self.body_scroll.setFrameShape(QFrame.NoFrame)
        self.body_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(4)
 
        # 航点列表
        self.waypoint_list = WaypointListPanel()
        self.waypoint_list.clear_requested.connect(self.clear_requested.emit)
        body_layout.addWidget(self.waypoint_list)
 
        # 属性面板
        self.property_panel = PropertyPanel()
        body_layout.addWidget(self.property_panel)
 
        # 航段信息
        self.segment_info = SegmentInfoPanel()
        body_layout.addWidget(self.segment_info)
 
        # Phase 4: 飞行状态面板
        self.flight_status = FlightStatusPanel()
        body_layout.addWidget(self.flight_status)
        body_layout.addStretch(1)
        self.body_scroll.setWidget(body)
        layout.addWidget(self.body_scroll, 1)
 
    def set_add_mode(self, enabled: bool):
        """设置添加模式按钮状态（不触发信号）"""
        self.btn_add_mode.blockSignals(True)
        self.btn_add_mode.setChecked(enabled)
        self.btn_add_mode.blockSignals(False)
 
 
class StatusBarWidget(QWidget):
    """
    底部状态栏 — 保持不变
    """
 
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(32)
        self.setStyleSheet("""
            StatusBarWidget {
                background-color: #1a1a2e;
                border-top: 1px solid #333355;
            }
            QLabel {
                color: #999aaa;
                font-size: 12px;
            }
        """)
 
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 12, 0)
 
        self.coord_e = QLabel("E: 0.0m")
        layout.addWidget(self.coord_e)
 
        sep1 = QFrame()
        sep1.setFrameShape(QFrame.VLine)
        sep1.setStyleSheet("color: #333355;")
        layout.addWidget(sep1)
 
        self.coord_n = QLabel("N: 0.0m")
        layout.addWidget(self.coord_n)
 
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.VLine)
        sep2.setStyleSheet("color: #333355;")
        layout.addWidget(sep2)
 
        self.zoom_label = QLabel("Zoom: 1.0x")
        layout.addWidget(self.zoom_label)
 
        layout.addStretch()
 
    def update_coords(self, east: float, north: float):
        self.coord_e.setText(f"E: {east:.1f}m")
        self.coord_n.setText(f"N: {north:.1f}m")
 
    def update_zoom(self, zoom: float):
        self.zoom_label.setText(f"Zoom: {zoom:.1f}x")
 
 
# ================================================================
# Phase 4: 飞行控制栏与状态面板
# ================================================================
 
class FlightControlBar(QWidget):
    """
    底部飞行控制栏
 
    按钮：开始 / 暂停 / 继续 / 重置
    速度选择：0.5× / 1× / 2× / 4×
    风场参数：风向 / 风速
    """
 
    start_requested = Signal()
    pause_requested = Signal()
    resume_requested = Signal()
    reset_requested = Signal()
    speed_changed = Signal(float)
    wind_changed = Signal(float, float)        # (direction, speed)
    mode_changed = Signal(str)                 # "heading_hold" / "track_hold"
    experiment_selected = Signal(int)          # 0,1,2 预设实验
 
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(52)
        self.setStyleSheet("""
            FlightControlBar {
                background-color: #1a1a2e;
                border-top: 1px solid #333355;
            }
            QPushButton {
                background-color: #2a2a55;
                border: 1px solid #444466;
                color: #cccddd;
                padding: 4px 14px;
                border-radius: 3px;
                font-size: 12px;
            }
            QPushButton:hover { background-color: #3a3a66; }
            QPushButton#btnStart { background-color: #1a5533; border-color: #2a7755; }
            QPushButton#btnPause { background-color: #55441a; border-color: #77662a; }
            QPushButton#btnReset { background-color: #551a1a; border-color: #772a2a; }
            QComboBox, QDoubleSpinBox {
                background-color: #12122a;
                border: 1px solid #333355;
                color: #cccddd;
                padding: 2px 6px;
                font-size: 11px;
            }
            QLabel { color: #888aaa; font-size: 11px; }
        """)
 
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)
 
        # 控制按钮
        self.btn_start = QPushButton("▶ 开始")
        self.btn_start.setObjectName("btnStart")
        self.btn_start.clicked.connect(self.start_requested.emit)
        layout.addWidget(self.btn_start)
 
        self.btn_pause = QPushButton("⏸ 暂停")
        self.btn_pause.setObjectName("btnPause")
        self.btn_pause.clicked.connect(self.pause_requested.emit)
        self.btn_pause.setEnabled(False)
        layout.addWidget(self.btn_pause)
 
        self.btn_resume = QPushButton("▶ 继续")
        self.btn_resume.clicked.connect(self.resume_requested.emit)
        self.btn_resume.setEnabled(False)
        layout.addWidget(self.btn_resume)
 
        self.btn_reset = QPushButton("↺ 重置")
        self.btn_reset.setObjectName("btnReset")
        self.btn_reset.clicked.connect(self.reset_requested.emit)
        layout.addWidget(self.btn_reset)
 
        layout.addWidget(self._vsep())
 
        # 速度选择
        layout.addWidget(QLabel("速度:"))
        self.cmb_speed = QComboBox()
        self.cmb_speed.addItems(["0.5×", "1×", "2×", "4×"])
        self.cmb_speed.setCurrentIndex(1)
        self.cmb_speed.currentIndexChanged.connect(self._on_speed_changed)
        layout.addWidget(self.cmb_speed)
 
        layout.addWidget(self._vsep())
 
        # 模式选择
        layout.addWidget(QLabel("模式:"))
        self.cmb_mode = QComboBox()
        self.cmb_mode.addItems(["航向保持", "航迹保持"])
        self.cmb_mode.currentIndexChanged.connect(self._on_mode_changed)
        layout.addWidget(self.cmb_mode)
 
        layout.addWidget(self._vsep())
 
        # 风场
        layout.addWidget(QLabel("风向:"))
        self.spin_wind_dir = QDoubleSpinBox()
        self.spin_wind_dir.setRange(0, 359)
        self.spin_wind_dir.setDecimals(0)
        self.spin_wind_dir.setSuffix("°")
        self.spin_wind_dir.setValue(0)
        self.spin_wind_dir.valueChanged.connect(self._on_wind_changed)
        layout.addWidget(self.spin_wind_dir)
 
        layout.addWidget(QLabel("风速:"))
        self.spin_wind_speed = QDoubleSpinBox()
        self.spin_wind_speed.setRange(0, 30)
        self.spin_wind_speed.setDecimals(1)
        self.spin_wind_speed.setSuffix(" m/s")
        self.spin_wind_speed.setValue(0)
        self.spin_wind_speed.valueChanged.connect(self._on_wind_changed)
        layout.addWidget(self.spin_wind_speed)
 
        layout.addWidget(self._vsep())
 
        # 实验预设
        layout.addWidget(QLabel("预设:"))
        self.cmb_experiment = QComboBox()
        self.cmb_experiment.addItems(["— 选择实验 —", "实验1: 无风直线", "实验2: 侧风航向保持", "实验3: 侧风航迹保持"])
        self.cmb_experiment.currentIndexChanged.connect(self._on_experiment)
        layout.addWidget(self.cmb_experiment)
 
        layout.addStretch()
 
    def set_running_state(self, running: bool, finished: bool = False):
        """设置按钮状态"""
        if finished:
            self.btn_start.setEnabled(False)
            self.btn_pause.setEnabled(False)
            self.btn_resume.setEnabled(False)
            self.btn_reset.setEnabled(True)
        elif running:
            self.btn_start.setEnabled(False)
            self.btn_pause.setEnabled(True)
            self.btn_resume.setEnabled(False)
            self.btn_reset.setEnabled(True)
        else:
            self.btn_start.setEnabled(True)
            self.btn_pause.setEnabled(False)
            self.btn_resume.setEnabled(True)
            self.btn_reset.setEnabled(True)
 
    def _vsep(self):
        sep = QFrame()
        sep.setFrameShape(QFrame.VLine)
        sep.setStyleSheet("color: #333355;")
        sep.setFixedWidth(2)
        return sep
 
    def _on_speed_changed(self, idx):
        speeds = [0.5, 1.0, 2.0, 4.0]
        self.speed_changed.emit(speeds[idx])
 
    def _on_mode_changed(self, idx):
        modes = ["heading_hold", "track_hold"]
        self.mode_changed.emit(modes[idx])
 
    def _on_wind_changed(self):
        self.wind_changed.emit(
            self.spin_wind_dir.value(),
            self.spin_wind_speed.value(),
        )
 
    def _on_experiment(self, idx):
        if idx > 0:
            self.experiment_selected.emit(idx - 1)  # 0-based
            self.cmb_experiment.setCurrentIndex(0)   # reset selector
 
 
class FlightStatusPanel(QWidget):
    """
    飞行状态面板 —— 显示实时飞行数据
 
    位置 / 航向 / 航迹 / 空速 / 地速 / 偏流 / 模式 / 时间
    """
 
    def __init__(self, parent=None):
        super().__init__(parent)
 
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(3)
 
        title = QLabel("飞行状态")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)
 
        self.labels = {}
        fields = [
            ("pos_e", "E 位置:"),
            ("pos_n", "N 位置:"),
            ("heading", "航向:"),
            ("track", "航迹:"),
            ("drift", "偏流:"),
            ("airspeed", "空速:"),
            ("ground", "地速:"),
            ("mode", "模式:"),
            ("time", "时间:"),
            ("wp", "目标:"),
        ]
        for key, label_text in fields:
            lbl = QLabel(f"{label_text} —")
            lbl.setStyleSheet("color: #bbccdd; font-size: 11px; padding: 1px 0;")
            layout.addWidget(lbl)
            self.labels[key] = lbl
 
        layout.addStretch()
 
    def update_state(self, state: dict):
        """从 aircraft.state_dict() 更新显示"""
        self.labels["pos_e"].setText(f"E 位置: {state['position_east']:.1f} m")
        self.labels["pos_n"].setText(f"N 位置: {state['position_north']:.1f} m")
        self.labels["heading"].setText(f"航向: {state['heading']:.1f}°")
        self.labels["track"].setText(f"航迹: {state['track_angle']:.1f}°")
        self.labels["drift"].setText(f"偏流: {state['drift_angle']:+.1f}°")
        self.labels["airspeed"].setText(f"空速: {state['airspeed']:.1f} m/s")
        self.labels["ground"].setText(f"地速: {state['ground_speed']:.1f} m/s")
        self.labels["mode"].setText(f"模式: {state['mode_label']}")
 
    def update_time(self, elapsed: float, finished: bool = False):
        status = "✓ 完成" if finished else "▶ 飞行中"
        self.labels["time"].setText(f"时间: {elapsed:.1f}s {status}")
 
    def update_target(self, wp_idx: int, total: int):
        self.labels["wp"].setText(f"目标: WP {wp_idx}/{total - 1}")
 
    def clear(self):
        for lbl in self.labels.values():
            lbl.setText(lbl.text().split(":")[0] + ": —")
