"""
航向、风向和速度三角形的教学图形组件。






"""
 
import math
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QDoubleSpinBox, QSlider, QGroupBox, QPushButton,
)
from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import (
    QPainter, QPen, QBrush, QColor, QFont, QPainterPath,
)
from education.teaching_utils import (
    compute_heading_demo, compute_wind_demo, compute_velocity_triangle_demo,
)
 
 
# 暗色主题颜色
BG = QColor(18, 18, 42)
GRID = QColor(30, 30, 60)
TEXT = QColor(200, 210, 230)
NORTH_COLOR = QColor(255, 80, 80)
ARC_COLOR = QColor(100, 180, 255)
POINT_COLOR = QColor(255, 220, 60)
LINE_COLOR = QColor(180, 200, 220)
 
 
class HeadingArcWidget(QWidget):
    """
    航向角圆弧教学图
 
    显示北向参考线、起点、终点、航段线和航向角圆弧。
    支持拖动终点位置。
    """
 
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 300)
 
        self._e1, self._n1 = 0.0, 0.0
        self._e2, self._n2 = 80.0, 80.0
        self._dragging = False
        self._demo = None
 
        self._update_demo()
 
    def set_points(self, e1, n1, e2, n2):
        self._e1, self._n1 = e1, n1
        self._e2, self._n2 = e2, n2
        self._update_demo()
        self.update()
 
    def _update_demo(self):
        self._demo = compute_heading_demo(self._e1, self._n1, self._e2, self._n2)
 
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._dragging = True
            self._update_from_mouse(event.position())
        super().mousePressEvent(event)
 
    def mouseMoveEvent(self, event):
        if self._dragging:
            self._update_from_mouse(event.position())
        super().mouseMoveEvent(event)
 
    def mouseReleaseEvent(self, event):
        self._dragging = False
        super().mouseReleaseEvent(event)
 
    def _update_from_mouse(self, pos):
        w, h = self.width(), self.height()
        cx, cy = w / 2, h / 2
        scale = min(w, h) / 400
        en_e = (pos.x() - cx) / scale
        en_n = -(pos.y() - cy) / scale
        self._e2 = en_e
        self._n2 = en_n
        self._update_demo()
        self.update()
 
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), BG)
 
        w, h = self.width(), self.height()
        cx, cy = w / 2, h / 2
        r = min(w, h) * 0.38
 
        pen = QPen()
        font = QFont("Arial", 9)
 
        # 网格
        pen.setColor(GRID)
        pen.setWidth(1)
        painter.setPen(pen)
        for i in range(4):
            d = r * (i + 1) / 4
            painter.drawEllipse(QPointF(cx, cy), d, d)
 
        # N 轴
        pen.setColor(NORTH_COLOR)
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawLine(QPointF(cx, cy), QPointF(cx, cy - r))
        painter.setFont(QFont("Arial", 12, QFont.Bold))
        painter.setPen(NORTH_COLOR)
        painter.drawText(QPointF(cx - 6, cy - r - 8), "N↑")
 
        # E 轴
        pen.setColor(QColor(100, 180, 100))
        pen.setWidth(1)
        painter.setPen(pen)
        painter.drawLine(QPointF(cx, cy), QPointF(cx + r, cy))
        painter.drawText(QPointF(cx + r + 4, cy + 5), "E→")
 
        if self._demo is None:
            return
 
        # 起点
        painter.setBrush(QBrush(POINT_COLOR))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QPointF(cx, cy), 5, 5)
 
        # 终点
        de = self._demo["de"]
        dn = self._demo["dn"]
        max_dim = max(abs(de), abs(dn), 1)
        scale = r / max_dim * 0.8
 
        end_x = cx + de * scale
        end_y = cy - dn * scale
        painter.drawEllipse(QPointF(end_x, end_y), 5, 5)
 
        # 航段线
        pen.setColor(LINE_COLOR)
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawLine(QPointF(cx, cy), QPointF(end_x, end_y))
 
        # 航向角圆弧
        heading = self._demo["heading"]
        arc_r = r * 0.25
        arc_rect = QRectF(cx - arc_r, cy - arc_r, 2 * arc_r, 2 * arc_r)
        pen.setColor(ARC_COLOR)
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawArc(arc_rect, 90 * 16, int(-heading * 16))
 
        # 航向角数值
        painter.setFont(QFont("Arial", 11, QFont.Bold))
        painter.setPen(ARC_COLOR)
        mid_angle_rad = math.radians(90 - heading / 2)
        text_r = arc_r + 25
        tx = cx + text_r * math.cos(mid_angle_rad)
        ty = cy - text_r * math.sin(mid_angle_rad)
        painter.drawText(QPointF(tx - 25, ty), f"{heading:.1f}°")
 
        # ΔE / ΔN
        painter.setFont(QFont("Arial", 9))
        painter.setPen(TEXT)
        painter.drawText(QPointF(10, 20), f"ΔE = {de:.1f}")
        painter.drawText(QPointF(10, 40), f"ΔN = {dn:.1f}")
        painter.drawText(QPointF(10, 60), f"航向角 = {heading:.1f}°")
        painter.drawText(QPointF(10, 80), self._demo["quadrant"])
 
 
class WindDirectionWidget(QWidget):
    """风向交互演示图"""
 
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(280, 280)
        self._direction = 90
        self._speed = 5.0
 
    def set_params(self, direction, speed):
        self._direction = direction
        self._speed = speed
        self.update()
 
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), BG)
 
        demo = compute_wind_demo(self._direction, self._speed)
 
        w, h = self.width(), self.height()
        cx, cy = w / 2, h / 2
        r = min(w, h) * 0.35
 
        # 方向圆
        painter.setPen(QPen(QColor(60, 60, 80), 1))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(QPointF(cx, cy), r, r)
 
        # N E S W 标记
        for angle, label in [(90, "N"), (0, "E"), (270, "S"), (180, "W")]:
            rad = math.radians(angle)
            lx = cx + (r + 20) * math.cos(rad)
            ly = cy - (r + 20) * math.sin(rad)
            painter.setPen(TEXT)
            painter.setFont(QFont("Arial", 10, QFont.Bold))
            painter.drawText(QPointF(lx - 8, ly + 5), label)
 
        # 风向箭头（来向）
        w_rad = math.radians(90 - self._direction)
        arrow_len = r * 0.7
        dx = arrow_len * math.cos(w_rad)
        dy = -arrow_len * math.sin(w_rad)
 
        painter.setPen(QPen(QColor(100, 200, 255), 3))
        painter.setBrush(QBrush(QColor(100, 200, 255)))
        # 从圆外指向圆心（表示风向=来向）
        sx = cx - dx * 0.3
        sy = cy - dy * 0.3
        ex = cx + dx * 0.7
        ey = cy + dy * 0.7
        painter.drawLine(QPointF(sx, sy), QPointF(ex, ey))
 
        # 箭头头部
        arrow_angle = math.atan2(-dy, dx) if abs(dx) + abs(dy) > 0 else 0
        head_len = 10
        a1 = arrow_angle + math.radians(150)
        a2 = arrow_angle - math.radians(150)
        painter.drawPolygon([
            QPointF(ex, ey),
            QPointF(ex + head_len * math.cos(a1), ey + head_len * math.sin(a1)),
            QPointF(ex + head_len * math.cos(a2), ey + head_len * math.sin(a2)),
        ])
 
        # 标签
        painter.setPen(TEXT)
        painter.setFont(QFont("Arial", 9))
        painter.drawText(QPointF(10, h - 50), f"风向: {demo['wind_name']} {self._direction}°")
        painter.drawText(QPointF(10, h - 30), f"风速: {self._speed} m/s")
        painter.drawText(QPointF(10, h - 10), f"吹向: {demo['blow_to']}°")
 
 
class VelocityTriangleWidget(QWidget):
    """速度三角形演示 — 空速(白) + 风速(青) = 地速(黄)"""
 
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(280, 250)
        self._airspeed = 10.0
        self._heading = 0.0
        self._wind_dir = 90.0
        self._wind_speed = 4.0
 
    def set_params(self, airspeed, heading, wind_dir, wind_speed):
        self._airspeed = airspeed
        self._heading = heading
        self._wind_dir = wind_dir
        self._wind_speed = wind_speed
        self.update()
 
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), BG)
 
        gv = compute_velocity_triangle_demo(
            self._airspeed, self._heading,
            self._wind_dir, self._wind_speed,
        )
 
        w, h = self.width(), self.height()
        cx, cy = w / 2, h * 0.55
        scale = min(w, h) / 50
 
        # 原点
        ox, oy = cx - 60, cy + 40
 
        # 空速（白）
        air_rad = math.radians(90 - self._heading)
        air_e = self._airspeed * scale * math.cos(air_rad)
        air_n = -self._airspeed * scale * math.sin(air_rad)
        self._draw_vector(painter, ox, oy, ox + air_e, oy + air_n,
                          QColor(255, 255, 255), "空速")
 
        # 风速起点 = 空速终点
        wx_start_x, wx_start_y = ox + air_e, oy + air_n
        blow_to = (self._wind_dir + 180) % 360
        w_rad = math.radians(90 - blow_to)
        w_e = self._wind_speed * scale * math.cos(w_rad)
        w_n = -self._wind_speed * scale * math.sin(w_rad)
        self._draw_vector(painter, wx_start_x, wx_start_y,
                          wx_start_x + w_e, wx_start_y + w_n,
                          QColor(100, 200, 255), "风速")
 
        # 地速（黄）= 原点 → 风速终点
        wx_end_x, wx_end_y = wx_start_x + w_e, wx_start_y + w_n
        self._draw_vector(painter, ox, oy, wx_end_x, wx_end_y,
                          QColor(255, 220, 60), "地速")
 
        # 标签
        painter.setPen(TEXT)
        painter.setFont(QFont("Arial", 9))
        painter.drawText(QPointF(10, 16), f"空速: {self._airspeed} m/s")
        painter.drawText(QPointF(10, 34), f"风速: {self._wind_speed} m/s")
        painter.drawText(QPointF(10, 52), f"地速: {gv['ground_speed']:.1f} m/s")
        painter.drawText(QPointF(10, 70), f"偏流: {gv['drift_angle']:+.1f}°")
 
    def _draw_vector(self, painter, x1, y1, x2, y2, color, label):
        pen = QPen(color, 2.5)
        painter.setPen(pen)
        painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))
 
        # 箭头
        angle = math.atan2(y2 - y1, x2 - x1)
        head_len = 8
        a1 = angle + math.radians(150)
        a2 = angle - math.radians(150)
        painter.setBrush(QBrush(color))
        painter.drawPolygon([
            QPointF(x2, y2),
            QPointF(x2 + head_len * math.cos(a1), y2 + head_len * math.sin(a1)),
            QPointF(x2 + head_len * math.cos(a2), y2 + head_len * math.sin(a2)),
        ])
 
 
class HeadingVsTrackWidget(QWidget):
    """航向 vs 航迹对比演示"""
 
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 280)
        self._heading = 0.0
        self._track = 338.0
        self._wind_dir = 90.0
        self._wind_speed = 4.0
 
    def set_params(self, heading, track, wind_dir, wind_speed):
        self._heading = heading
        self._track = track
        self._wind_dir = wind_dir
        self._wind_speed = wind_speed
        self.update()
 
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), BG)
 
        w, h = self.width(), self.height()
        cx, cy = w / 2, h * 0.5
        r = min(w, h) * 0.35
 
        # 方向圆
        painter.setPen(QPen(QColor(50, 50, 70), 1))
        painter.drawEllipse(QPointF(cx, cy), r, r)
 
        # N 标记
        painter.setPen(NORTH_COLOR)
        painter.drawLine(QPointF(cx, cy), QPointF(cx, cy - r))
        painter.drawText(QPointF(cx - 6, cy - r - 8), "N")
 
        # 航向箭头（黄色）
        h_rad = math.radians(90 - self._heading)
        hx = cx + r * 0.8 * math.cos(h_rad)
        hy = cy - r * 0.8 * math.sin(h_rad)
        painter.setPen(QPen(QColor(255, 220, 60), 3))
        painter.drawLine(QPointF(cx, cy), QPointF(hx, hy))
 
        # 航迹箭头（绿色）
        t_rad = math.radians(90 - self._track)
        tx = cx + r * 0.9 * math.cos(t_rad)
        ty = cy - r * 0.9 * math.sin(t_rad)
        painter.setPen(QPen(QColor(100, 255, 160), 2, Qt.DashLine))
        painter.drawLine(QPointF(cx, cy), QPointF(tx, ty))
 
        # 图例
        painter.setPen(TEXT)
        painter.setFont(QFont("Arial", 9))
        painter.drawText(QPointF(10, h - 50), f"航向(黄): {self._heading:.1f}°")
        painter.drawText(QPointF(10, h - 30), f"航迹(绿): {self._track:.1f}°")
        drift = self._track - self._heading
        drift = (drift + 180) % 360 - 180
        painter.drawText(QPointF(10, h - 10), f"偏流: {drift:+.1f}°")
