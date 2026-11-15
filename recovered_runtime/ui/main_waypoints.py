"""Main-window waypoint controls reconstructed from release bytecode.

This mixin is isolated until the complete main window is reconstructed.
"""
from core.command_history import AddWaypointCommand, DeleteWaypointCommand
from core.coordinate import Waypoint, WaypointType
from .waypoint_item import WaypointItem


class MainWaypointsMixin:
    def _on_add_mode_toggled(self, e):
        self.map_view.add_mode = e

    def _on_waypoint_add_requested(self, e, n):
        wp = Waypoint(self._next_wp_id, WaypointType.TAKEOFF if len(self._mission) == 0 else WaypointType.WAYPOINT, e, n)
        self._next_wp_id += 1
        def add(w):
            self._add_waypoint_to_scene(w)
            self._refresh_all(w.id)
        def rm(w):
            self.map_scene.remove_waypoint_item(w)
            self._refresh_all(-1)
        self._command_history.execute(AddWaypointCommand(self._mission, wp, add, rm))

    def _add_waypoint_to_scene(self, wp):
        wi = WaypointItem(wp)
        wi.position_changed.connect(self._on_wp_position_changed)
        wi.selected_changed.connect(self._on_waypoint_selected)
        self.map_scene.add_waypoint_item(wi)

    def _on_wp_position_changed(self, wid, e, n):
        self._refresh_routes()
        self._refresh_waypoint_list()
        self._on_waypoint_selected(wid)

    def _on_delete_selected(self):
        if self._selected_wp_id >= 0:
            self._on_delete_waypoint(self._selected_wp_id)

    def _on_delete_waypoint(self, wid):
        idx = self._find_waypoint_index(wid)
        if idx < 0:
            return
        if self._sim_running:
            self._on_reset_sim()
        self._selected_wp_id = -1
        def rm(w):
            self._rebuild_scene()
        def add(w):
            self._add_waypoint_to_scene(w)
            self._refresh_all(w.id if w else -1)
        self._command_history.execute(DeleteWaypointCommand(self._mission, idx, rm, add))

    def _on_move_up(self, wid):
        idx = self._find_waypoint_index(wid)
        if idx > 0:
            self._mission.move_waypoint(idx, idx - 1)
            self._refresh_all(wid)

    def _on_move_down(self, wid):
        idx = self._find_waypoint_index(wid)
        if 0 <= idx < len(self._mission) - 1:
            self._mission.move_waypoint(idx, idx + 1)
            self._refresh_all(wid)

    def _find_waypoint(self, wid):
        for w in self._mission.waypoints:
            if w.id == wid:
                return w
        return None

    def _find_waypoint_index(self, wid):
        for i, w in enumerate(self._mission.waypoints):
            if w.id == wid:
                return i
        return -1

    def _refresh_all(self, sel=-1):
        self._refresh_waypoint_list()
        self._refresh_routes()
        if sel >= 0:
            self._on_waypoint_selected(sel)
        else:
            self._selected_wp_id = -1
            self.sidebar.property_panel.clear_selection()
            self.sidebar.segment_info.update_segment()

    def _refresh_waypoint_list(self):
        self.sidebar.waypoint_list.set_waypoints(self._mission.waypoints)

    def _refresh_routes(self):
        self.map_scene.draw_routes(self._mission.waypoints)
