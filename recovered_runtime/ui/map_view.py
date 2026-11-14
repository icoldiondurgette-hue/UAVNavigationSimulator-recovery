"""地图视图交互；根据发布包字节码重建，非原始源码逐字副本。"""
from PySide6.QtWidgets import QGraphicsView
from PySide6.QtCore import Qt, Signal, QRectF
from PySide6.QtGui import QPainter
from .map_scene import scene_to_en


class MapView(QGraphicsView):
    mouse_coords_changed = Signal(float, float)
    zoom_changed = Signal(float)
    map_clicked = Signal(float, float)
    waypoint_add_requested = Signal(float, float)
    delete_requested = Signal()
    MIN_ZOOM = 0.1
    MAX_ZOOM = 10.0
    ZOOM_FACTOR = 1.15

    def __init__(self, scene, parent=None):
        super().__init__(scene, parent)
        self._current_zoom = 1.0
        self._add_mode = False
        self.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.SmartViewportUpdate)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setMouseTracking(True)
        self.setFrameStyle(0)
        self.centerOn(0, 0)

    @property
    def add_mode(self):
        return self._add_mode

    @add_mode.setter
    def add_mode(self, enabled):
        self._add_mode = enabled
        self.setCursor(Qt.CursorShape.CrossCursor if enabled else Qt.CursorShape.ArrowCursor)
        self.setDragMode(QGraphicsView.DragMode.NoDrag if enabled else QGraphicsView.DragMode.ScrollHandDrag)

    def toggle_add_mode(self):
        self.add_mode = not self._add_mode

    def wheelEvent(self, event):
        factor = self.ZOOM_FACTOR if event.angleDelta().y() > 0 else 1.0 / self.ZOOM_FACTOR
        new_zoom = self._current_zoom * factor
        if self.MIN_ZOOM <= new_zoom <= self.MAX_ZOOM:
            self._current_zoom = new_zoom
            self.scale(factor, factor)
            self.zoom_changed.emit(self._current_zoom)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            point = self.mapToScene(event.pos())
            east, north = scene_to_en(point.x(), point.y())
            if self._add_mode:
                self.waypoint_add_requested.emit(east, north)
                return
            self.map_clicked.emit(east, north)
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        point = self.mapToScene(event.pos())
        self.mouse_coords_changed.emit(*scene_to_en(point.x(), point.y()))
        super().mouseMoveEvent(event)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            self.delete_requested.emit()
            return
        if event.key() == Qt.Key.Key_Escape:
            if self._add_mode:
                self.add_mode = False
            return
        super().keyPressEvent(event)

    def fit_all(self, min_east, max_east, min_north, max_north):
        if abs(max_east - min_east) < 1 and abs(max_north - min_north) < 1:
            self.fitInView(QRectF(-50, -50, 100, 100), Qt.AspectRatioMode.KeepAspectRatio)
            return
        padding = max(max_east - min_east, max_north - min_north) * 0.3
        rect = QRectF(min_east - padding, -max_north + padding,
                      max_east - min_east + 2 * padding, max_north - min_north + 2 * padding)
        self.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)

    @property
    def current_zoom(self):
        return self._current_zoom
