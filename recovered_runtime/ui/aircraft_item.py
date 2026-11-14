"""四旋翼图元：依据原发布包字节码重建。"""
import math
from PySide6.QtWidgets import QGraphicsItem
from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import QPen, QBrush, QColor, QPainter, QPolygonF

COLOR_BODY = QColor(220, 220, 240)
COLOR_ROTOR = QColor(160, 180, 220)
COLOR_HEADING_ARROW = QColor(255, 220, 60)
COLOR_TRACK_ARROW = QColor(100, 255, 160)
COLOR_BG = QColor(30, 40, 60, 200)


class AircraftItem(QGraphicsItem):
    BODY_SIZE = 18
    ARM_WIDTH = 4
    ROTOR_RADIUS = 5

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setZValue(20)
        self.setFlag(QGraphicsItem.ItemIgnoresTransformations, False)
        self._heading_angle = 0.0
        self._track_angle = 0.0

    def set_angles(self, heading_deg, track_deg=None):
        self._heading_angle = heading_deg
        if track_deg is not None:
            self._track_angle = track_deg
        self.update()

    def boundingRect(self):
        s = self.BODY_SIZE + self.ROTOR_RADIUS + 4
        return QRectF(-s, -s, 2 * s, 2 * s)

    def paint(self, painter, option, widget=None):
        painter.setRenderHint(QPainter.Antialiasing)
        s, rr = self.BODY_SIZE, self.ROTOR_RADIUS
        painter.save()
        painter.rotate(self._heading_angle)
        painter.setPen(QPen(COLOR_BODY, 2))
        painter.drawLine(QPointF(0, -s), QPointF(0, s))
        painter.drawLine(QPointF(-s, 0), QPointF(s, 0))
        painter.setBrush(QBrush(QColor(80, 80, 120)))
        painter.drawEllipse(QPointF(0, 0), 4, 4)
        painter.setBrush(QBrush(COLOR_ROTOR))
        painter.setPen(QPen(COLOR_ROTOR.darker(130), 1))
        arm_end = s - 1
        for dx, dy in ((0, -arm_end), (arm_end, 0), (0, arm_end), (-arm_end, 0)):
            painter.drawEllipse(QPointF(dx, dy), rr, rr)
        painter.restore()
        self._draw_heading_arrow(painter, s)
        if self._track_angle != self._heading_angle:
            self._draw_track_indicator(painter, s)

    def _draw_heading_arrow(self, painter, s):
        size = 14
        angle = math.radians(self._heading_angle)
        x, y = (s + 8) * math.sin(angle), -(s + 8) * math.cos(angle)
        left, right = angle + math.radians(140), angle - math.radians(140)
        triangle = QPolygonF([QPointF(x, y), QPointF(x + size * math.sin(left), y - size * math.cos(left)),
                              QPointF(x + size * math.sin(right), y - size * math.cos(right))])
        painter.setBrush(QBrush(COLOR_HEADING_ARROW))
        painter.setPen(QPen(COLOR_HEADING_ARROW.darker(120), 1))
        painter.drawPolygon(triangle)

    def _draw_track_indicator(self, painter, s):
        painter.save()
        painter.setPen(QPen(COLOR_TRACK_ARROW, 2, Qt.DashLine))
        angle = math.radians(self._track_angle)
        length = s + 18
        x, y = length * math.sin(angle), -length * math.cos(angle)
        painter.drawLine(QPointF(0, 0), QPointF(x, y))
        painter.setBrush(QBrush(COLOR_TRACK_ARROW))
        left, right, size = angle + math.radians(150), angle - math.radians(150), 6
        triangle = QPolygonF([QPointF(x, y), QPointF(x + size * math.sin(left), y - size * math.cos(left)),
                              QPointF(x + size * math.sin(right), y - size * math.cos(right))])
        painter.drawPolygon(triangle)
        painter.restore()
