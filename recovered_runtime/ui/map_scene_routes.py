"""Waypoint and route methods reconstructed from the release bytecode.

This mixin remains isolated until the full scene is reconstructed.
"""
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QPen
from PySide6.QtWidgets import QGraphicsLineItem, QGraphicsTextItem


class SceneRoutesMixin:
    def add_waypoint_item(self, wp_item) -> None:
        self._waypoint_items[wp_item.waypoint.id] = wp_item
        wp_item.sync_position()
        self.addItem(wp_item)

    def remove_waypoint_item(self, wp_id: int) -> None:
        if wp_id in self._waypoint_items:
            item = self._waypoint_items.pop(wp_id)
            self.removeItem(item)

    def clear_waypoints(self) -> None:
        for item in list(self._waypoint_items.values()):
            self.removeItem(item)
        self._waypoint_items.clear()
        self.clear_routes()

    def get_waypoint_item(self, wp_id: int):
        return self._waypoint_items.get(wp_id)

    def get_all_waypoint_items(self) -> list:
        return list(self._waypoint_items.values())

    def refresh_waypoint_labels(self) -> None:
        for item in self._waypoint_items.values():
            item.update_label()

    def draw_routes(self, waypoints: list) -> None:
        self.clear_routes()
        if len(waypoints) < 2:
            return
        from algorithms.heading import heading_angle
        from algorithms.distance import euclidean_distance
        route_pen = QPen(self.ROUTE_COLOR, 2.0, Qt.DashLine)
        route_pen.setCosmetic(True)
        for i in range(len(waypoints) - 1):
            wp_a, wp_b = waypoints[i], waypoints[i + 1]
            ax, ay = wp_a.east, -wp_a.north
            bx, by = wp_b.east, -wp_b.north
            line = QGraphicsLineItem(ax, ay, bx, by)
            line.setPen(route_pen)
            line.setZValue(3)
            self.addItem(line)
            self._route_lines.append(line)
            mid_x, mid_y = (ax + bx) / 2, (ay + by) / 2
            dist = euclidean_distance(wp_a, wp_b)
            heading = heading_angle(wp_a.east, wp_a.north, wp_b.east, wp_b.north)
            label = QGraphicsTextItem(f'{dist:.0f}m | {heading:.0f}°')
            label.setDefaultTextColor(self.ARROW_COLOR)
            label.setFont(QFont('Arial', 8))
            label.setPos(mid_x - 30, mid_y - 18)
            label.setZValue(4)
            self.addItem(label)
            self._route_arrows.append(label)

    def clear_routes(self) -> None:
        for line in self._route_lines:
            self.removeItem(line)
        for arrow in self._route_arrows:
            self.removeItem(arrow)
        self._route_lines.clear()
        self._route_arrows.clear()

    def refresh_routes(self, waypoints: list) -> None:
        self.draw_routes(waypoints)
