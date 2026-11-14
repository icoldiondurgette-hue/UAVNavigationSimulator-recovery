"""Track and velocity drawing reconstructed from the release bytecode.

This mixin is tested against the original scene; it is not yet wired into the
application while the remainder of MapScene is being reconstructed.
"""
import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QPen
from PySide6.QtWidgets import QGraphicsLineItem


class SceneTracksMixin:
    def draw_planned_track(self, points: list) -> None:
        self._clear_track_items('planned')
        if len(points) < 2:
            return
        pen = QPen(self.PLANNED_TRACK_COLOR, 2.5, Qt.DashLine)
        pen.setCosmetic(True)
        for i in range(len(points) - 1):
            a = QPointF(points[i][0], -points[i][1])
            b = QPointF(points[i + 1][0], -points[i + 1][1])
            line = QGraphicsLineItem(a.x(), a.y(), b.x(), b.y())
            line.setPen(pen)
            line.setZValue(15)
            self.addItem(line)
            self._track_items.append(('planned', line))

    def draw_actual_track(self, points: list) -> None:
        self._clear_track_items('actual')
        if len(points) < 2:
            return
        pen = QPen(self.ACTUAL_TRACK_COLOR, 2.0, Qt.SolidLine)
        pen.setCosmetic(True)
        for i in range(len(points) - 1):
            a = QPointF(points[i][0], -points[i][1])
            b = QPointF(points[i + 1][0], -points[i + 1][1])
            line = QGraphicsLineItem(a.x(), a.y(), b.x(), b.y())
            line.setPen(pen)
            line.setZValue(16)
            self.addItem(line)
            self._track_items.append(('actual', line))

    def clear_all_tracks(self) -> None:
        for tag, item in self._track_items:
            self.removeItem(item)
        self._track_items.clear()
        if hasattr(self, '_vector_items'):
            for item in self._vector_items:
                self.removeItem(item)
            self._vector_items.clear()

    def _clear_track_items(self, tag: str) -> None:
        to_keep = []
        for t, item in self._track_items:
            if t == tag:
                self.removeItem(item)
            else:
                to_keep.append((t, item))
        self._track_items = to_keep

    def draw_velocity_vectors(self, origin_east: float, origin_north: float, airspeed: float,
                              heading_deg: float, wind_direction_deg: float, wind_speed: float,
                              ground_speed_east: float, ground_speed_north: float) -> None:
        from simulation.vector import COLOR_AIRSPEED, COLOR_WIND, COLOR_GROUND
        if not hasattr(self, '_vector_items'):
            self._vector_items = []
        for item in self._vector_items:
            self.removeItem(item)
        self._vector_items.clear()
        scale = 2.0
        origin = QPointF(origin_east, -origin_north)
        air_rad = math.radians(heading_deg)
        air_e = airspeed * scale * math.sin(air_rad)
        air_n = -airspeed * scale * math.cos(air_rad)
        air_end = QPointF(origin.x() + air_e, origin.y() + air_n)
        self._vector_items.append(self._add_arrow(origin, air_end, COLOR_AIRSPEED, 2.0, '空速'))
        blow_to = (wind_direction_deg + 180) % 360
        w_rad = math.radians(blow_to)
        w_e = wind_speed * scale * math.sin(w_rad)
        w_n = -wind_speed * scale * math.cos(w_rad)
        wind_from = air_end
        wind_end = QPointF(wind_from.x() + w_e, wind_from.y() + w_n)
        self._vector_items.append(self._add_arrow(wind_from, wind_end, COLOR_WIND, 1.5, '风速'))
        self._vector_items.append(self._add_arrow(origin, wind_end, COLOR_GROUND, 2.5, '地速'))

    def _add_arrow(self, start: QPointF, end: QPointF, color, width: float, tooltip: str):
        pen = QPen(color, width)
        pen.setCosmetic(True)
        line = QGraphicsLineItem(start.x(), start.y(), end.x(), end.y())
        line.setPen(pen)
        line.setZValue(25)
        line.setToolTip(tooltip)
        self.addItem(line)
        return line
