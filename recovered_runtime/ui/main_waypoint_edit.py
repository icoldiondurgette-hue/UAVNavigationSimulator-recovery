"""Waypoint selection and editing rebuilt from release bytecode."""
from core.command_history import EditWaypointCommand
from core.coordinate import WaypointType


class MainWaypointEditMixin:
    def _on_waypoint_selected(self, wid):
        self._selected_wp_id = wid
        self.sidebar.waypoint_list.select_waypoint(wid)
        wp = self._find_waypoint(wid)
        if wp:
            self.sidebar.property_panel.set_waypoint(wp)
            idx = self._find_waypoint_index(wid)
            if idx >= 0 and idx + 1 < len(self._mission):
                self.sidebar.segment_info.update_segment(self._mission.waypoints[idx], self._mission.waypoints[idx + 1])
            else:
                self.sidebar.segment_info.update_segment()

    def _on_list_selection(self, wid):
        wi = self.map_scene.get_waypoint_item(wid)
        if wi:
            wi.setSelected(True)
            self._on_waypoint_selected(wid)

    def _on_property_coords_changed(self, wid, e, n):
        wp = self._find_waypoint(wid)
        if wp and (wp.east != e or wp.north != n):
            self._command_history.execute(EditWaypointCommand(wp, wp.east, wp.north, e, n))
            wi = self.map_scene.get_waypoint_item(wid)
            if wi:
                wi.sync_position()
            self._refresh_routes()

    def _on_property_type_changed(self, wid, t):
        wp = self._find_waypoint(wid)
        if wp:
            wp.type = {'takeoff': WaypointType.TAKEOFF, 'waypoint': WaypointType.WAYPOINT,
                       'landing': WaypointType.LANDING}.get(t, WaypointType.WAYPOINT)
            wi = self.map_scene.get_waypoint_item(wid)
            if wi:
                wi.update_label()
                wi.update()
            self._refresh_waypoint_list()

    def _on_undo(self):
        self._command_history.undo()
        self._rebuild_scene()

    def _on_redo(self):
        self._command_history.redo()
        self._rebuild_scene()

    def _rebuild_scene(self):
        self.map_scene.clear_waypoints()
        for wp in self._mission.waypoints:
            self._add_waypoint_to_scene(wp)
        self._next_wp_id = max((wp.id for wp in self._mission.waypoints), default=-1) + 1
        self._refresh_all(-1)
