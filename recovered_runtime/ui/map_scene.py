"""Map scene reconstructed from release bytecode, not original source."""
from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QBrush, QColor, QFont, QPen, QPolygonF
from PySide6.QtWidgets import QGraphicsScene, QGraphicsLineItem, QGraphicsTextItem, QGraphicsEllipseItem

from .map_scene_routes import SceneRoutesMixin
from .map_scene_tracks import SceneTracksMixin


def en_to_scene(east, north):
    return QPointF(east, -north)


def scene_to_en(scene_x, scene_y):
    return scene_x, -scene_y


COLOR_GRID_MAJOR = QColor(60, 60, 70)
COLOR_GRID_MINOR = QColor(40, 40, 50)
COLOR_AXIS = QColor(100, 160, 220)
COLOR_NORTH = QColor(255, 80, 80)
COLOR_SCALE_BAR = QColor(200, 200, 200)
COLOR_ORIGIN = QColor(255, 200, 50)
COLOR_BACKGROUND = QColor(25, 25, 35)
COLOR_TEXT = QColor(200, 200, 200)


class MapScene(SceneRoutesMixin, SceneTracksMixin, QGraphicsScene):
    GRID_SPACING_MINOR = 10
    GRID_SPACING_MAJOR = 50
    DEFAULT_RANGE = 300
    PLANNED_TRACK_COLOR = QColor(100, 180, 255, 120)
    ACTUAL_TRACK_COLOR = QColor(255, 180, 60, 200)
    VECTOR_AIRSPEED_COLOR = QColor(255, 255, 255)
    VECTOR_WIND_COLOR = QColor(100, 200, 255)
    VECTOR_GROUND_COLOR = QColor(255, 220, 60)
    ROUTE_COLOR = QColor(100, 180, 255, 180)
    ARROW_COLOR = QColor(200, 220, 255, 200)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setBackgroundBrush(QBrush(COLOR_BACKGROUND))
        self._range = self.DEFAULT_RANGE
        self._waypoint_items = {}
        self._route_lines = []
        self._route_arrows = []
        self._track_items = []
        self._vector_items = []
        self._init_scene()

    def _init_scene(self):
        r = self._range
        self.setSceneRect(QRectF(-r, -r, 2 * r, 2 * r))
        self._draw_grid()
        self._draw_axes()
        self._draw_origin()
        self._draw_north_arrow()
        self._draw_scale_bar()

    def _draw_grid(self):
        r = self._range
        for spacing, color, width, z in ((self.GRID_SPACING_MINOR, COLOR_GRID_MINOR, 0.5, -10),
                                          (self.GRID_SPACING_MAJOR, COLOR_GRID_MAJOR, 1.0, -9)):
            pen = QPen(color, width)
            pen.setCosmetic(True)
            for i in range(-r, r + 1, spacing):
                for coords in ((-r, -i, r, -i), (i, -r, i, r)):
                    line = QGraphicsLineItem(*coords)
                    line.setPen(pen)
                    line.setZValue(z)
                    self.addItem(line)

    def _draw_axes(self):
        r = self._range
        pen = QPen(COLOR_AXIS, 2.0)
        pen.setCosmetic(True)
        for coords in ((-r, 0, r, 0), (0, -r, 0, r)):
            line = QGraphicsLineItem(*coords)
            line.setPen(pen)
            line.setZValue(-5)
            self.addItem(line)
        for text, x, y in (('E+', r - 30, 10), ('N+', 10, -r + 20)):
            label = QGraphicsTextItem(text)
            label.setDefaultTextColor(COLOR_AXIS)
            label.setFont(QFont('Arial', 10, QFont.Bold))
            label.setPos(x, y)
            label.setZValue(1)
            self.addItem(label)
        self._add_axis_ticks(True)

    def _add_axis_ticks(self, e_axis_only=False):
        r = self._range
        pen = QPen(COLOR_AXIS, 1.0)
        pen.setCosmetic(True)
        font = QFont('Arial', 7)
        tick_len = 6
        for i in range(-r, r + 1, self.GRID_SPACING_MAJOR):
            if i == 0:
                continue
            for coords, text_x, text_y in (((i, -tick_len, i, tick_len), i - 12, 12),
                                            ((-tick_len, -i, tick_len, -i), -35, -i - 12)):
                tick = QGraphicsLineItem(*coords)
                tick.setPen(pen)
                tick.setZValue(-4)
                self.addItem(tick)
                text = QGraphicsTextItem(str(i))
                text.setDefaultTextColor(COLOR_AXIS)
                text.setFont(font)
                text.setPos(text_x, text_y)
                text.setZValue(1)
                self.addItem(text)

    def _draw_origin(self):
        r = 5
        origin = QGraphicsEllipseItem(-r, -r, 2 * r, 2 * r)
        origin.setBrush(QBrush(COLOR_ORIGIN))
        origin.setPen(QPen(COLOR_ORIGIN, 1))
        origin.setZValue(2)
        origin.setToolTip('原点 (E=0, N=0)')
        self.addItem(origin)

    def _draw_north_arrow(self):
        arrow_size = 30
        pos_x, pos_y = self._range - 60, -self._range + 60
        triangle = QPolygonF([QPointF(pos_x, pos_y - arrow_size),
                              QPointF(pos_x - 10, pos_y - arrow_size + 20),
                              QPointF(pos_x + 10, pos_y - arrow_size + 20)])
        self._north_polygon = self.addPolygon(triangle, QPen(COLOR_NORTH, 1.5), QBrush(COLOR_NORTH))
        self._north_polygon.setZValue(10)
        self._north_polygon.setFlag(QGraphicsLineItem.ItemIgnoresTransformations, True)
        label = QGraphicsTextItem('N')
        label.setDefaultTextColor(COLOR_NORTH)
        label.setFont(QFont('Arial', 14, QFont.Bold))
        label.setPos(pos_x - 8, pos_y - arrow_size - 25)
        label.setZValue(10)
        label.setFlag(QGraphicsTextItem.ItemIgnoresTransformations, True)
        self.addItem(label)

    def _draw_scale_bar(self):
        pos_x, pos_y, length = -self._range + 20, self._range - 30, 100
        self._scale_line = QGraphicsLineItem(pos_x, pos_y, pos_x + length, pos_y)
        self._scale_line.setPen(QPen(COLOR_SCALE_BAR, 3))
        self._scale_line.setZValue(10)
        self._scale_line.setFlag(QGraphicsLineItem.ItemIgnoresTransformations, True)
        self.addItem(self._scale_line)
        for x, height in ((pos_x, 8), (pos_x + length, 8), (pos_x + length // 2, 4)):
            tick = QGraphicsLineItem(x, pos_y - height, x, pos_y + height)
            tick.setPen(QPen(COLOR_SCALE_BAR, 2))
            tick.setZValue(10)
            tick.setFlag(QGraphicsLineItem.ItemIgnoresTransformations, True)
            self.addItem(tick)
        self._scale_label = QGraphicsTextItem('100m')
        self._scale_label.setDefaultTextColor(COLOR_SCALE_BAR)
        self._scale_label.setFont(QFont('Arial', 9))
        self._scale_label.setPos(pos_x + length // 2 - 15, pos_y + 10)
        self._scale_label.setZValue(10)
        self._scale_label.setFlag(QGraphicsTextItem.ItemIgnoresTransformations, True)
        self.addItem(self._scale_label)
