"""
任务航线编辑器中的航点图元。





"""
 
import math
from PySide6.QtWidgets import (
    QGraphicsObject, QGraphicsTextItem, QGraphicsEllipseItem,
    QGraphicsPolygonItem, QStyleOptionGraphicsItem,
)
from PySide6.QtCore import Qt, QPointF, QRectF, Signal
from PySide6.QtGui import (
    QPen, QBrush, QColor, QFont, QPolygonF, QPainter,
    QPainterPath,
)
from core.coordinate import Waypoint, WaypointType
from ui.map_scene import en_to_scene
 
 
# 颜色常量
COLOR_TAKEOFF = QColor(100, 220, 100)    # 起飞点 — 绿色
COLOR_WAYPOINT = QColor(80, 160, 255)    # 普通航点 — 蓝色
COLOR_LANDING = QColor(255, 100, 100)    # 降落点 — 红色
COLOR_SELECTED = QColor(255, 220, 60)    # 选中 — 金色边框
COLOR_LABEL = QColor(220, 220, 220)      # 标签文字
COLOR_DRAGGING = QColor(255, 255, 100)   # 拖动中 — 亮黄
 
 
class WaypointItem(QGraphicsObject):
    """
    地图上的航点图元
 
    根据 Waypoint.type 绘制不同外观，支持拖动移动。
    通过 waypoint.position_changed 信号通知坐标更新。
    """
 
    SIZE = 12  # 半径（像素）
    FLAG_SIZE = 16
 
    # 拖动后的信号
    position_changed = Signal(int, float, float)  # (waypoint_id, new_east, new_north)
    selected_changed = Signal(int)                # (waypoint_id) 选中时发出
 
    def __init__(self, waypoint: Waypoint, parent=None):
        super().__init__(parent)
 
        self._waypoint = waypoint
        self._dragging = False
        self._drag_start_pos = QPointF(0, 0)
 
        # 允许选择、移动
        self.setFlag(QGraphicsObject.ItemIsSelectable, True)
        self.setFlag(QGraphicsObject.ItemIsMovable, True)
        self.setFlag(QGraphicsObject.ItemSendsGeometryChanges, True)
        self.setAcceptHoverEvents(True)
        self.setZValue(5)
 
        # 标签文字
        self._label = QGraphicsTextItem(self._label_text(), self)
        self._label.setDefaultTextColor(COLOR_LABEL)
        self._label.setFont(QFont("Arial", 9, QFont.Bold))
        self._update_label_pos()
 
    @property
    def waypoint(self) -> Waypoint:
        return self._waypoint
 
    def _label_text(self) -> str:
        if self._waypoint.type == WaypointType.TAKEOFF:
            return "起飞"
        elif self._waypoint.type == WaypointType.LANDING:
            return "降落"
        else:
            return f"WP{self._waypoint.id}"
 
    def _update_label_pos(self):
        """将标签放在图标下方"""
        self._label.setPos(-self._label.boundingRect().width() / 2, self.SIZE + 4)
 
    def update_label(self):
        """当航点信息变化时更新标签"""
        self._label.setPlainText(self._label_text())
        self._update_label_pos()
        self.update()
 
    def boundingRect(self) -> QRectF:
        s = self.SIZE
        return QRectF(-s - 2, -s - 2, 2 * s + 4, 2 * s + 4)
 
    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem, widget=None):
        painter.setRenderHint(QPainter.Antialiasing)
 
        color = COLOR_WAYPOINT
        shape = "circle"
 
        if self._waypoint.type == WaypointType.TAKEOFF:
            color = COLOR_TAKEOFF
            shape = "flag"
        elif self._waypoint.type == WaypointType.LANDING:
            color = COLOR_LANDING
            shape = "diamond"
 
        # 选中/拖动时加亮边框
        pen = QPen(color, 2)
        if self.isSelected():
            pen = QPen(COLOR_SELECTED, 3)
        elif self._dragging:
            pen = QPen(COLOR_DRAGGING, 3)
 
        painter.setPen(pen)
        painter.setBrush(QBrush(color))
 
        s = self.SIZE
 
        if shape == "flag":
            self._draw_flag(painter, s)
        elif shape == "diamond":
            self._draw_diamond(painter, s)
        else:
            painter.drawEllipse(QPointF(0, 0), s, s)
 
    def _draw_flag(self, painter: QPainter, s: float):
        """绘制旗标形状"""
        path = QPainterPath()
        # 旗杆
        path.moveTo(-s * 0.15, s * 0.7)
        path.lineTo(-s * 0.15, -s)
        # 旗帜
        path.lineTo(s * 0.6, -s * 0.6)
        path.lineTo(-s * 0.15, -s * 0.2)
        path.closeSubpath()
        painter.drawPath(path)
 
    def _draw_diamond(self, painter: QPainter, s: float):
        """绘制菱形"""
        diamond = QPolygonF([
            QPointF(0, -s),
            QPointF(s * 0.7, 0),
            QPointF(0, s),
            QPointF(-s * 0.7, 0),
        ])
        painter.drawPolygon(diamond)
 
    # ---- 交互 ----
 
    def hoverEnterEvent(self, event):
        self.setCursor(Qt.OpenHandCursor)
        super().hoverEnterEvent(event)
 
    def hoverLeaveEvent(self, event):
        self.setCursor(Qt.ArrowCursor)
        super().hoverLeaveEvent(event)
 
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._dragging = True
            self._drag_start_pos = self.pos()
            self.selected_changed.emit(self._waypoint.id)
        super().mousePressEvent(event)
 
    def mouseMoveEvent(self, event):
        if self._dragging:
            self.setCursor(Qt.ClosedHandCursor)
        super().mouseMoveEvent(event)
 
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self._dragging:
            self._dragging = False
            self.setCursor(Qt.OpenHandCursor)
            new_pos = self.pos()
            if new_pos != self._drag_start_pos:
                # 场景坐标 → E/N
                from ui.map_scene import scene_to_en
                east, north = scene_to_en(new_pos.x(), new_pos.y())
                self._waypoint.east = east
                self._waypoint.north = north
                self.position_changed.emit(self._waypoint.id, east, north)
                # 更新航线
                self.scene().update()
        super().mouseReleaseEvent(event)
 
    def sync_position(self):
        """将图元位置同步到 Waypoint 的 E/N 坐标"""
        pos = en_to_scene(self._waypoint.east, self._waypoint.north)
        self.setPos(pos)
 
    def itemChange(self, change, value):
        if change == QGraphicsObject.ItemSelectedChange and self.scene():
            if value:
                self.selected_changed.emit(self._waypoint.id)
        return super().itemChange(change, value)
