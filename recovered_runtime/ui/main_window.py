"""无人机地面站航向与航迹教学仿真系统主窗口模块（纯源码实现）。

页面索引：
    0 - 航迹仿真  1 - 知识教学  2 - 教学实验
    3 - 练习中心  4 - 模拟考试  5 - 错题本
    6 - 学习记录  7 - 设置      8 - 帮助
"""
import csv
from datetime import datetime
import os

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QKeySequence
from PySide6.QtWidgets import (
    QDoubleSpinBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from algorithms.distance import euclidean_distance
from algorithms.heading import heading_angle_between_waypoints
from core.command_history import CommandHistory
from core.coordinate import Waypoint, WaypointType
from core.mission import Mission
from simulation.aircraft import Aircraft
from simulation.flight_mode import FlightMode
from ui.aircraft_item import AircraftItem
from ui.education_page import EducationPage
from ui.experiments_page import ExperimentsPage
from ui.main_sim_controls import MainSimulationControlsMixin
from ui.main_sim_tick import MainSimulationTickMixin
from ui.main_waypoint_edit import MainWaypointEditMixin
from ui.main_waypoints import MainWaypointsMixin
from ui.map_scene import MapScene
from ui.map_view import MapView
from ui.quiz_pages import ExamPage, LearningRecordsPage, PracticePage, WrongBookPage
from ui.widgets import FlightControlBar, SidebarWidget, StatusBarWidget
from utils.resource_path import get_user_file, load_config, log_error, log_info, save_config


NAV_STYLE = """
    QPushButton {
        background-color: transparent;
        border: none;
        color: #999bbb;
        text-align: left;
        padding: 10px 16px;
        font-size: 13px;
        border-left: 3px solid transparent;
    }
    QPushButton:hover {
        background-color: #222244;
        color: #cccddd;
    }
    QPushButton:checked {
        background-color: #1a1a3a;
        color: #ffdd44;
        border-left: 3px solid #ffdd44;
    }
"""


class MainWindow(
    MainWaypointsMixin,
    MainWaypointEditMixin,
    MainSimulationControlsMixin,
    MainSimulationTickMixin,
    QMainWindow,
):
    """主窗口：集成航迹仿真、知识教学、教学实验、练习考试、错题与学习记录。"""

    WINDOW_TITLE = '无人机地面站航向与航迹教学仿真系统 V1.0.0'
    MISSION_FILE_FILTER = 'JSON 任务文件 (*.json);;所有文件 (*.*)'
    SIM_DT = 0.1
    TIMER_INTERVAL = 33

    def __init__(self):
        super().__init__()
        self.setWindowTitle(self.WINDOW_TITLE)
        self.resize(1400, 900)

        self._mission = Mission('未命名任务')
        self._current_file = None
        self._command_history = CommandHistory()
        self._next_wp_id = 0
        self._selected_wp_id = -1
        self._simulator = None
        self._aircraft = Aircraft(airspeed=10.0)

        self._sim_timer = QTimer(self)
        self._sim_timer.timeout.connect(self._sim_tick)
        self._sim_speed = 1.0
        self._wind_direction = 0.0
        self._wind_speed = 0.0
        self._sim_running = False

        self.setStyleSheet("""
            QMainWindow { background-color: #0f0f1a; }
            QMenuBar { background-color: #1a1a2e; color: #cccddd; }
        """)

        cfg = load_config()
        self._aircraft.airspeed = float(cfg.get('airspeed', 10.0))

        self._setup_ui()
        self._connect_signals()
        log_info('Application started')

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        nav_frame = QFrame()
        nav_frame.setFixedWidth(140)
        nav_frame.setStyleSheet('background-color: #0e0e20; border-right: 1px solid #222244;')
        nav_layout = QVBoxLayout(nav_frame)
        nav_layout.setContentsMargins(0, 8, 0, 8)
        nav_layout.setSpacing(2)

        brand = QLabel('  🛩️ 教学仿真')
        brand.setFont(QFont('Arial', 10, QFont.Weight.Bold))
        brand.setStyleSheet('color: #ffdd44; padding: 10px 8px 16px 8px;')
        nav_layout.addWidget(brand)

        self._nav_buttons = []
        nav_items = (
            ('🏠 航迹仿真', 0),
            ('📚 知识教学', 1),
            ('🧪 教学实验', 2),
            ('📝 练习中心', 3),
            ('📋 模拟考试', 4),
            ('❌ 错题本', 5),
            ('📊 学习记录', 6),
            ('⚙ 设置', 7),
            ('ℹ️ 帮助', 8),
        )
        for label, idx in nav_items:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setStyleSheet(NAV_STYLE)
            btn.clicked.connect(lambda _checked=False, page_idx=idx: self._switch_page(page_idx))
            nav_layout.addWidget(btn)
            self._nav_buttons.append((btn, idx))

        nav_layout.addStretch()
        btn_about = QPushButton('ℹ️ 关于')
        btn_about.setStyleSheet(NAV_STYLE)
        btn_about.clicked.connect(self._show_about)
        nav_layout.addWidget(btn_about)

        self._nav_buttons[0][0].setChecked(True)
        root_layout.addWidget(nav_frame)

        self._pages = QStackedWidget()
        self._sim_page = self._build_simulation_page()
        self._pages.addWidget(self._sim_page)

        self._edu_page = EducationPage()
        self._edu_page.experiment_requested.connect(lambda: self._switch_page(2))
        self._pages.addWidget(self._edu_page)

        self._exp_page = ExperimentsPage()
        self._exp_page.experiment_load_requested.connect(self._on_experiment_loaded)
        self._exp_page.experiment_run_requested.connect(self._on_start_sim)
        self._pages.addWidget(self._exp_page)

        self._practice_page = PracticePage()
        self._practice_page.exam_requested.connect(lambda: self._switch_page(4))
        self._practice_page.wrong_book_requested.connect(lambda: self._switch_page(5))
        self._practice_page.records_requested.connect(lambda: self._switch_page(6))
        self._pages.addWidget(self._practice_page)

        self._exam_page = ExamPage()
        self._pages.addWidget(self._exam_page)

        self._wrong_book_page = WrongBookPage()
        self._wrong_book_page.retry_requested.connect(self._start_wrong_review)
        self._pages.addWidget(self._wrong_book_page)

        self._learning_records_page = LearningRecordsPage()
        self._pages.addWidget(self._learning_records_page)

        self._pages.addWidget(self._build_settings_page())
        self._pages.addWidget(self._build_help_page())

        root_layout.addWidget(self._pages, 1)

    def _switch_page(self, idx: int):
        self._pages.setCurrentIndex(idx)
        if idx == 5:
            self._wrong_book_page.refresh()
        elif idx == 6:
            self._learning_records_page.refresh()
        for btn, page_idx in self._nav_buttons:
            btn.setChecked(page_idx == idx)

    def _start_wrong_review(self, row_id, question_data):
        self._practice_page.start_wrong_review(row_id, question_data)
        self._switch_page(3)

    def _build_placeholder(self, label: str) -> QWidget:
        widget = QWidget()
        widget.setStyleSheet('background-color: #12122a;')
        layout = QVBoxLayout(widget)
        layout.addStretch()
        lbl = QLabel(f'📌 {label}')
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet('color: #666688; font-size: 18px;')
        layout.addWidget(lbl)
        layout.addStretch()
        return widget

    def _build_simulation_page(self) -> QWidget:
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        self.sidebar = SidebarWidget()
        self.map_scene = MapScene()
        self.map_view = MapView(self.map_scene)
        self.aircraft_item = AircraftItem()
        self.aircraft_item.setVisible(False)
        self.map_scene.addItem(self.aircraft_item)

        body.addWidget(self.sidebar)
        body.addWidget(self.map_view, 1)
        outer.addLayout(body, 1)

        self.flight_control = FlightControlBar()
        outer.addWidget(self.flight_control)

        self.status_widget = StatusBarWidget()
        outer.addWidget(self.status_widget)

        self._setup_menubar()
        return page

    def _setup_menubar(self):
        menubar = self.menuBar()

        file_menu = menubar.addMenu('文件(&F)')
        file_menu.addAction('新建', self._on_new_mission, QKeySequence.StandardKey.New)
        file_menu.addAction('打开...', self._on_open_mission, QKeySequence.StandardKey.Open)
        file_menu.addAction('保存', self._on_save_mission, QKeySequence.StandardKey.Save)
        file_menu.addSeparator()
        file_menu.addAction('导出截图', self._on_export_screenshot)
        file_menu.addAction('导出CSV', self._on_export_csv)
        file_menu.addAction('导出仿真轨迹CSV', self._on_export_trajectory_csv)
        file_menu.addSeparator()
        file_menu.addAction('退出', self.close)

        edit_menu = menubar.addMenu('编辑(&E)')
        edit_menu.addAction('撤销', self._on_undo, QKeySequence.StandardKey.Undo)
        edit_menu.addAction('重做', self._on_redo, QKeySequence.StandardKey.Redo)
        edit_menu.addAction('删除航点', self._on_delete_selected, QKeySequence.StandardKey.Delete)

        view_menu = menubar.addMenu('视图(&V)')
        view_menu.addAction('适应全部', self._on_fit_all)
        view_menu.addAction('全屏 F11', self._toggle_fullscreen)

        help_menu = menubar.addMenu('帮助(&H)')
        help_menu.addAction('使用帮助', lambda: self._switch_page(8))
        help_menu.addAction('关于', self._show_about)

    def _connect_signals(self):
        self.map_view.mouse_coords_changed.connect(self.status_widget.update_coords)
        self.map_view.zoom_changed.connect(self.status_widget.update_zoom)
        self.map_view.waypoint_add_requested.connect(self._on_waypoint_add_requested)
        self.map_view.delete_requested.connect(self._on_delete_selected)

        self.sidebar.add_mode_toggled.connect(self._on_add_mode_toggled)
        self.sidebar.clear_requested.connect(self._on_clear_mission)
        self.sidebar.waypoint_list.item_selected.connect(self._on_list_selection)
        self.sidebar.waypoint_list.item_delete.connect(self._on_delete_waypoint)
        self.sidebar.waypoint_list.item_move_up.connect(self._on_move_up)
        self.sidebar.waypoint_list.item_move_down.connect(self._on_move_down)
        self.sidebar.property_panel.coords_changed.connect(self._on_property_coords_changed)
        self.sidebar.property_panel.type_changed.connect(self._on_property_type_changed)

        self.flight_control.start_requested.connect(self._on_start_sim)
        self.flight_control.pause_requested.connect(self._on_pause_sim)
        self.flight_control.resume_requested.connect(self._on_resume_sim)
        self.flight_control.reset_requested.connect(self._on_reset_sim)
        self.flight_control.speed_changed.connect(self._on_speed_changed)
        self.flight_control.mode_changed.connect(self._on_sim_mode_changed)
        self.flight_control.wind_changed.connect(self._on_wind_changed)
        self.flight_control.experiment_selected.connect(self._on_experiment)

    def _on_move_up(self, wid):
        waypoint = self._find_waypoint(wid)
        if waypoint is not None and self._find_waypoint_index(wid) > 0:
            super()._on_move_up(wid)
            self._rebuild_scene()
            self._on_waypoint_selected(waypoint.id)

    def _on_move_down(self, wid):
        waypoint = self._find_waypoint(wid)
        index = self._find_waypoint_index(wid)
        if waypoint is not None and 0 <= index < len(self._mission) - 1:
            super()._on_move_down(wid)
            self._rebuild_scene()
            self._on_waypoint_selected(waypoint.id)

    def _on_experiment(self, idx: int):
        presets = [
            {
                'name': '实验1: 无风直线飞行',
                'wps': [(WaypointType.TAKEOFF, 0, 0), (WaypointType.WAYPOINT, 200, 0), (WaypointType.LANDING, 400, 0)],
                'wd': 0,
                'ws': 0,
                'mode': 'heading_hold',
                'as': 8,
            },
            {
                'name': '实验2: 侧风航向保持',
                'wps': [(WaypointType.TAKEOFF, 0, 0), (WaypointType.WAYPOINT, 0, 200), (WaypointType.LANDING, 0, 400)],
                'wd': 90,
                'ws': 4,
                'mode': 'heading_hold',
                'as': 10,
            },
            {
                'name': '实验3: 侧风航迹保持',
                'wps': [(WaypointType.TAKEOFF, 0, 0), (WaypointType.WAYPOINT, 0, 200), (WaypointType.LANDING, 0, 400)],
                'wd': 90,
                'ws': 4,
                'mode': 'track_hold',
                'as': 10,
            },
        ]
        if idx < 0 or idx >= len(presets):
            return
        preset = presets[idx]
        self._on_reset_sim()
        self._command_history.clear()
        self._mission = Mission(preset['name'])
        for wp_idx, (wp_type, east, north) in enumerate(preset['wps']):
            self._mission.add_waypoint(Waypoint(wp_idx, wp_type, east, north))
        self._next_wp_id = len(preset['wps'])
        self._apply_wind_config(preset['wd'], preset['ws'], preset['as'], preset['mode'])
        self._rebuild_scene()

    def _on_experiment_loaded(self, config: dict):
        self._on_reset_sim()
        self._command_history.clear()
        self._mission = config['mission']
        self._next_wp_id = max((wp.id for wp in self._mission.waypoints), default=-1) + 1
        self._apply_wind_config(
            config['wind_direction'],
            config['wind_speed'],
            config['airspeed'],
            config['mode'],
        )
        self._rebuild_scene()
        self._switch_page(0)

    def _on_clear_mission(self):
        """清空全部航点任务"""
        self._on_reset_sim()
        self._command_history.clear()
        self._mission.clear()
        self._rebuild_scene()

    def _on_new_mission(self):
        self._on_reset_sim()
        self._command_history.clear()
        self._mission = Mission('未命名任务')
        self._current_file = None
        self._next_wp_id = 0
        self._rebuild_scene()
        self.setWindowTitle(self.WINDOW_TITLE)

    def _on_open_mission(self):
        path, _ = QFileDialog.getOpenFileName(self, '打开', '', self.MISSION_FILE_FILTER)
        if not path:
            return
        try:
            mission = Mission.load(path)
            mode = FlightMode(mission.flight_mode)
            self._mission = mission
            self._current_file = path
            self._next_wp_id = max((wp.id for wp in mission.waypoints), default=-1) + 1
            self._wind_direction = mission.wind_direction
            self._wind_speed = mission.wind_speed
            self._aircraft.airspeed = mission.airspeed
            self._aircraft.mode = mode
            self.flight_control.spin_wind_dir.setValue(mission.wind_direction)
            self.flight_control.spin_wind_speed.setValue(mission.wind_speed)
            self.flight_control.cmb_mode.setCurrentIndex(0 if mode.value == 'heading_hold' else 1)
            self._command_history.clear()
            self._rebuild_scene()
            self.setWindowTitle(f'{self.WINDOW_TITLE} — {os.path.basename(path)}')
        except Exception as exc:
            log_error(f'Mission open failed: {exc}', exc_info=True)
            QMessageBox.critical(self, '打开失败', f'无法打开任务文件：{exc}')

    def _on_save_mission(self):
        if self._current_file:
            self._save_to_file(self._current_file)
        else:
            self._on_save_as_mission()

    def _on_save_as_mission(self):
        path, _ = QFileDialog.getSaveFileName(self, '保存', 'mission.json', self.MISSION_FILE_FILTER)
        if path:
            self._save_to_file(path)

    def _save_to_file(self, p: str):
        try:
            self._mission.wind_direction = self._wind_direction
            self._mission.wind_speed = self._wind_speed
            self._mission.airspeed = self._aircraft.airspeed
            self._mission.flight_mode = self._aircraft.mode.value
            self._mission._reindex()
            self._mission.save(p)
            self._current_file = p
            self.setWindowTitle(f'{self.WINDOW_TITLE} — {os.path.basename(p)}')
        except Exception as exc:
            QMessageBox.critical(self, '错误', f'保存失败：{exc}')

    def _on_fit_all(self):
        if len(self._mission) == 0:
            return
        easts = [wp.east for wp in self._mission.waypoints]
        norths = [wp.north for wp in self._mission.waypoints]
        self.map_view.fit_all(min(easts), max(easts), min(norths), max(norths))

    def _show_about(self):
        log_info('About dialog opened')
        QMessageBox.about(
            self,
            '关于',
            f'<b>{self.WINDOW_TITLE}</b><br><br>'
            '版本 V1.0.0（正式发布版）<br>'
            'PySide6 + NumPy + SQLite<br>'
            'Qt Graphics View Framework<br><br>'
            '知识教学: 7章 | 教学实验: 8个<br>'
            '题库: 50固定题 + 5类随机题<br>'
            '航向/航迹/风向/偏流/速度三角形<br>'
            '航空航向标准 + 气象学风向定义',
        )

    def _build_settings_page(self) -> QWidget:
        page = QWidget()
        page.setStyleSheet('background:#12122a;')
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel('⚙ 设置')
        title.setStyleSheet('color:#ffdd44; font-size:18px; font-weight:bold;')
        layout.addWidget(title)

        cfg = load_config()
        lbl_as = QLabel('默认空速 (m/s):')
        lbl_as.setStyleSheet('color:#cccddd; font-size:13px; margin-top:12px;')
        layout.addWidget(lbl_as)

        spin_as = QDoubleSpinBox()
        spin_as.setRange(1, 50)
        spin_as.setValue(float(cfg.get('airspeed', 10)))
        spin_as.setStyleSheet('background:#1e1e3a; color:#ffffff; padding:6px; max-width:160px;')

        def on_as(val):
            self._aircraft.airspeed = float(val)
            current_cfg = load_config()
            current_cfg['airspeed'] = float(val)
            save_config(current_cfg)

        spin_as.valueChanged.connect(on_as)
        layout.addWidget(spin_as)
        layout.addStretch()
        return page

    def _build_help_page(self) -> QWidget:
        page = QWidget()
        page.setStyleSheet('background:#12122a;')
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        browser = QTextBrowser()
        browser.setStyleSheet('background:#161630; color:#d8d8ee; border:1px solid #2a2a4a; padding:12px;')
        browser.setHtml("""
<h2>使用帮助</h2>
<h3>航点创建</h3><p>点击左侧「添加航点」按钮进入添加模式，在地图上点击即可创建。</p>
<h3>航点移动</h3><p>直接拖动地图上的航点图标。</p>
<h3>风场设置</h3><p>在底部控制栏设置风向(0-359°)和风速(m/s)。</p>
<h3>航向保持 vs 航迹保持</h3><p>航向保持=机头固定方向；航迹保持=自动修正航向保持航线。</p>
<h3>运行仿真</h3><p>设置航点后点击「开始」按钮，也可按空格键切换。</p>
<h3>练习考试</h3><p>左侧导航进入练习中心或模拟考试。</p>
<h3>保存任务</h3><p>Ctrl+S 保存，Ctrl+O 打开。</p>
<h3>数据导出</h3><p>在文件菜单可导出 PNG 截图、航段参数 CSV 与仿真轨迹 CSV。</p>
<h3>全屏模式</h3><p>F11 切换全屏模式。</p>
<h3>快捷键</h3><pre>Space 开始/暂停    F11 全屏    Delete 删除航点
Ctrl+N 新建    Ctrl+O 打开    Ctrl+S 保存    Ctrl+Z/Y 撤销重做</pre>""")
        layout.addWidget(browser)
        return page

    def keyPressEvent(self, event):
        key = event.key()
        if key == Qt.Key.Key_F11:
            self._toggle_fullscreen()
        elif key == Qt.Key.Key_Space:
            if self._sim_running:
                self._on_pause_sim()
            else:
                self._on_start_sim()
        elif key == Qt.Key.Key_Escape and self.isFullScreen():
            self.showNormal()
        else:
            super().keyPressEvent(event)

    def _toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def _on_export_screenshot(self):
        """导出 PNG 截图"""
        try:
            path = get_user_file(f'screenshots/UAV_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png')
            path.parent.mkdir(parents=True, exist_ok=True)
            if not self.map_view.grab().save(str(path)):
                raise IOError('PNG 文件写入失败')
            QMessageBox.information(self, '导出', f'截图已保存到:\n{path}')
            log_info(f'Screenshot saved: {path}')
        except Exception as exc:
            log_error('Screenshot export failed', exc_info=True)
            QMessageBox.critical(self, '导出失败', f'截图导出失败：{exc}')

    def _on_export_csv(self):
        """导出航段 CSV"""
        try:
            path = get_user_file(f'exports/segments_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, 'w', newline='', encoding='utf-8-sig') as fh:
                writer = csv.writer(fh)
                writer.writerow(('航段', '起点E', '起点N', '终点E', '终点N', '距离m', '航向角', '风场'))
                wps = self._mission.waypoints
                for i in range(len(wps) - 1):
                    wp_a, wp_b = wps[i], wps[i + 1]
                    dist = euclidean_distance(wp_a.east, wp_a.north, wp_b.east, wp_b.north)
                    hdg = heading_angle_between_waypoints(wp_a.east, wp_a.north, wp_b.east, wp_b.north)
                    writer.writerow([
                        i + 1,
                        round(wp_a.east, 2),
                        round(wp_a.north, 2),
                        round(wp_b.east, 2),
                        round(wp_b.north, 2),
                        round(dist, 2),
                        round(hdg, 2),
                        f'风向{self._wind_direction}°风速{self._wind_speed}m/s',
                    ])
            QMessageBox.information(self, '导出', f'CSV已保存到:\n{path}')
            log_info(f'CSV exported: {path}')
        except Exception as exc:
            log_error('CSV export failed', exc_info=True)
            QMessageBox.critical(self, '导出失败', f'CSV 导出失败：{exc}')

    def _on_export_trajectory_csv(self):
        """导出动态仿真轨迹 CSV，供教学实验误差分析使用。"""
        if not self._simulator or not self._simulator.trajectory:
            QMessageBox.warning(self, '提示', '请先运行仿真生成飞行轨迹后再导出')
            return None
        try:
            path = get_user_file(f'exports/trajectory_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
            path.parent.mkdir(parents=True, exist_ok=True)
            ac = self._aircraft
            with open(path, 'w', newline='', encoding='utf-8-sig') as fh:
                writer = csv.writer(fh)
                writer.writerow((
                    '采样序号', '仿真时间s', '东坐标E(m)', '北坐标N(m)',
                    '飞行模式', '风向(°)', '风速(m/s)', '空速(m/s)',
                ))
                for idx, (east, north) in enumerate(self._simulator.trajectory):
                    writer.writerow([
                        idx,
                        round(idx * self.SIM_DT, 2),
                        round(east, 3),
                        round(north, 3),
                        ac.mode.value,
                        round(self._wind_direction, 2),
                        round(self._wind_speed, 2),
                        round(ac.airspeed, 2),
                    ])
            QMessageBox.information(self, '导出', f'仿真轨迹 CSV 已保存到:\n{path}')
            log_info(f'Trajectory CSV exported: {path}')
            return path
        except Exception as exc:
            log_error('Trajectory CSV export failed', exc_info=True)
            QMessageBox.critical(self, '导出失败', f'轨迹 CSV 导出失败：{exc}')
            return None
